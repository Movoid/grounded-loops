## Decisions
Use the current SafeLoader and its merge semantics. A literal key per mapping can override an inherited value. Repeated explicit keys in a mapping, including an inline merge source, require an error. Anchor aliases without overrides and nested merges must retain their values. Preserve SafeLoader's handling of malformed YAML. Do not count inherited keys as local declarations.

In the shared format checker, concrete file dependencies denote relative reading paths. Reject filesystem roots, Windows drive or rooted forms, URI schemes and network locations. Retain dynamic reading slots, relative parent components, fragments and ordinary external Markdown links. The entry command checks syntax without reading referenced targets. The full checker still verifies containment and availability. Check inputs without looking up a rejected location.

Keep the package inventory unchanged by a successful check, including when run from a writable checkout with default Python options. Use the existing import and standard Python facilities.

The subset check exercises core plus Investigation. Document the package directory name and that other hand-selected layouts use individual entry and consumer checks. Correct SOURCES’ historic pointer at its owning document. Keep the current Markdown block location and missing-file error, both of which already locate the input. A general subset selector and a new test framework exceed the demonstrated need.

Use offline CLI regressions for the two classification failures and file inventory, plus the existing full, physical trim and strict OpenSpec checks. The gate covers structural behavior. Measure success by command status and diagnostics on the declared fixtures.
