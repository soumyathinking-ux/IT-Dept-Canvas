# Screen Plan: NewTicketScreen (raise a ticket)

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/NewTicketScreen.pa.yaml`
- YAML key: NewTicketScreen
- Control name prefix: NewT

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (gblTicketPrefill shape, focus contracts, header/footer, tone table). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new gated create form for IT Tickets with validation, optional related device, live KB suggestions, receipt with server Ticket Number, prefill. Allowed: this file only.
- Dependencies: consumes `gblTicketPrefill`, `gblPortalUser`, `nfMyAssets`, `nfMyEmail`; produces `gblFocusTicketNumber`, `gblKbFocusArticle`, resets `gblTicketPrefill`; IT Tickets observed by MyTickets/Home.
- Evidence: SCN-TICKET-* traces; receipt write/proof parity; layout budgets.

- Purpose: let a verified user raise a complete, well-categorized ticket and see exactly what was recorded.
- Layout: ResponsiveRoot `conNewTRoot` > shared header (current = New ticket CTA) > gated content > footer. Content: page title "Raise a ticket" + subtitle; prefill note (when Source non-blank, e.g. "Prefilled from My Devices"); >= 960 two columns: form card (FillPortions 2) and side column (FillPortions 1) with "Suggested articles" card and a "What happens next" info card (static, truthful: status starts New, track in My Tickets); stacked below 960 (suggestions after the form fields but before Submit is not required — keep Submit directly after the form fields). Receipt card replaces the form card after success and sits at the top of content (initial viewport).
- Form field groups (FieldGroups; label + control + validation in one vertical group):
  1. Title — ModernTextInput, label "Title", caption "5–200 characters · <n>/200"; MaxLength 200 if supported.
  2. Category — 8 selectable chips from `Choices('IT Category')` (Gallery with wrap columns or wrapped static buttons); required; no default unless prefilled; selected chip uses primary style, others outline.
  3. Priority — 4 chips Low/Medium/High/Critical (`'Priority (IT Tickets)'` values); default Medium; selected chip tinted with its tone.
  4. Description — multiline ModernTextInput (multi-line mode per metadata), label "Description", height ~120.
  5. Related device (optional) — "None" chip plus one selectable chip/row per `nfMyAssets` record showing Title (tag) and Model; when no assets: caption "No devices are assigned to you."
  6. Actions: "Submit ticket" primary (full width below 760), "Clear form" subtle.
- Validation (shown only after a submit attempt, recomputed declaratively from current inputs): title trimmed length < 5 or > 200 -> "Enter a title of 5–200 characters."; category blank -> "Choose a category."; description trimmed blank -> "Describe the problem."; submit-error text for Patch failure.
- Suggested articles (live): published (`'Is Published' = 'Is Published (Knowledge Articles)'.Yes`) articles with `Category = selected category`; when the trimmed title has words of >= 4 characters, keep articles whose Title or Summary contains any such word; show up to 3 (newest 'Modified On' first). Category blank -> "Choose a category to see suggested articles."; none -> "No matching articles — submit your ticket and the service desk will help." Each row: Title, Summary (2 lines), "Read" button.
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, FieldGroups, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs.
- Breakpoint source: `NewTicketScreen.Width`.
- Instance-specific measurements: category chips longest "Accounts & Access", "Network & Wi-Fi", "Email & Calendar" (~150px at 14); 2 columns of chips at 320 wide (4 rows), 4 columns >= 760; device list <= 20 rows (bounded gallery height with scroll); suggestions <= 3 rows.
- Text fit: receipt description may be long — wrapping text region sized for ~8 lines, card budget computed.
- Data binding: local state (builder-named) for selected category ('IT Category' value or Blank), selected priority ('Priority (IT Tickets)' value), selected device tag (Text, "" = none), submit-attempted flag, submitting flag, submit error text, last-ticket record (Patch result), prefill source text.
- Navigation: receipt "View my tickets" (ACT-TICKET-VIEWMINE), suggestion "Read" (ACT-TICKET-OPEN-ARTICLE), header per shared contract.
- OnVisible (every visit): clear last-ticket/receipt, attempted/error flags; Reset Title and Description inputs; category := `gblTicketPrefill.Category` (Blank when no prefill); priority := Medium; device tag := `gblTicketPrefill.AssetTag` only if a `nfMyAssets` row has that Title, else ""; prefill source := `gblTicketPrefill.Source`.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| NEWT-RECEIPT | Receipt card | Ticket Number, Title, Category, Priority, Status, Description, Requester, Created On | Patch result: 'Ticket Number', Title, Category, Priority, 'Ticket Status', Description, 'Requester Name', 'Requester Email', 'Created On' | labeled texts + pills | each bound to the captured result record, one dynamic value per label | Top of content; visible until Raise another / next visit |
| NEWT-DEVICE | Device option | Tag, model | `nfMyAssets` Title, Model | chip/row | — | Device field group |
| NEWT-SUGGEST | Suggestion row | Title, summary | Knowledge Articles Title, Summary | row texts + Read | — | Suggestions card |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-GATE | content / sign-in card | `!IsBlank(gblPortalUser)` / `IsBlank(gblPortalUser)` | shared |
| SURF-NEWT-RECEIPT | receipt card / form card | last-ticket non-blank / blank | mutually exclusive |
| Validation messages | per field | attempted && field invalid | hidden until first Submit; hide as soon as fixed |
| SURF-HDR-* | header | shared | shared |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-TICKET-SUBMIT | granted; not submitting | "Submit ticket" OnSelect | IT Tickets create; 'Ticket Number' from result | Set attempted; if any invalid -> stop (no write). Else Patch('IT Tickets', Defaults('IT Tickets'), {...}); success -> capture result, show receipt, optional Notify; error (IfError) -> error text, inputs kept | Title `Trim(title)`; Category selected; Priority selected; Description `Trim(desc)` & (device selected ? `Char(10) & Char(10) & "Related device: " & Title & " (" & Model & ", S/N " & SerialNumber & ")"` : ""); 'Ticket Status' `'Ticket Status (IT Tickets)'.New`; 'Requester Email' `nfMyEmail`; 'Requester Name' `Coalesce(gblPortalUser.'Full Name', User().FullName)` | Feedback: Receipt - Ticket Number + every written field + Created On | NEWT-RECEIPT; MyTickets/Home read IT Tickets live |
| ACT-TICKET-RESET | any | "Raise another" (receipt) / "Clear form" OnSelect | N/A | clear receipt + reset all inputs/state to blank form (Priority Medium, no device, no category), `Set(gblTicketPrefill, Blank())` | none | N/A | blank form |
| ACT-TICKET-VIEWMINE | receipt visible | "View my tickets" OnSelect | receipt 'Ticket Number' | `Set(gblFocusTicketNumber, <last ticket>.'Ticket Number'); Navigate(MyTicketsScreen, ScreenTransition.None)` | N/A | N/A | MyTickets selects that number |
| ACT-TICKET-OPEN-ARTICLE | suggestion row | "Read" OnSelect | Knowledge Articles record | `Set(gblKbFocusArticle, ThisItem); Navigate(KnowledgeBaseScreen, ScreenTransition.None)` | N/A | N/A | KB reading pane |
| ACT-NAV-* / ACT-SIGNOUT | shared | header | — | shared | — | — | — |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
|---|---|---|
| Title input | "Title" + "5–200 characters · n/200" | title group |
| Category chips | "Category" | category group |
| Priority chips | "Priority" | priority group |
| Description input | "Description" | description group |
| Related device | "Related device (optional)" | device group |

## Mutation Lifecycle Evidence

ACT-TICKET-SUBMIT: Feedback: Receipt. Capture Patch result into local last-ticket state before any reset; canonical IT Tickets; destination MyTicketsScreen via `gblFocusTicketNumber` (same 'Ticket Number'); no sync step (same live source); failure shows no receipt and does not navigate. If the result's 'Ticket Number' is blank at runtime, report it (server autonumber assumption) rather than displaying a fabricated number.

## Mutation Field Ledger

| Field | Classification | Input | Write | Receipt binding | Post-state observer |
|---|---|---|---|---|---|
| Title | Changed | title input Trim | create | "Title" | MyTickets row/detail |
| Category | Changed | selected category | create | "Category" | MyTickets row |
| Priority | Changed | selected priority (default Medium) | create | "Priority" pill | MyTickets row |
| Description | Changed | description Trim + device line | create | "Description" (full) | MyTickets detail |
| Ticket Status | Changed | New | create | "Status" pill | MyTickets Open tab; Home tile |
| Requester Email | Changed | `nfMyEmail` | create | "Submitted by ... (<email>)" | MyTickets filter |
| Requester Name | Changed | Coalesce(gblPortalUser.'Full Name', User().FullName) | create | "Submitted by <name>" | MyTickets detail |
| Ticket Number / Created On | Changed (server) | — | returned | "Ticket number", "Created" | MyTickets |

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-TICKET-CREATE | granted, LT-0042 assigned | fill valid form with device, Submit | row created with exact fields; receipt shows INC number + all fields; form hidden | receipt | Patch error -> message, inputs kept |
| SCN-TICKET-INVALID | blank form | Title "VPN", no category, blank description, Submit | no write; 3 messages | validation | 5-char title OK; 201 rejected; messages clear when fixed |
| SCN-TICKET-PREFILL | (a) Devices LT-0042 (b) KB Printing (c) header CTA | arrive | (a) Hardware + LT-0042 + note; (b) Printing; (c) blank, Medium | inputs | unknown AssetTag -> no device |
| SCN-TICKET-RESET | receipt visible | Raise another | blank form; no source change | form | Clear form same |
| SCN-TICKET-SUGGEST | see index | Printing + "printer jam in tray 2" | 2 published Printing articles; Read -> KB with article | suggestions | no category -> prompt |
| SCN-NAV-GUARD | not granted | view | sign-in card | gate | — |
| SCN-RESPONSIVE | 1366/959/320 | view | chips 2-col at 320; Submit reachable | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

- IT Tickets: Title (itd_name, required; 5–200 chars app rule), 'Ticket Number' (autonumber INC-000001, server), Description (multiline), Category (global choice `'IT Category'`: Hardware, Software, 'Network & Wi-Fi', 'Accounts & Access', 'Email & Calendar', Printing, Security, Other), Priority (`'Priority (IT Tickets)'`: Low, Medium, High, Critical), 'Ticket Status' (`'Ticket Status (IT Tickets)'`), 'Requester Email', 'Requester Name', 'Created On'.
- Knowledge Articles: Title, Category (`'IT Category'`), Summary, 'Is Published' (`'Is Published (Knowledge Articles)'`: Yes, No), 'Modified On'. <= 500 rows; delegable inner filter (published + category), keyword match local.
- IT Hardware Assets via `nfMyAssets` (<= 20): Title (asset tag, assumed unique), Model, SerialNumber.

## Required Variants

GroupContainer -> AutoLayout; Gallery -> Vertical (category chips with WrapCount, device list, suggestions) — confirm from metadata.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| ModernTextInput | Title, Description | — | confirm multiline mode property for Description and MaxLength; if no multiline support exists, report to coordinator (do not silently degrade) |
| ModernButton | chips, Submit, Clear, Raise another, View my tickets, Read, header | — | chip selected/unselected appearances from returned enums; 44px |
| ModernText | labels, captions, validation, receipt, pills | — | ContrastPairs |
| Gallery | category chips (from `Choices('IT Category')`), device options, suggestions | Vertical | numeric Height/TemplateSize/TemplatePadding; describe before use |
| GroupContainer | root, cards, field groups, row shells | AutoLayout | — |
| ModernIcon / Image | header brand / avatar | — | shared header |

Not selected: ModernDropdown / ModernCombobox / ModernRadio (not described in planning; chips give visible, pointer-committed choice for 4–8 options per MutationBehavior guidance).
