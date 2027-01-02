# Shared Workflow Contracts

## Request, scope, and authority

- Preserve explicit requirements, existing design decisions, repository rules, user constraints, and issue-register source of truth.
- Route natural-language requests by intended outcome, target, and current authority. Inspect repository evidence before asking for context that can be discovered safely; resolve routine workflow choice internally, and ask only when the remaining ambiguity materially changes intent, scope, authority, or an important outcome.
- Track implementation/investigation work and blocker status in the issue register. A material open judgment may have a distinct DEC ID/state in that register (or one authorized canonical decisions file); ADRs hold durable design rationale, risk records hold possible future events, and handoffs only point to current context. Do not create duplicate sources of truth.
- Distinguish read-only assessment/planning from authorized modification. A command selects a procedure; it grants no extra permission.
- A decision recommendation is not approval; resolving a DEC does not complete or automatically unblock dependent issues. Recheck every affected issue and its other prerequisites independently.
- Protect unrelated working-tree changes. Do not contact external systems, publish, approve, commit, push, or rewrite Git history unless the user authorized that action.
- Treat important requirement changes, public compatibility breaks, data-loss risk, external side effects, and irreversible actions as approval boundaries.

## Risk-proportional analysis

Assess material impact, uncertainty, propagation, reversibility, and evidence quality. Select only relevant specialist modules and proportionate verification. Reassess after discoveries. Do not use a low-risk label to conceal unknowns or serious consequences, or use module count as a quality score. Optional lifecycle procedures do not waive basic safeguards.

## Evidence and verification

Connect requirements and contracts to observable outcomes and verification. Keep static checks, unit tests, fixtures, browser evidence, native/runtime behavior, devices, remote CI, and real-agent discovery/execution distinct. Do not claim an unobserved result. Choose independent expected behavior where useful; verify the final state after repairs.

Select local checks from the changed surfaces and their actual risks, using existing test runners and CI contracts. Do not ask the user to choose routine verification commands when the repository provides enough evidence to choose them. Keep broad CI regression coverage intact, and report checks that were not run or could not run.

### Non-Intrusive Testing

Before any GUI launch or interaction, determine the actual display/input
destination, not just the command host (including Windows apps launched
from WSL and WSLg). Treat shared, unknown, or conflicting environments as
`shared` (default). Prefer isolated rendering/input or verified
non-activating methods; do not steal the user's foreground focus, use
global mouse/keyboard input, switch the desktop, or modify the shared
clipboard. Use a narrowly scoped, explicit user authorization if
foreground interaction is unavoidable; continue independent safe checks.

For Web UI on Windows, Linux, WSL and other supported hosts, strongly
prefer Headless Chrome / Edge (or Playwright's Chromium) with Playwright
or equivalent browser automation as the first choice. Free interaction
within a verified isolated headless browser is allowed in both `shared`
and `dedicated` modes without individual foreground permission. Use
test-owned processes, profiles, contexts, data and browser-scoped input;
never attach to the user's ordinary browser profile or use global OS input.
Normally no Windows virtual desktop or Xvfb is needed for Web UI. Do not
automatically fall back to the shared desktop. A headless browser is not a
host security sandbox, and its results do not prove WebView2 host integration,
native UI or OS-specific IME, focus, DPI, accessibility and GPU behavior.

For X11-capable Linux/WSL GUI applications, strongly prefer a test-owned
Xvfb as the first choice. Even on a `shared` host, free GUI interaction
(focus, mouse, keyboard, windows, dialogs) inside the verified isolated
Xvfb is allowed without individual foreground permission. Verify the actual
X11 backend, display, input and capture destinations; prevent fallback to
WSLg or the physical display and another running instance. Use a separate
headless compositor for Wayland-only applications where appropriate. For
native Windows, prefer a test-owned Windows virtual desktop when available,
with verified non-activating launch and window-targeted interaction. A
Windows virtual desktop is not an isolated input server; never switch the
user's desktop or inject shared global input without authorization. Use an
isolated session, VM, or dedicated PC for independent foreground input.
A Windows executable launched through WSL follows the Windows path.

An owner-designated `dedicated` development environment may freely use
foreground focus, mouse/keyboard and visual interaction within its
authorized session. Verify the effective host/session designation; a
trusted user-local `~/.devconcord/config.json` owns the `gui_testing` policy.
Use read-only `config gui-effective --display-host agent|windows|unknown` from
the configured source checkout (select the actual display/input host; WSLg
and Windows executables use `windows`). `agent_host` is the default
`cross_host_priority`; `display_host` is optional. `force_cross_priority`
is false by default. An owner-declared true may cover an identified peer
without a GUI declaration, never a missing selected host, explicitly shared
host, invalid configuration or unknown display. Missing or invalid values
default to shared. The legacy `DEVCONCORD_GUI_TEST_MODE` is not authority.
Never self-grant or infer dedication from a repo file, script, idleness,
CI, WSL, or remoteness; more restrictive instructions prevail. The setting
is a policy declaration, not an OS-level isolation mechanism. Re-evaluate
when the endpoint changes; do not extend it across sessions. Serialize
foreground interactions if agents share one test desktop. Clean up only
test-owned processes; stop interfering actions rather than blindly
restoring focus or injecting more input.

Preserve actual-app visual and representative task verification. Headless
or virtual evidence does not prove OS-specific focus, IME, real GPU or
input behavior. Distinguish unverified cases; do not weaken product
behavior or completion criteria to avoid a window. Consult
`docs/common/non-intrusive-testing.md` for the canonical guide.

## Proactive Product Evolution

- Look beyond defects in the work already being examined. An improvement
  advances an existing purpose without changing its contract; an evolution
  proposal enables a new capability or a different way to achieve a user goal.
- At a useful checkpoint or before completion, record every concrete improvement
  in the canonical issue register (`ISS-####`) and every concrete evolution
  proposal in its distinct register (`EVOL-####`) if those records may be
  edited. Check duplicates and update the existing record when there is new
  evidence. Distinguish observation, value hypothesis, and unverified points.
  Do not seek a quota. Read-only or unauthorized work reports candidates and
  intended destinations without editing or creating records.
- Reuse the project's equivalent evolution record. Default to `EVOLUTION.md`
  next to the single or main issue register, linked from its top. A small
  project may use a distinct section of its single issue file, never the ISS
  or DEC table. Create the record on the first authorized use if needed.
- Capture is not adoption, approval, priority, a blocker, or an addition to
  Single/Batch/Iterate scope. Keep proposal disposition in the evolution
  register; when evaluation or implementation is authorized, link that
  scoped ISS bidirectionally without duplicating its work state. See
  `docs/work-management/issue-tracking.md` §§4.14–4.15.
- Use the optional [Evolution Intake workflow](modules/development/devconcord-evolution-intake/module.md)
  only when asked to evaluate or disposition recorded proposals. It never
  follows automatically from capture or from continuing ordinary work.

## Canonical updates and reporting

After authorized work, update only canonical records whose owned information changed and whose update is authorized. The issue register owns work/status/acceptance/evidence; DEC owns an open judgment and authority; ADR owns durable design rationale; the risk record owns future uncertainty; HANDOFF is an optional resume checkpoint. Validate IDs, links, and state against current implementation and evidence. Do not copy the same state into another record. If one required canonical update cannot be made safely, report it as incomplete and preserve the conflicting edits; do not claim the records are synchronized.

Apply Durable Information & Minimal Records: use the conversation, PR and CI for ordinary progress/completion reports, review narration and logs. Do not append them to documentation or create standalone Markdown work diaries. Only persist durable knowledge in its canonical owner, required records/current handoff, or formal report deliverables explicitly requested or defined by the project workflow; follow their retention and authority. Separate reusable guidance from project-specific operation, settings and maintainer instructions. Use configuration, lockfiles and CI as the source for mutable settings; retain only durable rationale or necessary instructions elsewhere.

Normal completion reports should lead with the outcome, relevant verification and remaining work. Keep command logs and detailed diagnosis available in their source rather than repeating them. Put failures, blockers, approval needs, material uncertainty, unverified conditions, and the next safe action first when present. Link or point to evidence when useful; expose detailed diagnostics only when they help explain an exception or the user requests them. Omit empty sections and internal module narration unless the user asks for it. Brevity must not hide failed or unrun checks, residual risk, or authority limits.

## Shared design and development principles

Apply DDD, SDD, TDD, DbC, Self-documenting Code, Terminology by Design, Holistic Product Design, UX-Driven Functional Design, Visual Design as Code, Presentation Flexibility by Design, Performance / Robustness / Replaceability / Security by Design, Observability & Diagnosability by Design, and Docs by Design where relevant. Docs as Product: prioritize reader task success, accurate versioned guidance, and discoverability; update affected documents with the change and verify material reader journeys proportionate to risk. Use doc comments for API intent and annotation comments for non-obvious constraints. Apply Dependency Maintenance proportionately: inspect relevant existing security alerts and monitoring freshness, distinguish routine updates from Security Update Fast Path, and verify actual resolved versions and regressions without inventing approval or a new ledger. Apply Environment Reproducibility: record persistent project tooling and dependency requirements in manifests/lockfiles or existing canonical setup definitions; document required platform, native and external executable prerequisites not covered there, without duplicating resolved package lists. Update affected declarations and instructions with the change; verify reconstruction in a clean environment proportionate to risk and distinguish unverified targets. Do not install onto shared or system environments without the appropriate authorization. Apply Isolated Experimentation: prefer an authorized user/project-local isolated environment for additional language packages, a preconfigured isolated container (rootless preferred) for system dependencies or elevated experimental operations, and a dedicated VM for kernel/driver or stronger isolation needs. Host sudo, daemon installation/configuration, or other host changes require explicit authority; avoid privileged containers, host sockets, broad host mounts, and sandbox bypass. Limit resources, credentials, and writable scope; clean up only experiment-owned resources and keep evidence scoped to the real environment. A dedicated GUI mode does not grant host administrative privileges. The canonical issue register remains the work-tracking source of truth; do not create duplicate risk or quality ledgers.

### Holistic Product Design

Treat the canonical issue register as the work source, not the product completion model. Follow representative end-to-end user/consumer journeys across feature boundaries. In multi-unit development reserve Product Review Loop checkpoints at start, typically every 5–10 work units, after material cross-cutting changes, and before the final report. Scope the review proportionately and reuse current equivalent evidence; respect safety, finite budgets and authority. A standalone `review product` is read-only; use existing issue/evolution/risk records only when updates are delegated. Do not add a score or parallel tracker.

### Terminology by Design

For material concepts, trace meaning from requirements and domain models to code identifiers, types, states, API/CLI/configuration, UI and localized labels, documentation, tests and operational evidence. Reuse the existing vocabulary source, distinguish homonyms, synonyms and context boundaries, and map intentional aliases rather than requiring identical spellings. Keep compatibility of public and persisted identifiers; verify affected contracts and accepted aliases. Prefer a shared definition for the same controlled vocabulary where useful; do not create a mandatory terminology ledger or separate score. Apply the canonical reference in `docs/common/terminology-design.md` when needed using the installed-revision reference flow.

### UI Component Catalog

For GUI products with multiple screens or shared components, actively maintain a proportionate product-specific UI Component Catalog or existing gallery from design onwards. Discover and reuse existing parts before adding new ones; compare semantics, variants, states, tokens, terminology, and interactions across screens. Link to canonical contracts and implementation/examples; synchronize material changes, distinguish static SVG, interactive mockups and live component evidence, and verify real journeys separately. Small products can use existing docs or examples; no mandatory separate catalog, new quality axis or toolkit wrapper. See `docs/application-design/ui-component-catalog.md`.

### Visual Design as Code

Prefer SVG for static screen design, HTML/CSS with minimal JavaScript for interactive mockups, and Mermaid or SVG for sequence, state, flow and architecture diagrams. Choose by purpose and maintainability, not a mandatory artifact set; retain suitable existing design tools and avoid independent duplicate sources. Keep editable assets and relative references aligned with requirements, safe local fixtures and actual rendering; distinguish source review, rendering, mock interaction and real implementation evidence. See `docs/common/visual-design-as-code.md`.

### Presentation Flexibility by Design

Separate human presentation from domain meaning, operation authority, persisted values, stable identifiers and machine output. Define appropriate support for locale/language resources, replaceable semantic theme tokens, typography, density, layout, scaling and accessibility. Respect user/system preferences, effective values, change timing and fallback; preserve safety signals and task state. Verify representative combinations and affected real UI rather than assuming all themes or languages are necessary. See `docs/application-design/presentation-flexibility-by-design.md` and the UI/UX guide.

### Configuration by Design

Keep typed defaults in application code and load explicit overrides from a
configuration file or database. Normally expose tunables that vary by user
preference or operating context; preserve invariants, safety limits and
authority separately. Define scope, precedence, validation, effective value
and source, application timing, persistence, migration and reset. Reset
removes the scoped override. For hard-to-navigate GUI settings, design and
verify settings search through to change and reset; no GUI is required for
headless projects. See `docs/application-design/configuration-by-design.md`.

For client/server products, separate server or tenant policy, per-account
preferences, and device-local settings by ownership, authority and sync scope.
Enforce policy and account/tenant isolation on the server, not in the UI alone.
A personal reset must not change shared or other users' settings.

For selected organization-managed preferences, keep organizational defaults,
edit/reset permission, forced values and allowed ranges separate. Resolve
valid candidates in this order: forced value, explicit personal override,
organization default, application default. Apply permission independently.
Validate against current server policy; forcing or narrowing a range must
not destroy the stored preference. On removal revalidate before restoring
it. Show permitted provenance, restrictions, and reset outcome.

## References

Use installed-revision reference when version-pinned shared guidance is required and available. Verify source identity, commit, manifest, package integrity, path, and symlink safety through the CLI. On failure, do not silently substitute another revision or online content. State unavailable evidence and decide whether the workflow can safely continue.

## Completion and stopping

Complete only the authorized scope with proportionate verification and required documentation/evidence updates. Stop when the scope is complete, an approval or unresolved material decision is required, the environment is unsafe, required evidence cannot be obtained, or a finite budget is exhausted. Report changed artifacts, verification performed and not performed, remaining risks, and the reason for stopping.
