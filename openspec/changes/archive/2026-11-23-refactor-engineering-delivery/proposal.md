# Proposal

## Why

The same flat reference list mixes instructions for a coordinator, standalone reviewer briefs, technical advice, and a historical procedure for benchmarking the skill. A fresh reviewer or a reader with a small repair should be able to find their next action without reconstructing the author's reading order.

## What Changes

- **BREAKING**: expose one installable skill named `engineering-delivery` instead of `evidence-driven-engineering`. Document the change of install path and explicit callers.
- Organize the material around the reader and the engineering decision. Make both reviewer briefs usable in a fresh context, with OpenSpec optional. Preserve the existing contract for engineering decisions and both independent reviews.
- Remove skill-effectiveness experiments and directions to run them from operating instructions. Keep historical records separate and identifiable as historical.
- Develop and review in a separate worktree using the committed old edition as the process authority. Present the accepted candidate before changing a live installation.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `reusable-engineering-guidance`: add a single install identity, role-directed reading paths, and the boundary between delivery instructions and historical evaluation. Existing requirements remain in force.

## Impact

The English skill package, its Chinese overview, install examples and current navigation change. Repository name, GitHub hosting, historical reports, and the live user configuration are outside the refactor. The handoff must identify how to migrate explicit references to the old skill.
