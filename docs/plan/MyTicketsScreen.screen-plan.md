# Screen Plan: MyTicketsScreen (my requests)

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/MyTicketsScreen.pa.yaml`
- YAML key: MyTicketsScreen
- Control name prefix: MyT

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (gblFocusTicketNumber consumer, status/priority tones, open-status definition, header/footer). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new gated list/detail of the user's IT Tickets with tabs, search, and Close / Reopen transitions on Resolved tickets. Allowed: this file only.
- Dependencies: reads/writes IT Tickets; consumes and clears `gblFocusTicketNumber`; New ticket buttons set `gblTicketPrefill` Blank; HomeScreen tiles observe status changes.
- Evidence: SCN-MYTICKETS-*, SCN-TICKET-CLOSE/REOPEN/COMPOUND/STALE traces with old/new status.

- Purpose: track every request and act on resolved ones.
- Layout: ResponsiveRoot `conMyTRoot` > header (current = My Tickets) > gated content > footer. Content: title "My tickets" + subtitle; toolbar: tab buttons "Open (n)", "Resolved & Closed (n)", "All (n)" (counts from delegable CountRows), search field group (label "Search tickets", placeholder "Title or ticket number"), Clear search (visible when search non-blank); active filter caption. Body >= 960: list card (FillPortions 1) + detail card (FillPortions 1) side by side; < 960: list only, and selecting "View" shows the detail card in place of the list with a "Back to list" button (local flag).
- List row (gallery, AutoLayout shell): Ticket Number (12 Semibold sky), Title (15 Semibold, 2 lines), status pill, priority pill, category + created date caption, "View" button; selected row highlighted (`nfColorInfoBg` fill / sky border). Row stacks pills under title below 760.
- Detail card: Ticket Number + Title, status + priority pills, category, created/modified (date-time), requester, Description (wrapping), Resolution (wrapping; "No resolution yet" when blank), transition receipt banner, and when canonical status = Resolved: "Close ticket" (primary) and "Reopen ticket" (secondary) with caption "This ticket was resolved. Close it if you're satisfied, or reopen it if the problem persists." Empty detail: "Select a ticket to see its details."
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs, FieldGroups.
- Breakpoint source: `MyTicketsScreen.Width`.
- Instance-specific measurements: tickets unbounded -> gallery bounded height (e.g. ~ 6–8 rows) with scroll; tab labels with counts up to 4 digits ("Resolved & Closed (1234)").
- Data binding (exact semantics; delegable only):
  - Base: `Filter('IT Tickets', 'Requester Email' = nfMyEmail && <tab predicate> && <search predicate>)` sorted `'Created On'` descending.
  - Tab "Open": status New || In Progress || On Hold; "Closed": Resolved || Closed; "All": no status predicate. Default tab "Open".
  - Search (trimmed q): blank -> no predicate; else `StartsWith(Title, q) || StartsWith('Ticket Number', q)` (also allow `StartsWith('Ticket Number', "INC-" & q)` for digit-only input).
  - Detail: `LookUp('IT Tickets', 'Ticket Number' = <selected number> && 'Requester Email' = nfMyEmail)`.
- State (local, builder-named): tab text ("Open"/"Closed"/"All"), selected ticket number (Text, Blank initially), phone detail flag, busy flag, last transition record {Number, Title, Operation, OldStatus, NewStatus} or Blank, transition error text.
- OnVisible: if `!IsBlank(gblFocusTicketNumber)`: selected := it, tab := "All", search reset, phone detail flag true, clear transition receipt, then `Set(gblFocusTicketNumber, Blank())`.
- Empty states: base filter has no rows with blank search -> "No tickets in this view" + "New ticket" button (prefill Blank); with search -> "No tickets match '<q>'" + Clear search. Drive by `IsEmpty`/CountRows of the same Items expression, never `Self.AllItems`.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| MYT-ROW | List row | Number, title, status, priority, category, created | 'Ticket Number', Title, 'Ticket Status', Priority, Category, 'Created On' | row texts + 2 pills | tones per shared table | identity + status visible at 320 |
| MYT-DETAIL | Detail card | Number, title, status, priority, category, description, resolution, created, modified, requester | all + 'Requester Name', 'Requester Email', 'Modified On', Resolution | labeled texts + pills | bound to LookUp by selected number (never to gallery ThisItem after mutation) | detail card |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-GATE | content / sign-in card | shared | shared |
| SURF-MYT-RECEIPT | transition banner | last transition non-blank && its Number = selected number | cleared on selection change or new mutation start |
| Close/Reopen group | action row | canonical detail status = Resolved | hidden otherwise (with caption explaining eligibility when status is not Resolved is optional) |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-MYT-FILTER | gated | tab buttons; search input; Clear search | IT Tickets | Items recompute | N/A | N/A | list, counts, empty states |
| ACT-MYT-SELECT | row | row "View" OnSelect | ThisItem.'Ticket Number' | selected := number; clear receipt/error; phone flag true | N/A | N/A | detail |
| ACT-TICKET-CLOSE | selected; not busy | "Close ticket" OnSelect | LookUp by 'Ticket Number' | capture number; re-read canonical status; literal check `= 'Ticket Status (IT Tickets)'.Resolved` -> `Patch('IT Tickets', <canonical record>, {'Ticket Status': 'Ticket Status (IT Tickets)'.Closed})`; capture result + old status into transition record; else error "This ticket is no longer Resolved" and no write; IfError -> error text | 'Ticket Status' Resolved -> Closed | Feedback: Receipt - Number, Title, "Closed", old "Resolved", new = result status | banner + detail/list pills |
| ACT-TICKET-REOPEN | selected; not busy | "Reopen ticket" OnSelect | same | same check -> Patch {'Ticket Status': 'Ticket Status (IT Tickets)'.New}; on success tab := "Open" | 'Ticket Status' Resolved -> New | Feedback: Receipt - Number, Title, "Reopened", old "Resolved", new = result status | banner; Open tab row; Home tile |
| ACT-NAV-* / ACT-SIGNOUT / ACT-NAV-NEWTICKET | shared | header / empty state | — | shared | — | — | — |

Close and Reopen are independent direct actions (no shared operation variable); each has its own literal eligibility check and complete feedback path.

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
|---|---|---|
| Search input | "Search tickets" | toolbar search group |

## Mutation Lifecycle Evidence

| Action | Receipt binding | Canonical source | Destination | Stable ID | Sync | Focus |
|---|---|---|---|---|---|---|
| ACT-TICKET-CLOSE | Feedback: Receipt - Patch result + captured old status | IT Tickets | detail + list | selected 'Ticket Number' | N/A - same source | selection kept |
| ACT-TICKET-REOPEN | same | IT Tickets | detail + Open tab list | same | N/A | selection kept, tab Open |
| ACT-TICKET-SUBMIT (observer) | — | IT Tickets | list/detail via gblFocusTicketNumber | 'Ticket Number' | N/A | OnVisible selects it |

## Mutation Field Ledger

| Action | Field | Classification | Canonical pre-state | Mechanism | Proof | Observer |
|---|---|---|---|---|---|---|
| CLOSE | Ticket Status | Changed | LookUp by number = Resolved | partial Patch -> Closed | banner old/new | pills |
| REOPEN | Ticket Status | Changed | LookUp by number = Resolved | partial Patch -> New | banner old/new | pills, tab |
| CLOSE / REOPEN | Title, Description, Category, Priority, Resolution, Requester Email/Name | Preserved | canonical record | omitted from Patch | detail re-read | detail |

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-MYTICKETS-FILTER | INC-1 New, INC-2 In Progress, INC-3 Resolved, INC-4 Closed | tabs; search "INC-000003"; clear | Open 1,2; Resolved & Closed 3,4; All 4 newest first; search -> INC-3; clear restores | list, counts | — |
| SCN-MYTICKETS-EMPTY | none / no match | view / search "zzz" | empty messages with New ticket / Clear search | empty states | — |
| SCN-TICKET-CLOSE | INC-3 Resolved selected | Close | Closed; banner "INC-000003 · Resolved -> Closed"; pills Closed; actions hidden | banner/detail/list | — |
| SCN-TICKET-REOPEN | INC-5 Resolved | Reopen | New; banner "Resolved -> New"; tab Open shows INC-5 | banner/list | — |
| SCN-TICKET-COMPOUND | INC-5 Resolved | Reopen then attempt Close | Close unavailable (canonical New); after external re-resolve, Close writes Closed with old Resolved read at mutation time | detail | — |
| SCN-TICKET-STALE | INC-6 displayed Resolved, now In Progress | Close/Reopen | rejected message, no write | error text | — |
| SCN-HOME-OPEN-TICKET / VIEWMINE (destination) | gblFocusTicketNumber = INC-000012 | screen visible | INC-000012 selected, tab All, focus cleared | detail | — |
| SCN-NAV-GUARD | not granted | view | sign-in card | gate | — |
| SCN-RESPONSIVE | 1366/959/320 | view, select | side-by-side >= 960; list -> detail with Back to list < 960 | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

IT Tickets: Title, 'Ticket Number' (unique autonumber text; stable ID), Description (multiline), Category (`'IT Category'`), Priority (`'Priority (IT Tickets)'`: Low, Medium, High, Critical), 'Ticket Status' (`'Ticket Status (IT Tickets)'`: New, 'In Progress', 'On Hold', Resolved, Closed), 'Requester Email', 'Requester Name', Resolution (multiline), 'Created On', 'Modified On'. Users read/write own rows. Unbounded: delegable predicates only (equality, OR on choices, StartsWith, Sort by 'Created On', CountRows).

## Required Variants

GroupContainer -> AutoLayout; Gallery -> Vertical.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| Gallery | ticket list | Vertical | bounded Height; TemplateSize covers stacked row branch |
| ModernButton | tabs, View, Close, Reopen, Back to list, Clear search, header | — | tabs are buttons (not ModernTabList, undescribed) with selected = primary style |
| ModernTextInput | search | — | confirm text output property name for the Items formula |
| ModernText | texts, pills, banner | — | — |
| GroupContainer | root, cards, toolbar, row shell | AutoLayout | — |
| ModernIcon / Image | header | — | shared |
