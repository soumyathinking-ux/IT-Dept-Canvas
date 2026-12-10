# Screen Plan: MyTicketsScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/MyTicketsScreen.pa.yaml`
- YAML key: MyTicketsScreen
- Control name prefix: MyT

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conMyTRoot` > header (user photo Image in user area) > `conMyTBody` (`!IsBlank(gblPortalUser)`) > `conMyTContent` (`Min(1200, ...)`, Height = `conMyTTitleBlock.Height + 24 + conMyTToolbar.Height + 24 + conMyTPanes.Height`) > gate.
- `conMyTTitleBlock`: `txtMyTTitle` "My tickets", `txtMyTSubtitle`.
- Toolbar card: tab buttons `btnMyTTabOpen/Closed/All` (counts in Text), search field `inpMyTSearch`, filter caption.
- `conMyTPanes`: `conMyTListCard` (`galMyTList`, row `conMyTRow` 174 high, `Width: =Parent.TemplateWidth`, pills `txtMyTRowStatus`, `txtMyTRowPriority` in `conMyTRowPills`) + detail card (`conMyTDetailHead` with `txtMyTDetailStatus`, `txtMyTDetailPriority` in `conMyTDetailPills`; `conMyTReceipt`; `conMyTError`; `conMyTResolution`; `conMyTActions` with `btnMyTClose`/`btnMyTReopen`; field groups).

## Change and Preservation Contract

- Delta: gradient HTML banner with ticket counts; status/priority -> ModernBadge; cleaner master/detail cards (radius 16, inner 12, clearer section spacing); avatar -> ModernAvatar.
- Allowed: replace `conMyTTitleBlock`, `txtMyTTitle`, `txtMyTSubtitle` with `htmMyTBanner`; replace the four pills with badges; replace the header user photo Image with `avtMyTUser`; restyle cards; update `conMyTContent.Height` and any pill-row sizing.
- Preserve exactly: `OnVisible`; tab buttons (Text with counts, OnSelect, Appearance), `inpMyTSearch`, `galMyTList` (Items, Height, Visible, TemplateSize 174, TemplatePadding, TabIndex), `btnMyTRowView`, `btnMyTBack`, `btnMyTClose`, `btnMyTReopen`, `btnMyTReceiptDismiss` handlers and DisplayMode; `conMyTReceipt`, `conMyTError`, `conMyTActions`, `conMyTDetailBody` visibility; every LookUp-based detail text; row selection highlight formulas; `Width: =Parent.TemplateWidth`.

## Changes

1. Banner `htmMyTBanner` replacing the title block: hero gradient, centred; eyebrow "SERVICE DESK"; headline "My tickets"; body = existing subtitle copy; three glass chips with counts from the cache:
   - Open = `CountIf(colMyTickets, 'Ticket Status' = 'Ticket Status (IT Tickets)'.New || 'Ticket Status' = 'Ticket Status (IT Tickets)'.'In Progress' || 'Ticket Status' = 'Ticket Status (IT Tickets)'.'On Hold')`
   - Resolved & closed = `CountIf(colMyTickets, 'Ticket Status' = 'Ticket Status (IT Tickets)'.Resolved || 'Ticket Status' = 'Ticket Status (IT Tickets)'.Closed)`
   - All = `CountRows(colMyTickets)`
   (These counts ignore the search box, unlike the tab buttons, which keep their existing filtered counts.)
2. Row badges: `txtMyTRowStatus` -> `bdgMyTRowStatus` (text `Text(ThisItem.'Ticket Status')`, AccessibleLabel `"Status " & Text(ThisItem.'Ticket Status')`), `txtMyTRowPriority` -> `bdgMyTRowPriority` (text `Text(ThisItem.Priority)`), inside `conMyTRowPills` (24 high - keep or grow the row internals within TemplateSize 174 with proof).
3. Detail badges: `txtMyTDetailStatus` -> `bdgMyTDetailStatus`, `txtMyTDetailPriority` -> `bdgMyTDetailPriority`, using the existing `LookUp('IT Tickets', 'Ticket Number' = locMyTSelected && 'Requester Email' = nfMyEmail)` expressions verbatim for text; AccessibleLabels rewrite `Self.Text` to the explicit expression.
4. Cards: toolbar, list card, detail card radius `nfRadiusCard`; rows / receipt / actions / empty panels `nfRadiusInner`; empty states (`conMyTListEmpty`, `conMyTDetailEmpty`) stay centred; receipt head may stay left (it carries a Dismiss button) - centre only the heading text if it fits.
5. Avatar: header user photo Image -> `avtMyTUser` (36, same Visible).

## Layout and Visual Impact

- Applied policies: GalleryRows (preserved), LongestLabelFit, HorizontalReflow, TouchTarget44, ContrastPairs.
- Breakpoint source: `MyTicketsScreen.Width >= 480/760/960`.
- Instance-specific measurements: column 1200/343; list/detail side by side >= 960 else master/detail toggle via `locMyTShowDetail`; row 174 (12 + 18 + 6 + 46 + 6 + 24 + 6 + 44 + 12 = 174 - badge row must stay within its 24 budget or rebalance with proof).
- Text fit: "In Progress" + "Critical" in one row at 343 - 2*16 - 4 - 28 px.
- Visual contract: shared.
- Record presentation: number, title, status, priority, category/opened caption, View button on every row.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| myt/row/status | `galMyTList` row | Status | `ThisItem.'Ticket Status'` | `bdgMyTRowStatus` | text `=Text(ThisItem.'Ticket Status')` | `conMyTRowPills` |
| myt/row/priority | `galMyTList` row | Priority | `ThisItem.Priority` | `bdgMyTRowPriority` | text `=Text(ThisItem.Priority)` | `conMyTRowPills` |
| myt/detail/status | detail head | Status | LookUp record `'Ticket Status'` | `bdgMyTDetailStatus` | text `=Text(LookUp('IT Tickets', 'Ticket Number' = locMyTSelected && 'Requester Email' = nfMyEmail).'Ticket Status')` | `conMyTDetailPills` |
| myt/detail/priority | detail head | Priority | LookUp record `Priority` | `bdgMyTDetailPriority` | text `=Text(LookUp('IT Tickets', 'Ticket Number' = locMyTSelected && 'Requester Email' = nfMyEmail).Priority)` | `conMyTDetailPills` |

## Controls to Add

`htmMyTBanner`; `bdgMyTRowStatus`, `bdgMyTRowPriority`, `bdgMyTDetailStatus`, `bdgMyTDetailPriority`; `avtMyTUser`.

## Controls to Remove

`conMyTTitleBlock`, `txtMyTTitle`, `txtMyTSubtitle`, `txtMyTRowStatus`, `txtMyTRowPriority`, `txtMyTDetailStatus`, `txtMyTDetailPriority`, header user photo Image (`img...` in the user area).

## Properties to Update

`conMyTContent.Height` (banner height replaces title-block height); card radii; optional `Width` literal -> `nfContentMaxWidth`.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| myt-receipt | `conMyTReceipt` | `=!IsBlank(locMyTReceipt) && locMyTReceipt.Number = locMyTSelected` (preserved) | After close/reopen of selected ticket |
| myt-actions | `conMyTActions` | existing `...'Ticket Status' = 'Ticket Status (IT Tickets)'.Resolved` (preserved) | Resolved tickets only |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-MYT-SELECT | row visible | `btnMyTRowView.OnSelect` (preserved) | `'Ticket Number'` | `locMyTSelected`, `locMyTShowDetail` | N/A | N/A | detail body |
| A-MYT-CLOSE | selected Resolved, `!locMyTBusy` | `btnMyTClose.OnSelect` (preserved) | `'IT Tickets'` by `locMyTSelected` | Resolved -> Closed; cache re-collected | 'Ticket Status' | Feedback: Preserve - `locMyTReceipt` {Number, Title, Operation "Close ticket", OldStatus, RequestedStatus, NewStatus} | `bdgMyTDetailStatus`, `bdgMyTRowStatus`, `conMyTReceipt` |
| A-MYT-REOPEN | selected Resolved, `!locMyTBusy` | `btnMyTReopen.OnSelect` (preserved) | same | Resolved -> New; `locMyTTab` "Open"; cache re-collected | 'Ticket Status' | Feedback: Preserve - same record, Operation "Reopen ticket" | same |
| A-NAV / A-SIGNOUT | — | tabs, back, dismiss, nav, sign-out (preserved) | N/A | existing | N/A | N/A | existing |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
| -------------- | ------------------------ | ------------------- |
| `inpMyTSearch` | `txtMyTSearchLabel` (preserved) | `conMyTSearchField` (preserved) |

## Mutation Lifecycle Evidence

A-MYT-CLOSE / A-MYT-REOPEN: Feedback: Preserve; canonical `'IT Tickets'` (detail badge via LookUp); destination `galMyTList` row badge via `colMyTickets`, synchronized by the existing post-Patch `ClearCollect(colMyTickets, ...)`; identity `locMyTSelected` = `saved.'Ticket Number'`; existing selection/tab behaviour preserved; no new focus.

## Mutation Field Ledger

| Action | Field | Classification | Canonical pre-state or input | Write or preservation mechanism | Receipt/proof binding | Post-state observer |
| ------ | ----- | -------------- | ---------------------------- | ------------------------------- | --------------------- | ------------------- |
| A-MYT-CLOSE | 'Ticket Status' | Changed Resolved -> Closed | `current` after `Refresh('IT Tickets')` | unchanged Patch | `txtMyTReceiptOld/Requested/Saved` | `bdgMyTDetailStatus`, `bdgMyTRowStatus` |
| A-MYT-REOPEN | 'Ticket Status' | Changed Resolved -> New | same | unchanged Patch | same | same |
| both | Title, Priority, Category, Description, Resolution, requester | Preserved | `current` | omitted from partial Patch | static | detail texts, `bdgMyTDetailPriority` |

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-OTHER (MyT) | 2 open, 3 resolved/closed | Open | Banner chips "2 open", "3 resolved & closed", "5 total" | `htmMyTBanner` | 0 tickets -> zeros; list empty state centred |
| S-VIS-BADGE (MyT) | Tickets in every status/priority | Open, select one | Row + detail badges match roles and text | `bdg*` | blank priority -> neutral |
| S-PRESERVE-MYT-CLOSE | INC-000123 Resolved selected | Close ticket | receipt Close; badges Closed | `conMyTReceipt`, badges | ticket changed elsewhere -> error, no write |
| S-PRESERVE-MYT-REOPEN | INC-000124 Resolved selected | Reopen ticket | badges New; tab Open | same | same |
| S-PRESERVE-MYT-COMPOUND | INC-000125 Resolved | Reopen then attempt close | actions panel hidden after reopen | `conMyTActions.Visible` | N/A |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None.

## Control Decisions

- `HtmlViewer` (`Control: HtmlViewer`): `htmMyTBanner`.
- `ModernBadge`: four badges (two inside `galMyTList` template).
- `ModernAvatar`: `avtMyTUser`.
- Existing controls keep keywords/versions.
