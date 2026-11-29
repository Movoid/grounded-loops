"""Exact UTF-8 JSON and catalog canonical encoding (appendix847 sections 1/7).

Binary floats are deliberately not a value representation: use int or Decimal.
Decimal spelling is value-canonical, independent of the decimal context: plain
notation for adjusted exponents -6..20, scientific notation otherwise, no
insignificant zeroes. Request grammar admits only actual integer objects.
"""

from decimal import Decimal, DecimalException
import json

from .errors import ProtocolError


def _fail(field="$"):
    raise ProtocolError("SHAPE", field=field)


def _text(value, field="$"):
    if type(value) is not str or any(0xD800 <= ord(c) <= 0xDFFF for c in value):
        _fail(field)
    return value


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            _fail(key)
        result[key] = value
    return result


def _constant(value):
    _fail(value)


def parse_json(data: bytes):
    """Decode exactly one JSON value, preserving decimals and rejecting duplicates."""
    if type(data) is not bytes:
        _fail()
    try:
        result = json.loads(data.decode("utf-8"), object_pairs_hook=_pairs,
                            parse_int=lambda s: int(Decimal(s)), parse_float=Decimal,
                            parse_constant=_constant)
        # Validate UTF-8 encodability and exact value representation, including
        # strings decoded from escapes. This never interprets Ref-looking data.
        dump_json(result)
        return result
    except ProtocolError:
        raise
    except (ValueError, UnicodeError, RecursionError, OverflowError, DecimalException):
        _fail()


def _quote(value):
    _text(value)
    slash = chr(92)
    return '"' + "".join(
        slash + c if c == '"' or c == slash else
        slash + f"u{ord(c):04x}" if ord(c) < 0x20 else c for c in value
    ) + '"'


def _decimal(value):
    if not value.is_finite():
        _fail()
    sign, digits, exponent = value.as_tuple()
    digits = list(digits)
    if not any(digits):
        return "0"
    while digits[-1] == 0:
        digits.pop()
        exponent += 1
    text = "".join(map(str, digits))
    adjusted = len(text) + exponent - 1
    if -6 <= adjusted < 21:
        point = len(text) + exponent
        if point <= 0:
            text = "0." + "0" * -point + text
        elif point < len(text):
            text = text[:point] + "." + text[point:]
        else:
            text += "0" * (point - len(text))
    else:
        text = text[0] + ("." + text[1:] if len(text) > 1 else "") + "e" + str(adjusted)
    return ("-" if sign else "") + text


def dump_json(value) -> bytes:
    """Canonical JSON: Unicode-codepoint keys, exact numbers, six-char controls."""
    active = set()

    def encode(node):
        if node is None:
            return "null"
        if type(node) is bool:
            return "true" if node else "false"
        if type(node) is int:
            # Decimal's exact integer conversion avoids Python's configurable
            # int/string digit ceiling without changing process configuration.
            return str(Decimal(node))
        if type(node) is Decimal:
            return _decimal(node)
        if type(node) is str:
            return _quote(node)
        if type(node) not in (list, dict) or id(node) in active:
            _fail()
        active.add(id(node))
        try:
            if type(node) is list:
                return "[" + ",".join(encode(x) for x in node) + "]"
            for key in node:
                _text(key)
            return "{" + ",".join(_quote(k) + ":" + encode(node[k])
                                    for k in sorted(node)) + "}"
        finally:
            active.remove(id(node))

    try:
        return encode(value).encode("utf-8")
    except ProtocolError:
        raise
    except (ValueError, UnicodeError, RecursionError, OverflowError, DecimalException):
        _fail()
