# Screen Plan: AccessDeniedScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/AccessDeniedScreen.pa.yaml`
- YAML key: AccessDeniedScreen
- Control name prefix: Deny

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conDenyRoot` (scroll) > `conDenyHeader` (top bar: brand + `btnDenySignIn`; nav bar KB/Status) > `conDenyContent` (Height = Max(screen - 172, padding + `conDenyBody.Height`)) > `conDenyBody` (centred `Min(1000, ...)`; horizontal >= 960: `conDenyMainCard` 2/3 + `conDenySupportCard` 1/3; stacked below).
- `conDenyMainCard` children: `conDenyReasonRow` (`icoDenyReason`, `conDenyReasonMeta` > `txtDenyStatusPill` + `txtDenyEyebrow`), `txtDenyTitle`, `txtDenyExplain`, `conDenyLocked`, `conDenyAttempt` (`txtDenyOutcomePill` + attempt fields), `txtDenyCheckedNote`, `conDenyActions` (`btnDenyRetry`, `btnDenyRequest`, `btnDenyBack`), `txtDenyRetryError`, `txtDenyRequestError`, `conDenyReceipt` (`txtDenyReceiptStatusPill`, `txtDenyReceiptPriorityPill`, fields). Card `Height` is an explicit sum referencing these children; many text heights are estimated from `conDenyMainCard.Width`.
- No user avatar on this screen.

## Change and Preservation Contract

- Delta: centred, illustrated, reason-aware HTML status panel; reason / attempt / help / contact sections restyled as consistent cards (radius 16, inner panels 12); pills -> ModernBadge; receipt head centred.
- Allowed: add `htmDenyStatus`; remove `conDenyReasonRow` (with `icoDenyReason`, `conDenyReasonMeta`, `txtDenyStatusPill`, `txtDenyEyebrow`), `txtDenyTitle`, `txtDenyExplain` (display-only, reason-derived copy moves into HTML); replace `txtDenyOutcomePill`, `txtDenyReceiptStatusPill`, `txtDenyReceiptPriorityPill` with badges; update `conDenyMainCard.Height`, `conDenyContent.Height`, `conDenyBody.Height`, `conDenyReceiptPills` sizing.
- Preserve exactly: `OnVisible`; `btnDenyRetry`, `btnDenyRequest`, `btnDenyBack`, `btnDenySignIn`, `btnDenyNavKb`, `btnDenyNavStatus` (OnSelect, DisplayMode, Text, Visible, AccessibleLabel); `conDenyLocked` visibility (`gblDenyReason = "Locked"`); `conDenyAttempt` (`!IsBlank(gblLastSignIn)`); `txtDenyCheckedNote`, `txtDenyRetryError`, `txtDenyRequestError`, `conDenyReceipt` visibility and text formulas; support/contact card content and visibility (`nfPrimaryContact`); column width `Min(1000, ...)`.

## Changes

1. Status panel `htmDenyStatus` (HtmlViewer) placed at the top of the content column spanning its full width (above `conDenyBody`), or at the top of `conDenyMainCard` - builder chooses; centred content: a large circle illustration (danger tone when `!IsBlank(gblDenyReason)`, neutral when blank) containing a glyph per reason (NotRegistered: person/"?" style, Disabled: `&#10005;`, Locked: padlock-like glyph from basic entities or "!", blank: `i`); a small status label "Access denied" / "No attempt"; eyebrow = existing `txtDenyEyebrow` Switch copy; title = existing `txtDenyTitle` Switch copy; explanation = existing `txtDenyExplain` Switch copy (escape `User().Email`). Background: `nfCssHeroBg` (or a softened danger-to-indigo treatment) with `nfCssPanel`; text white, contrast >= 4.5:1. Same copy, same reason branches as today.
2. Cards: `conDenyMainCard`, `conDenySupportCard` Radius* `nfRadiusCard`; inner panels (`conDenyLocked`, `conDenyAttempt`, `conDenyReceipt`, `conDenyContactNone`, error/checked texts) `nfRadiusInner`; consistent card headers for attempt / help / contact sections (icon tile + Semibold heading).
3. Badges: `txtDenyOutcomePill` -> `bdgDenyOutcome` (text `Text(gblLastSignIn.Outcome)`, success/danger); `txtDenyReceiptStatusPill` -> `bdgDenyRcptStatus` (text `Text(gblAccessRequestTicket.'Ticket Status')`); `txtDenyReceiptPriorityPill` -> `bdgDenyRcptPriority` (text `Text(gblAccessRequestTicket.Priority)`); keep the "Status"/"Priority" caption labels.
4. Receipt head (`conDenyReceiptHead`: `icoDenyReceipt` + `txtDenyReceiptHeading`) and `txtDenyReceiptNumber` centred (stack icon above heading if needed); remaining receipt fields stay left-aligned.
5. Update every height sum and width-estimated height formula that referenced removed children or the card padding.

## Layout and Visual Impact

- Applied policies: HorizontalReflow, TouchTarget44, LongestLabelFit, ContrastPairs.
- Breakpoint source: `AccessDeniedScreen.Width >= 480/760/960`.
- Instance-specific measurements: column 1000 at 1366; main card `(Parent.Width - 24) * 2 / 3` at >= 960; action row horizontal >= 760 (140 + 176 + 140 + gaps) else stacked full width; status panel height must fit the longest explanation ("Your Microsoft account (<email>) isn't on the IT portal access list...") at 343 px width.
- Text fit: badges "Granted"/"Denied", "In Progress", "Critical".
- Visual contract: shared.
- Record presentation: receipt keeps number, title, status, priority, category, requester, description, next-step text.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| deny/rcpt/status | `conDenyReceipt` | Status | `gblAccessRequestTicket.'Ticket Status'` | `bdgDenyRcptStatus` | text `=Text(gblAccessRequestTicket.'Ticket Status')` | In `conDenyReceiptStatus` under "Status" |
| deny/rcpt/priority | `conDenyReceipt` | Priority | `gblAccessRequestTicket.Priority` | `bdgDenyRcptPriority` | text `=Text(gblAccessRequestTicket.Priority)` | In `conDenyReceiptPriority` |
| deny/attempt/outcome | `conDenyAttempt` | Outcome | `gblLastSignIn.Outcome` | `bdgDenyOutcome` | text `=Text(gblLastSignIn.Outcome)` | `conDenyAttemptHead` right side |

## Controls to Add

`htmDenyStatus` (HtmlViewer); `bdgDenyOutcome`, `bdgDenyRcptStatus`, `bdgDenyRcptPriority` (ModernBadge); optional wrapper container.

## Controls to Remove

`conDenyReasonRow`, `icoDenyReason`, `conDenyReasonMeta`, `txtDenyStatusPill`, `txtDenyEyebrow`, `txtDenyTitle`, `txtDenyExplain`, `txtDenyOutcomePill`, `txtDenyReceiptStatusPill`, `txtDenyReceiptPriorityPill`.

## Properties to Update

Card/panel radii; `conDenyMainCard.Height`, `conDenyBody.Height`, `conDenyContent.Height` sums; receipt head alignment.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| deny-receipt | `conDenyReceipt` | `=!IsBlank(gblAccessRequestTicket)` (preserved) | After request; hidden before |
| deny-locked | `conDenyLocked` | `=gblDenyReason = "Locked"` (preserved) | Locked only |
| deny-attempt | `conDenyAttempt` | `=!IsBlank(gblLastSignIn)` (preserved) | When an attempt exists |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-DENY-RETRY | `!IsBlank(gblDenyReason)`, not busy | `btnDenyRetry.OnSelect` (preserved) | `'IT Portal Users'`; new `'Sign-in Logs'` row | Granted -> Home; denied -> `locCheckedNote`; error -> `locRetryError` | Sign-in log 5 fields | Feedback: Preserve - `gblLastSignIn`, `txtDenyCheckedNote`, `txtDenyRetryError` | `conDenyAttempt`, `bdgDenyOutcome`, `htmDenyStatus` |
| A-DENY-REQUEST | no request yet; NotRegistered/Disabled | `btnDenyRequest.OnSelect` (preserved) | new `'IT Tickets'` row | `gblAccessRequestTicket` set | Title, Category, Priority, 'Ticket Status', 'Requester Email', 'Requester Name', Description | Feedback: Preserve - existing `conDenyReceipt` fields | `conDenyReceipt` incl. new badges |
| A-DENY-BACK | not busy | `btnDenyBack.OnSelect` (preserved) | N/A | globals blanked; Login | N/A | N/A | LoginScreen |
| A-NAV | none | `btnDenySignIn`, `btnDenyNavKb`, `btnDenyNavStatus`, contact buttons (preserved) | N/A | Navigate / Launch | N/A | N/A | destination |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

- A-DENY-RETRY: Feedback: Preserve; canonical `'Sign-in Logs'`; `gblLastSignIn.'Sign-in Log'` identity; observers `conDenyAttempt` fields + `bdgDenyOutcome`; no new focus.
- A-DENY-REQUEST: Feedback: Preserve; canonical `'IT Tickets'`; identity `gblAccessRequestTicket.'Ticket Number'`; observer `conDenyReceipt`; no synchronization needed (global holds Patch result).

## Mutation Field Ledger

Both creates unchanged; proof = byte-identical handler text; receipt fields bound to `gblAccessRequestTicket` unchanged except pill -> badge controls (same text expressions).

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-DENY | `gblDenyReason` Locked / NotRegistered / Disabled / blank | Open | Centred HTML panel with matching title + explanation copy and tone | `htmDenyStatus` | blank -> neutral "No recent sign-in attempt" |
| S-PRESERVE-SIGNIN-DENY | Locked user arrived from Login | Open | Panel "Your account is locked"; attempt card with Denied badge (danger) | `htmDenyStatus`, `bdgDenyOutcome` | N/A |
| S-PRESERVE-DENY-REQUEST | NotRegistered, no request | Request access | Receipt with centred head, status badge New (info), priority Medium (info) | `conDenyReceipt` | Patch error -> `txtDenyRequestError` |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None (illustration is CSS/HTML only).

## Control Decisions

- `HtmlViewer` (query `HtmlViewer`, `Control: HtmlViewer`): `htmDenyStatus`; AutoHeight or per-breakpoint height proven to fit; AccessibleLabel only if returned.
- `ModernBadge` (query `ModernBadge`): `bdgDenyOutcome`, `bdgDenyRcptStatus`, `bdgDenyRcptPriority`; shared Badge role contract.
- Existing controls keep keywords/versions.
