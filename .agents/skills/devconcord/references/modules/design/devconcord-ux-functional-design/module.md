
# UX-Driven Functional Design

For asynchronous cancellation, this workflow defines the user's action, feedback,
and visible state; `devconcord-design-robustness` defines stop/commit/recovery
and consistency guarantees; when available, `devconcord-observability-design`
defines useful diagnostic evidence. `devconcord-issue-driven-development` can
execute an authorized issue and track its evidence. These are separate
workflows, not automatic handoffs.

## Workflow

1. Establish the target users, context, important tasks, success outcomes, frequency, input modes, error impact and known evidence. Mark hypotheses and unknowns.
2. Use relevant HCD, JTBD, mental/conceptual models, Norman action cycle, Nielsen heuristics, Hick–Hyman/Fitts, cognitive load, recognition, progressive disclosure, information architecture, error prevention/recovery, accessibility, feedback and consistency principles as reasoning tools—not a mandatory checklist.
3. Derive task flows, operations, state transitions, discoverability, primary/secondary actions, reversibility/confirmation, feedback and recovery. For async or bulk work, define progress, cancellation point, partial success, retry/idempotency and consistency in the application/domain contract, not only in UI controls.
4. Convert the rationale into verifiable TASK/REQ acceptance criteria and suitable user, accessibility, state-machine, boundary or integration tests. For stateful work, derive expected transitions from the application/domain contract rather than a list of generic UI states. Link source evidence → task → requirement → design/use case → acceptance → evidence using existing project records; do not require a separate matrix for small projects.
5. Fit the user touchpoint: GUI-specific keyboard/touch/screen-reader behavior only where applicable; CLI command, output, exit/error contract for CLI; stable API and diagnostics for library/service.
6. Review conflicts with performance, robustness, security and replaceability. Record consequential tradeoffs in the project's ADR process.
7. For GUI work, when a mockup would resolve meaningful ambiguity or risk, create or update a proportionate, editable representation. Apply Visual Design as Code: Markdown captures task, information hierarchy, states and acceptance criteria; prefer SVG for static screen layout, HTML/CSS with minimal JavaScript for interactive mockups, and Mermaid or SVG for sequence/state/architecture diagrams. Choose by purpose; avoid independent duplicate sources. Reuse existing design tools when appropriate. Keep previews self-contained where practical; avoid external resources and unsafe insertion of untrusted content. Do not require a separate design document or a web implementation for native UI.
8. For GUI implementation changes, trace the meaning of the diff to existing UI requirements, decisions, design documents and mockups. Include ViewModel, application/domain state, async and error/recovery behavior when they affect user-visible behavior; file paths/extensions alone do not determine impact. Classify each relevant asset as needing update, no update, uncertain, already stale, or absent/out of scope. Update confirmed design changes in the same change unit when practical. If deferred, record target, mismatch/impact, reason, follow-up condition or existing issue ID, and how readers/agents will know the asset is stale. Do not create a mockup just because none exists or update it for internal changes with no UI impact.
9. When design and implementation disagree, compare approved requirements/decisions, change intent and verification evidence; do not silently treat the implementation as approval to change requirements. Distinguish implementation defects, stale design assets, intentional platform differences, unresolved conflicts and minor presentation differences. Do not use a confirmed stale mockup as unqualified current-spec evidence; retire assets and references when their maintenance value ends.
10. Review source structure and rendered appearance separately. Exercise important mock interactions when useful, but do not treat mock behavior as application evidence. After implementation, compare task intent, information priority, operations, states and acceptance criteria; pixel equality is not a universal acceptance condition. Verify native platform behavior in the actual target environment where applicable.

### User-friendly and component-oriented GUI

Inspect existing components, standard controls, tokens and examples before
creating GUI components. Prefer reuse, composition, then compatible extension;
create new components when contracts do not fit. Share equivalent semantics and
behavior, not just appearance. Avoid premature abstraction, one-to-one wrappers
and flag-heavy components. Define important component contracts and state
ownership; keep domain guarantees outside widgets. Make components discoverable
through code, examples or a proportionate gallery. Actively maintain a UI Component Catalog for multi-screen or shared-component GUI products, starting with design. Compare use across screens, semantics, variants, states, tokens and behavior; synchronize canonical contracts and implementation references. Distinguish SVG, interactive mockups and real component previews. See `docs/application-design/ui-component-catalog.md`.

Apply Presentation Flexibility by Design: separate localized resources, semantic theme tokens and adaptive presentation from operation meaning, data and authority. Define supported choices, fallback, effective settings and representative verification, retaining task state when presentation changes.

Design typography, target size, padding, spacing, alignment, density, hierarchy
and semantic distinctions for the actual tasks, input modes, locale, scaling
and themes. Use consistent SVG semantics and styles, text for ambiguous or
important actions, and distinguish icon geometry from hit area. Do not rely on
color alone or impose fixed sizes across platforms.

Select controls by value semantics, choice count, precision, application timing
and error impact: free text, exact number input with units and bounds, checkbox
for independent selection, switch for immediate binary settings, radio or
segmented control for visible exclusive choices, searchable selection for many
choices, slider for continuous adjustment with current value and exact entry
when needed, and appropriate OS pickers. Explain apply/save/restart behavior.
Apply Holistic Product Design when reconsidering information structure across
tasks. Compare same-screen inline controls, split panes, tabs, separate screens,
modal dialogs, popovers and independent windows based on simultaneous
comparison, repeated operations, information density, context continuity and
platform. Preserve or explicitly handle selection, scroll, focus, unsaved edits
and navigation when switching tabs or windows; verify state synchronization
and lifecycle for multiple windows. Do not hide simultaneous information in
tabs or force long/repeated workflows into modal interactions. Use
`review product` to inspect connected journeys independently of issue scope.

Prefer inline feedback, popovers, panels or nonmodal windows when interruption
is unnecessary. Reserve modal dialogs for tasks that require a response or
focused short work; define focus, dismissal, cancellation, unsaved data and
async outcomes. Avoid unnecessary confirmations and nested modals.

Check source structure, rendered hierarchy and important interactions separately.
Verify applicable component states and consumers across themes, scaling, long
labels and input modes. Share semantic tokens, assets and framework-independent
contracts where useful, not forced rendering APIs. See the canonical UI/UX
guide for contextual starting dimensions. Do not demand a gallery or GUI
artifacts for every project.

### Visual craft and aesthetic quality

For GUI work, explicitly design for a polished, harmonious appearance as well
as usability. Fit the product's visual direction and platform; examine overall
composition, focal point, balance, alignment and proportions, spacing rhythm,
typography, palette and surface hierarchy, consistent geometry and icons, and
details across relevant states. Use shared tokens and components rather than
ad hoc decoration. Avoid enforcing a fashionable style or ornamental effects.
Do not trade away readability, interaction, accessibility, security or
performance for appearance.

For important visual changes, inspect rendered screens or rendered editable
mockups, including representative themes, scaling, long labels and states.
Compare before/after where useful; distinguish mockup evidence from real GUI
execution and report unrendered work as visually unverified. Ground findings
in visual intent, concrete inconsistencies and product/user impact; aesthetic
improvements can be valuable without being functional defects. Use existing
UI/UX quality and issue records, not a new scoring axis.

### Interface refinement: reduce competition, not capability

For representative GUI views, identify the current object and state, the
primary next action, and information needed to make that decision. Keep these
and critical warnings visible where needed. Put conditional actions in context
and rare controls behind clearly labelled disclosure; show a summary when a
hidden setting or filter is active. Consolidate competing duplicate controls
without removing accessible or efficient expert paths. Preserve useful density
for comparison work; do not default to sparse layouts or overflow menus. Try
grouping, clearer labels, and visual hierarchy before hiding controls. Show
rare but critical recovery actions when the failure occurs. Preserve position,
selection, and focus where possible when panels open or close or the view resizes.

For material changes, compare rendered views and representative novice and
repeat-use tasks, including the route to advanced options and back. Record
concrete friction, such as mistaken actions, repeated expansion, or extra
navigation, when relevant. Distinguish designer walkthroughs from actual user
evidence. Do not claim an improvement based on appearance alone.

### Runtime visual verification

After a meaningful GUI implementation change, launch the actual changed app
using its documented build/run path in an authorized, isolated test environment
and inspect the rendered screen or an actual app capture with visual capability.
Check affected representative screens, states, interaction paths, themes, sizes,
scaling, locales and GUI backends/OS as relevant to risk; inspect visual craft,
readability, layout, geometry, icons and clipping. Fix findings within scope and
reinspect the corrected rendering, including important shared-component consumers.

A build, passing unit tests, generated screenshot not actually viewed, DOM or
mockup alone is not actual-app visual evidence. Headless or virtual-display
rendering may cover faithfully rendered appearance, not untested native OS,
input or assistive-technology behavior. Distinguish visual inspection, actual
interaction and data/state verification. Record revision, run method, environment,
screens/states, observations and limitations in existing evidence records.
Avoid production side effects, private data in captures and unnecessary artifacts.
If launch or visual inspection is unavailable, report the specific reason,
unverified scope and required checks; do not claim visual completion. Use the
existing completion/review process for material pending verification. Do not
require app execution for non-GUI or design-only work without a runnable UI.

### Continuous user experience

Evaluate first-use discovery, learning, repeated-task efficiency and cognitive
ergonomics. Use clear primary paths, contextual help, meaningful defaults,
progressive disclosure and appropriate expert paths (shortcuts, search, batch
operations or presets) without hiding essential actions or warnings. Keep
multiple action paths semantically consistent and share use cases when useful.
Consider decision count, attention, input-mode switches, fatigue and interruption
cost, not only click count. Do not mandate every accelerator or onboarding flow.

For GUI, design predictable input feedback, stable control locations, focus,
selection and scroll anchors across updates; distinguish acceptance, progress
and committed results. Prefer proportionate notifications and meaningful motion.
Measure important response, first useful display and completion latency against
representative workloads; consider incremental rendering, virtualization, caching,
prefetching and background work only when warranted and safe. Do not fake progress.

Design prevention, detection, explanation, recovery and continuation together.
Preserve valid inputs and context where safe; make partial results, retry,
undo/redo and resume semantics truthful. Consider graceful degradation.
For valuable state restoration, define owner/scope, lifetime, persistence,
validation, reset, privacy, version and environment changes; do not restore
stale selections, secrets or other users' state indiscriminately or replay
destructive operations. Reconcile actual processing state before resuming.

Fit personalization, density, theme, input and platform conventions to real
needs. Use concrete localized microcopy, distinguish empty/error/loading states,
and provide honest feedback that supports trust, autonomy and satisfaction.
Avoid manipulative or intrusive engagement patterns.

Choose task-based evaluation proportionate to impact: first-use, repeat use,
long sessions, interruption/recovery, latency and satisfaction where relevant.
Distinguish source review, mockup, real interaction, measurement and actual user
study; do not require telemetry, fixed thresholds or new scoring axes for all
projects. Apply only relevant user touchpoints to non-GUI products. See the
canonical UI/UX guide for detailed criteria.

### Settings UX

When categories alone make GUI settings hard to find, design search across
labels, descriptions, synonyms, and former names; show location, match, and
permitted effective/default values. Support keyboard navigation to the exact
setting, relevant filters (changed, advanced, restart required), and no-result
recovery. Verify discover → navigate → change → reset as a user task; include
save failure, restart-required states, and managed or hidden settings. Never
index or reveal secret values or disallowed settings. For small or headless
products use a proportionate list, help, or effective-value inspection instead
of requiring a GUI or a large search stack.

## Accessibility and state verification

- For GUI tasks, select accessibility requirements for the actual platform and input modes. For Web, state the applicable WCAG version, conformance level and scope when the requirement calls for conformance. For native UI, verify the target OS accessibility APIs and assistive technologies; do not translate CSS-pixel thresholds directly to logical or physical pixels. For CLI, API and service touchpoints, define only their relevant accessible interaction and output contracts.
- Turn applicable needs into observable acceptance conditions: keyboard completion, visible focus and non-conflicting shortcuts; accessible name/role/state/value/description, reading order, error association and dynamic status announcements; contrast, scaling, high contrast, reduced motion, non-color cues, target size, long/localized text, cognitive load, or alternatives to drag gestures. Select only conditions relevant to the user's task, platform and risk, using the UI/UX guide for detailed criteria. Automated scans are partial evidence; do not claim full conformance or assistive-technology usability from them alone.
- For each important transition, record the trigger, precondition, application/domain result, available next actions, user feedback (including assistive technology where applicable), and persistent side effects. Verify success, failure, cancellation, partial success and retry only where those outcomes exist. A hidden progress indicator does not prove work stopped or data is consistent; connect UI tests to integration/state verification when the contract crosses into processing or persistence.
- Keep evidence categories distinct: requirements/source review, rendered mockup, mock interaction, automated UI/accessibility checks, keyboard or assistive-technology operation, native OS execution, application state/data verification, and user task evaluation. Report which were actually performed and what remained unverified.

For application-defined GUI icons, use SVG geometry as the source of truth, not
emoji, glyphs, or icon fonts. Prefer a shared component that renders inline SVG
for Web or HTML-based GUI; bundled SVG sprites or image assets are valid
alternatives. On native platforms without SVG support, derive raster variants
from the same source at build time. Keep ordinary text and user content outside
this rule. Give icon-only controls accessible names, hide redundant decorative
artwork, and check meaning and legibility across supported themes and display
scales. Separate geometry from theme color in the component contract:
inherit the existing foreground by default, add semantic color roles only
when their meaning differs, and verify theme switching and legibility on
actual backgrounds in relevant states. Document meaningful fixed-color
exceptions such as logos. Native and raster implementations must preserve the
same theme behavior, not fall back to fixed colors for functional icons.

For human-facing quantities, use shared locale-aware formatting. Show a
readable capacity unit and the exact byte count in details; compact lists may
lead to a keyboard- and touch-accessible exact-value view and copy action.
Keep decimal and binary units distinct. Show exact values alongside a decision
threshold if rounding could mislead. Do not format numeric-looking identifiers
as quantities or use rounded display text for sorting, calculations,
validation, or machine interfaces. Verify unit boundaries and exact-value
access for the affected user flows.

## Quality check

The output must explain why a user need implies a function or behavior, how success/failure is observable, and how the acceptance condition can be verified. For GUI work, choose design artifacts and mockup fidelity in proportion to ambiguity, risk and project scale; consider design-asset impact when implementation changes; and distinguish source review, rendered visual review, interaction checks, accessibility/assistive-technology evidence and implementation evidence. Naming usability theories without a resulting design decision is insufficient.

## DevConcord References

When one of these canonical references is needed, use `devconcord manage reference` if available. Identify this workflow as the requester and pass only the needed repository-relative path.

- `docs/common/visual-design-as-code.md`
- `docs/application-design/ui-component-catalog.md`
- `docs/application-design/ui-ux-guide.md`
- `docs/application-design/configuration-by-design.md`
- `docs/application-design/ui-ux-quick-reference.md`
- `docs/application-design/templates/requirements.md`
- `docs/common/ai-assisted-development.md`

If the Reference workflow cannot be selected, run the configured source checkout's `scripts/manage_skills.py reference --skill devconcord --path <path> --revision installed` directly. For a Project Scope installation, also pass `--scope project --target <target-repository>`. Do not silently switch revisions or claim unread material was applied. If a required reference cannot be read, stop; if it is optional, report the failure and continue the self-contained workflow.

## References

The GitHub `main` links below are for browsing and may show newer material than this workflow. Use the `DevConcord References` CLI flow above for authoritative, version-pinned guidance; online content is not an automatic fallback.

- [DevConcord UI/UX design guide](https://github.com/namba3/DevConcord/blob/main/docs/application-design/ui-ux-guide.md)
- [Requirements template](https://github.com/namba3/DevConcord/blob/main/docs/application-design/templates/requirements.md)
