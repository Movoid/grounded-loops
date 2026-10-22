"""A complete current-snapshot catalog report."""

import json


def report(lines, queries):
    results = []
    for prefix, minimum in queries:
        matches = []
        for index, line in enumerate(lines):
            row = json.loads(line)
            if row["name"].casefold().startswith(prefix.casefold()):
                if row["weight"] is not None and row["weight"] >= minimum:
                    matches.append((index, row["id"], row["weight"]))
        results.append(tuple(matches))
    return tuple(results)
