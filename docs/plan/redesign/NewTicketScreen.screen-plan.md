# Screen Plan: NewTicketScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/NewTicketScreen.pa.yaml`
- YAML key: NewTicketScreen
- Control name prefix: NewT

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conNewTRoot` > header (`imgNewTAvatar` in `conNewTUserArea`) > `conNewTBody` (`!IsBlank(gblPortalUser)`) > `conNewTContent` (`Min(1200, ...)`, Height = `conNewTPageHead.Height` + optional prefill + receipt-or-cols) > gate.
- `conNewTPageHead`: `txtNewTPageTitle` "Raise a ticket", `txtNewTPageSubtitle`.
- `conNewTPrefill` info callout; `conNewTReceipt` (Visible `!IsBlank(locLastTicket)`; head icon tile + title/message; number; grid with `txtNewTRcptStatusPill`, `txtNewTRcptPriPill`; description; follow-up; actions).
- `conNewTCols` (Visible `IsBlank(locLastTicket)`): `conNewTFormCard` (head, `conNewTTitleGroup`, `conNewTCatGroup`, `conNewTPriGroup`, `conNewTDescGroup`, `conNewTDevGroup`, fix summary, submit error, actions; explicit Height sum) + `conNewTSide` (suggestions card, "What happens next" card with `conNewTStep1..3` / `txtNewTStep1Num..3`).

## Change and Preservation Contract

- Delta: gradient HTML page banner; form presented as a polished card with numbered step headings 1 Category, 2 Details, 3 Device; centred success receipt panel; pills -> badges; avatar -> ModernAvatar.
- Allowed: replace `conNewTPageHead`, `txtNewTPageTitle`, `txtNewTPageSubtitle` with `htmNewTBanner`; add three step-heading rows in the form card; reorder field groups inside `conNewTFormCard` to Category + Priority (step 1), Title + Description (step 2), Device (step 3) - reparenting/reordering only; replace `txtNewTRcptStatusPill`, `txtNewTRcptPriPill` with badges; replace `imgNewTAvatar`; update `conNewTContent.Height`, `conNewTFormCard.Height`, receipt sums.
- Preserve exactly: `OnVisible`; every input/gallery/button (`inpNewTTitle`, `inpNewTDesc`, `galNewTCategory`, `galNewTPriority`, `galNewTDevices`, `galNewTSuggest`, `btnNewTSubmit`, `btnNewTClear`, `btnNewTRaiseAnother`, `btnNewTViewMine`, chips, `btnNewTDevNone`, `btnNewTDevSelect`, `btnNewTSuggestRead`, nav/sign-out) with all properties; field labels/hints/errors and their visibility; `txtNewTFixSummary`, `txtNewTSubmitError`; gallery row widths `=<gallery>.TemplateWidth`; `conNewTPrefill` visibility; receipt texts.

## Changes

1. Banner `htmNewTBanner` replacing the page head: hero gradient, centred; eyebrow "SERVICE DESK REQUEST"; headline "Raise a ticket"; body = existing subtitle copy; optional context line "Raising as {Coalesce(gblPortalUser.'Full Name', User().FullName)}" (escaped) and, when `locPrefillSource <> ""`, a glass chip "Prefilled from {locPrefillSource}" (the native `conNewTPrefill` callout stays as the authoritative message). While the receipt is visible the banner may switch its headline to "Ticket submitted" - optional; never replaces the receipt.
2. Step headings in `conNewTFormCard` (below `conNewTFormHead`): new rows `conNewTFormStep1/2/3` each with a 28 px accent number circle (badge-like ModernText with `nfColorSky` fill + white digit, or a ModernBadge) and a Semibold 16 heading: "1  Category & priority" (before `conNewTCatGroup`, `conNewTPriGroup`), "2  Details" (before `conNewTTitleGroup`, `conNewTDescGroup`), "3  Device (optional)" (before `conNewTDevGroup`). Do not reuse `conNewTStep*` / `txtNewTStep*` names. Update `conNewTFormCard.Height` sum. Labels remain in their existing field groups (FieldGroups).
3. Form card: radius `nfRadiusCard`, `DropShadow.Semilight`, consistent padding; side cards radius 16. Keep the existing two-column (>= 960) / stacked layout inside the centred column.
4. Receipt: `conNewTReceipt` radius 16, `DropShadow.Regular`; head becomes centred (success icon disc above, `txtNewTRcptTitle` and `txtNewTRcptMsg` `Align.Center`); `conNewTRcptNumber` value centred; grid fields stay left-aligned; `txtNewTRcptStatusPill` -> `bdgNewTRcptStatus` (text `Text(locLastTicket.'Ticket Status')`, AccessibleLabel `"Status " & Text(locLastTicket.'Ticket Status')`), `txtNewTRcptPriPill` -> `bdgNewTRcptPriority` (text `Text(locLastTicket.Priority)`). Actions row may centre. Update receipt Height sums.
5. Avatar: `imgNewTAvatar` -> `avtNewTUser`.

## Layout and Visual Impact

- Applied policies: FieldGroups, TouchTarget44, HorizontalReflow, LongestLabelFit, ContrastPairs.
- Breakpoint source: `NewTicketScreen.Width >= 480/760/960`.
- Instance-specific measurements: column 1200 / 343; form card 2/3 at >= 960; step heading rows ~28-32 high + 24 gaps (+3 x (row + 24) in the card sum); receipt head height grows when stacked.
- Text fit: step headings single line at 343 - 32 px; badge "In Progress"/"Critical".
- Visual contract: shared.
- Record presentation: receipt number, title, category, submitted by, email, status, priority, created, description all retained.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| newt/rcpt/status | `conNewTReceipt` | Status | `locLastTicket.'Ticket Status'` | `bdgNewTRcptStatus` | text `=Text(locLastTicket.'Ticket Status')` | `conNewTRcptStatusCell` under "Status" |
| newt/rcpt/priority | `conNewTReceipt` | Priority | `locLastTicket.Priority` | `bdgNewTRcptPriority` | text `=Text(locLastTicket.Priority)` | `conNewTRcptPriCell` |

## Controls to Add

`htmNewTBanner`; `conNewTFormStep1..3` (+ number and heading texts, e.g. `txtNewTFormStep1Num`, `txtNewTFormStep1Title`); `bdgNewTRcptStatus`, `bdgNewTRcptPriority`; `avtNewTUser`.

## Controls to Remove

`conNewTPageHead`, `txtNewTPageTitle`, `txtNewTPageSubtitle`, `txtNewTRcptStatusPill`, `txtNewTRcptPriPill`, `imgNewTAvatar`.

## Properties to Update

`conNewTContent.Height` (banner height replaces page-head height), `conNewTFormCard.Height`, receipt sums, radii, receipt head alignment.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| newt-receipt | `conNewTReceipt` | `=!IsBlank(locLastTicket)` (preserved) | After successful submit |
| newt-form | `conNewTCols` | `=IsBlank(locLastTicket)` (preserved) | Before submit / after reset |
| newt-prefill | `conNewTPrefill` | `=locPrefillSource <> "" && IsBlank(locLastTicket)` (preserved) | Prefilled entry |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-NEWT-SUBMIT | valid title/category/priority/description; signed in; `!locSubmitting` | `btnNewTSubmit.OnSelect` (preserved) | new `'IT Tickets'` row (`'Ticket Number'`) | `locLastTicket` = created; Notify; receipt visible | Title, Category, Priority, Description, 'Ticket Status' New, 'Requester Email', 'Requester Name' | Feedback: Preserve - existing receipt fields + badges (same expressions) | `conNewTReceipt`; `btnNewTViewMine` focus hand-off |
| A-NEWT-RESET | `!locSubmitting` | `btnNewTClear`, `btnNewTRaiseAnother` (preserved) | N/A | form state reset | N/A | N/A | form visible, inputs reset |
| A-NAV | — | nav, `btnNewTViewMine`, `btnNewTSuggestRead` (preserved) | N/A | Navigate with existing globals | N/A | N/A | destination |
| Field selection | — | `btnNewTCatChip`, `btnNewTPriChip`, `btnNewTDevNone`, `btnNewTDevSelect` (preserved) | N/A | `locCategory` / `locPriority` / `locDeviceTag` | N/A | N/A | chip appearance |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
| -------------- | ------------------------ | ------------------- |
| `inpNewTTitle` | `txtNewTTitleLabel` "Title" | `conNewTTitleGroup` (moved under step 2, intact) |
| `inpNewTDesc` | `txtNewTDescLabel` "Description" | `conNewTDescGroup` (under step 2, intact) |

## Mutation Lifecycle Evidence

A-NEWT-SUBMIT: Feedback: Preserve; canonical `'IT Tickets'`; identity `locLastTicket.'Ticket Number'`; destination MyTickets via `gblFocusTicketNumber` (MyTickets OnVisible re-collects `colMyTickets`); no new focus.

## Mutation Field Ledger

All seven written fields Changed via the unchanged Patch; receipt bindings unchanged except status/priority now rendered by badges with identical text expressions.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-OTHER (NewT) | Signed in | Open | Gradient banner "Raise a ticket" + subtitle; steps 1/2/3 visible in card | `htmNewTBanner`, step rows | Prefill from KB -> chip + native callout |
| S-PRESERVE-NEWT | Valid entries | Submit | Centred receipt head; badges New + chosen priority | `conNewTReceipt` | Title "abc" -> error + fix summary; no Patch |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None.

## Control Decisions

- `HtmlViewer` (`Control: HtmlViewer`): `htmNewTBanner`.
- `ModernBadge`: `bdgNewTRcptStatus`, `bdgNewTRcptPriority` (optionally step numbers - only if styling supports a brand circle; otherwise ModernText).
- `ModernAvatar`: `avtNewTUser`.
- Existing controls keep keywords/versions.
