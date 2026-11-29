"""Shared machine diagnostics, without a free-form wire message field."""

CODES = frozenset(("SHAPE", "ROLE", "JOIN", "PENDING", "BASE", "REPLAY", "LIMIT",
                   "TERMINAL", "TERMINATION_REQUIRED", "PATH_BOUNDARY", "EXISTS",
                   "NOT_EMPTY", "REPO_BOUNDARY", "OBJECT_MISSING", "MEMBER_INVALID",
                   "CONTENT_CONFLICT", "HEAD_CHANGED", "INDEX_CONFLICT", "IO_UNAVAILABLE",
                   "PARTIAL_EFFECT", "RECEIPT_UNKNOWN", "UNSUPPORTED"))


class ProtocolError(ValueError):
    def __init__(self, code, field=None, item=None, effects="none"):
        if type(code) is not str or code not in CODES:
            raise ValueError("unknown protocol diagnostic code")
        self.code = code
        self.field = field
        self.item = item
        self.effects = effects
        super().__init__(code if field is None else f"{code}: {field}")
