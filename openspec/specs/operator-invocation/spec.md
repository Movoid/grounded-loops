# operator-invocation Specification

## Purpose

Make an installed workflow callable from its public interface without prior knowledge of its internal steps, bundled neighbors or the identity of its caller.

## Requirements

### Requirement: Discover the installation, not a fixed inventory
The common entry SHALL discover actual installed entries without listing operators or maintaining a separate registry. Adding or removing a package requires no root or sibling edits. A listed candidate need not be callable; an invalid entry does not hide others. Explicit external Loops and accessible ordinary Skills need not be copied into the bundle.

#### Scenario: Change the installed set
- **WHEN** an unfamiliar operator is added and a shipped one removed in a portable installation
- **THEN** a fresh caller can discover the new promise and no longer select the absent entry from a stale menu. No automatic installation or host-specific recursive registration is necessary.

### Requirement: Bind calls from the public signature before executing
Each Loop SHALL expose one public signature with modes, named arguments and omission rules, result/assurance, applicable dependencies, effects and continuation. Inherited context need not be repeated. A caller can bind arguments or identify missing choices without reading the procedure. Calls are independent of caller identity; authorization and reviewer independence remain explicit.

#### Scenario: Plan is not a change or a permission grant
- **WHEN** binding Delivery to plan-only, explicitly authorized full change, full change without write authority, or an ambiguous request
- **THEN** respectively return the reviewed plan and stop; after an applicable spec pass proceed without asking again; return the reviewed plan identifying the missing implementation authority at the gate; or report the missing choice before work. Plan mode does not require whole-candidate review (`implementation-review#change`). If producing evidence for a plan activates a method's independent finding review, resolve that dependency before relying on the finding. The full change requires both assurances and final review on the exact candidate. An applicable supplied plan verdict may be reused, never fabricated.

### Requirement: Resolve each applicable dependency or report it
Callers and executors SHALL resolve applicable Loop, ordinary Skill and resource dependencies before dependent work, separately from arguments. An unresolved, ambiguous or incompatible prerequisite identifies the caller/mode, dependency and affected step or assurance. No silent skip, implicit install or weaker success. Unrelated modes remain usable; optional aids cannot be necessary for the promise.

#### Scenario: Transitive and ordinary dependency failure
- **WHEN** a chosen route requires a Loop which in turn needs a missing ordinary Skill, while another route does not
- **THEN** identify the broken dependency chain, block the affected work only, and allow a retry after an accessible matching binding is supplied. A routine, unfavorable domain result is not a binding failure.

### Requirement: Create extensions using the same interface
The Creator SHALL use this protocol for its own call, for comparing available contracts, for each call in a proposed composition, and for the public signature of a newly authored directory. A fresh consumer SHALL be able to bind that directory without parent history or registry edits and detect an unsatisfied prerequisite without executing the affected operation.

#### Scenario: Author, discover, bind and remove
- **WHEN** an authored operator with a conditional dependency is copied into an existing set
- **THEN** a separate consumer can bind a valid route and interpret an adverse normal return, diagnose the unavailable route, and cease discovering the extension after it is removed. A package exercise establishes interoperability at the documented boundary, not native runtime scheduling.
