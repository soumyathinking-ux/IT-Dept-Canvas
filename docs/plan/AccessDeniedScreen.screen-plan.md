# Screen Plan: AccessDeniedScreen (login failure page)

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/AccessDeniedScreen.pa.yaml`
- YAML key: AccessDeniedScreen
- Control name prefix: Deny

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (Shared sign-in routine, Sign out handler, header/footer, Named State, tone table). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new failure page reached from the sign-in routine when access is denied. Allowed: this file only.
- Dependencies: reads `gblDenyReason`, `gblLastSignIn`, `gblAccessRequestTicket`, `nfPrimaryContact`; runs the shared sign-in routine (writes Sign-in Logs, `gblLastSignIn`, `gblPortalUser`, `gblDenyReason`); writes IT Tickets + `gblAccessRequestTicket`; Back to login uses the shared Sign out handler.
- Evidence: SCN-DENIED-* and SCN-LOGIN-NOTREG/DISABLED/LOCKED destination traces.

- Purpose: explain why access was denied, prove the attempt was recorded, and offer real next steps.
- Layout: ResponsiveRoot `conDenyRoot` > shared header (gblPortalUser is blank here, so header shows public nav + Sign in; no current-page highlight) > content > shared footer. Content (centered, max 1000): >= 960 two columns — main card (left, FillPortions 2) and support contact card (right, FillPortions 1); stacked below 960. Main card: reason icon tile (Danger tone; e.g. "ShieldError"/"LockClosed"/"PersonProhibited" per reason), reason title, explanation, attempt reference panel, actions row (Try again primary, Request access secondary, Back to login subtle; stack vertically below 760, each full width), request confirmation card, locked guidance.
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, LongestLabelFit, ContrastPairs.
- Breakpoint source: `AccessDeniedScreen.Width`.
- Text fit: titles up to "You're not registered for the IT portal" wrap; button labels "Request access", "Access requested", "Try again", "Back to login".
- Visual hierarchy: title 28 Bold; explanation 15 muted; attempt panel caption-style labeled rows on `nfColorNeutralBg`.
- Reason copy (exact meaning; wording may be polished):
  - `"NotRegistered"`: title "You're not registered for the IT portal"; text "Your Microsoft account (<email>) isn't on the IT portal access list. Request access and the service desk will review it."
  - `"Disabled"`: "Your portal access is disabled"; "Your access to the IT portal has been disabled. Request access to have it reviewed."
  - `"Locked"`: "Your account is locked"; "Your portal account is locked for security reasons. Contact the IT Service Desk to unlock it."
  - blank: "No recent sign-in attempt"; "Return to the sign-in page to verify your access." (only Back to login shown)
- Data binding: `gblLastSignIn` for attempt reference; `nfPrimaryContact` for support card; `gblAccessRequestTicket` for confirmation.
- Navigation: Try again Granted -> `Navigate(HomeScreen, ScreenTransition.Fade)`; Back to login -> shared Sign out handler (navigates to Screen1); header Sign in -> Screen1; KB/Status nav public.
- State: local busy flags for Try again and Request access; local error text for each failure; local "checked again" note.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| DENY-ATTEMPT | Attempt reference panel | Outcome, reason, time, email, reference | `gblLastSignIn`.Outcome, Reason, 'Attempted On', Email, 'Sign-in Log' | labeled texts + Outcome pill (Danger) | time `Text(..., "mmm d, yyyy h:mm AM/PM")`; reference = GUID text (full or last 8 chars, labeled "Reference") | Visible when `!IsBlank(gblLastSignIn)` |
| DENY-CONTACT | Support card | Channel, hours, phone, email | `nfPrimaryContact` | texts + ModernLinks | phone link hidden when Phone blank; unavailable message when contact blank | Always visible |
| DENY-RECEIPT | Request confirmation card | Ticket Number, Title, Category, Priority, Status, Requester email, Description | `gblAccessRequestTicket` fields | labeled texts + pills | pills per tone table | Visible when `!IsBlank(gblAccessRequestTicket)` |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-DENY-REQUEST | Request access button | Visible: `gblDenyReason = "NotRegistered" || gblDenyReason = "Disabled"`; enabled: `IsBlank(gblAccessRequestTicket)` and not busy | hidden for Locked/blank; disabled ("Access requested") after success |
| SURF-DENY-RECEIPT | confirmation card | `!IsBlank(gblAccessRequestTicket)` | after a successful request (session) |
| Locked guidance | guidance text | `gblDenyReason = "Locked"` | Locked only |
| SURF-HDR-USER / NAV | header | shared | shared |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-DENIED-RETRY | `!IsBlank(gblDenyReason)`, not busy | "Try again" OnSelect | Refresh('IT Portal Users') then shared routine | Granted -> HomeScreen; denied -> stay; reason/attempt re-render; local note "Checked again at <time>" | Sign-in Logs create (exact shared fields); gbl state | Feedback: Receipt - attempt panel shows new 'Attempted On', Outcome, Reason | DENY-ATTEMPT |
| ACT-DENIED-REQUEST | eligible per SURF-DENY-REQUEST | "Request access" OnSelect | IT Tickets create; result 'Ticket Number' | `Set(gblAccessRequestTicket, Patch('IT Tickets', Defaults('IT Tickets'), {...}))` on success; error -> message, no state change | Title `"Portal access request for " & User().Email`; Category `'IT Category'.'Accounts & Access'`; Priority `'Priority (IT Tickets)'.Medium`; 'Ticket Status' `'Ticket Status (IT Tickets)'.New`; 'Requester Email' `User().Email`; 'Requester Name' `User().FullName`; Description: reason label + "Sign-in attempt: <time>" + "Submitted from the IT portal access page." | Feedback: Receipt - DENY-RECEIPT all fields incl. server Ticket Number | confirmation card; button "Access requested" disabled |
| ACT-DENIED-BACK | none | "Back to login" OnSelect | N/A | exact shared Sign out handler | state | N/A | Screen1 |
| ACT-NAV-KB / ACT-NAV-STATUS | none | header nav | N/A | shared | N/A | N/A | — |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

| Action | Receipt binding | Canonical source | Destination | Stable ID | Sync | Focus |
|---|---|---|---|---|---|---|
| ACT-DENIED-RETRY | Feedback: Receipt - Patch result -> `gblLastSignIn` | Sign-in Logs | this page / HomeScreen | new 'Sign-in Log' | N/A | N/A |
| ACT-DENIED-REQUEST | Feedback: Receipt - Patch result -> `gblAccessRequestTicket` | IT Tickets | confirmation card | 'Ticket Number' | N/A | N/A |

## Mutation Field Ledger

| Action | Field | Classification | Input | Proof |
|---|---|---|---|---|
| ACT-DENIED-RETRY | Summary, Email, Outcome, Reason, Attempted On | Changed | shared routine | attempt panel (Outcome, Reason, time, email) |
| ACT-DENIED-REQUEST | Title, Category, Priority, Ticket Status, Requester Email, Requester Name, Description | Changed | literals / User() / gblDenyReason / gblLastSignIn | confirmation card rows (requester shown as name + email) |
| ACT-DENIED-REQUEST | Ticket Number | Changed (server) | autonumber | confirmation card |

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-LOGIN-NOTREG / DISABLED / LOCKED (destination) | routed with reason | page visible | reason-specific title/text; attempt panel Denied + reason + time | DENY-ATTEMPT | — |
| SCN-DENIED-REQUEST | NotRegistered | Request access | ticket created; confirmation with INC number; button disabled "Access requested" | DENY-RECEIPT | Try again still denied -> stays disabled |
| SCN-DENIED-REQFAIL | create fails | Request access | error text; no card; button enabled | error | — |
| SCN-DENIED-LOCKED | Locked | view | Request hidden; guidance + contact card | surfaces | — |
| SCN-DENIED-RETRY | Disabled -> admin sets Active | Try again | Granted log; HomeScreen | routine | still denied -> new Denied log; time updates |
| SCN-CONTACT (card) | Phone blank | view | phone hidden; email link | DENY-CONTACT | no contacts -> unavailable message |
| SCN-RESPONSIVE | 1366/959/320 | view | columns stack; actions full width < 760 | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

- IT Portal Users: Email (unique), 'Access Status' (`'Access Status (IT Portal Users)'`: Active, Disabled, Locked).
- Sign-in Logs: Summary (required), Email, Outcome (`'Outcome (Sign-in Logs)'`: Granted, Denied), Reason, 'Attempted On', 'Sign-in Log' (Guid).
- IT Tickets: Title (required), 'Ticket Number' (server autonumber), Description, Category (`'IT Category'`), Priority (`'Priority (IT Tickets)'`), 'Ticket Status' (`'Ticket Status (IT Tickets)'`), 'Requester Email', 'Requester Name'.
- Support Contacts via `nfPrimaryContact`: 'Channel Name', Phone (may be blank), Email, 'Support Hours'.

## Required Variants

GroupContainer -> AutoLayout.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| GroupContainer | root, header, cards, panels, action row | AutoLayout | action row stacks below 760 |
| ModernText | copy, labeled rows, pills | — | ContrastPairs |
| ModernButton | Try again, Request access, Back to login, header | — | 44px; disabled states via DisplayMode |
| ModernIcon | reason icon, brand | — | valid Icon names |
| ModernLink | phone/email | — | `tel:`/`mailto:` |
| Image | not needed (header avatar hidden: gblPortalUser blank) | — | — |
