# Product Review

Apply **Holistic Product Design** to evaluate a product as a connected whole,
not as a collection of closed issues. Use the target's actual user or consumer
goals and representative journeys, including relevant processing boundaries.
This is a read-only assessment by default. Use it independently through
`review product` or as the Product Review Loop checkpoint in Development
Orchestration. Neither route authorizes new implementation or record changes.

## Workflow

1. Establish the current product, target revision/worktree, intended users,
   existing requirements, relevant design, issue register and prior evidence.
   Determine representative first-use, repeated-use and failure/recovery
   journeys independently of the issue list. Scope the breadth to the product,
   delegated goal and risks; include adjacent functions and shared state even
   when they are not in the changed diff. State exclusions and why.
2. Read the canonical Holistic Product Design guide and relevant UI/UX guide
   at the verified reference revision. Compare structure with user goals:
   end-to-end processing order, state and error recovery; discovery,
   transitions, repeated operations, feedback; information architecture,
   screen layout and division, responsive behavior, accessibility, visual
   hierarchy, consistency and terminology. For GUI explicitly reconsider
   same-screen inline controls, split panes, tabs, separate screens, modal
   dialogs, popovers and independent windows, including navigation,
   selection/focus/scroll/unsaved-state preservation, simultaneous
   comparison and multi-window lifecycle. Review actual component choice:
   dropdowns/searchable selectors, radio buttons, switches, labels and SVG
   icons according to semantics, option count, frequency, risk and platform.
   Use the UI Component Catalog or existing component examples to compare semantic, visual and interaction consistency across representative screens; check synchronization and intentional exceptions without treating catalog-only evidence as a verified product journey. Do not prescribe these for non-GUI products.
3. Where safe and authorized, launch and operate the actual changed product
   with representative non-destructive data, recording the target revision,
   environment, journey, expected/observed outcomes, and unverified portions.
   For CLI/API/library/service use the real supported entry point or consumer
   flow. Inspect actual GUI visual output and interaction; a build, fixture,
   static mockup or unviewed capture is not actual visual or task verification.
   If launch or safe operation is unavailable, use supported static evidence
   and explicitly mark missing runtime evidence; do not claim verified UX.
   Compare before and after under comparable conditions when changes are
   evaluated. Treat observation, measurement and user-study evidence separately.
   Apply Non-Intrusive Testing from the shared contracts before launch:
   actual display/input endpoint, `shared` default for unknown/shared,
   `dedicated` only when designated by the owner. Read the host-local
   `config.json` and use `config gui-effective --display-host` for the actual
   endpoint; do not infer permission from an unknown or shared peer.
   For Web UI, prefer Headless Chrome / Edge (or Playwright's Chromium)
   with Playwright or equivalent, freely interacting in verified test-owned
   browser profiles/contexts in both modes, with no global OS input or user's
   browser profile. Do not treat a headless capture as WebView2 host or native
   OS-specific verification; never fall back automatically to the shared desktop.
   For X11-capable Linux/WSL
   strongly prefer Xvfb; freely interact within a verified isolated Xvfb even
   on `shared` hosts. For native Windows prefer a test-owned virtual desktop,
   without relying on it for input isolation. Use verified non-intrusive
   methods or isolated sessions, and obtain limited permission for unavoidable
   shared foreground interaction. Do not skip actual-app evidence.

4. Identify prioritized, concrete friction, conflicting contracts, missing
   integration, or improvement opportunities. Give affected journey/conditions,
   evidence, user impact, alternatives (including no change), recommended
   remedy and verification criteria. Do not treat subjective style, raw click
   count, or missing runtime evidence alone as a confirmed defect. Preserve
   safety, functionality, accessibility and intentional platform differences.
5. Report actionable findings and scope limits; if record updates are
   delegated, deduplicate current improvements in the canonical issue register,
   new purpose/solution proposals in the existing evolution register, future
   uncertainty in the risk record; reference existing IDs. Do not create a new
   ledger, score or quality axis. A finding, proposal, or recorded issue is not
   implementation authority. Any authorized fix follows the existing issue
   workflow and verification; recheck the affected journey after integration.

## Integration and scope

In `develop iterate` (and multi-unit stabilization), start with the baseline
Product Review, select an interval normally 5–10 work units, and repeat at that
interval, important cross-cutting changes and before the final report unless
current equivalent evidence already covers the same state. Reserve time in the
finite budget; narrow scope proportionately for small tasks. If an authorized
stop or safety limit intervenes, report what remains unverified; never extend
work or repair authority to complete a review. Review findings inform next-unit
selection within the delegated boundary and existing quality gates; do not
create a universal extra gate or redo unrelated journeys at every issue.

`review repository` focuses on actionable defects/change risks;
`review gap` on cross-cutting principle/evidence gaps;
`quality ux` on deriving or improving user-task/functional design.
Product Review focuses on connected product journeys and their actual
experience. It may recommend those workflows without automatic handoff or
expanded authority.

## DevConcord References

Retrieve the required canonical guide using the registered source and
`devconcord manage reference` at the installed package revision. Include
requesting module context; query individual paths:

- `docs/common/holistic-product-design.md`
- `docs/common/visual-design-as-code.md` (design artifacts when relevant)
- `docs/application-design/ui-component-catalog.md` (shared GUI components and cross-screen consistency)
- `docs/application-design/ui-ux-guide.md` (GUI/UX detail when relevant)
- `docs/common/non-intrusive-testing.md` (when GUI launch/interaction is relevant)
- `docs/work-management/issue-tracking.md` (when updating records is authorized)

If the workflow is unavailable, use the configured source checkout's
`scripts/manage_skills.py reference --skill devconcord --path <path> --revision installed`
(one path per invocation, with appropriate Project Scope flags if applicable).
Do not silently substitute an unverified revision. If required guidance is
unavailable, distinguish the unsupported assessment from independently observed
facts, and report the limitation.
