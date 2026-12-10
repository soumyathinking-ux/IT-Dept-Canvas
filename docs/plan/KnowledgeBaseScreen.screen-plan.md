# Screen Plan: KnowledgeBaseScreen

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/KnowledgeBaseScreen.pa.yaml`
- YAML key: KnowledgeBaseScreen
- Control name prefix: Kb

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (public-screen access model, gblKbFocusArticle consumer, gblTicketPrefill KB shape, header/footer). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new public knowledge base (reachable from Screen1 before verification) over Dataverse Knowledge Articles. Allowed: this file only.
- Dependencies: consumes/clears `gblKbFocusArticle`; produces KB prefill record in `gblTicketPrefill`; reads `gblPortalUser` for header and the raise action.
- Evidence: SCN-KB-* and SCN-NAV-PUBLIC traces.

- Purpose: self-service answers with a direct path to a prefilled ticket.
- Layout: ResponsiveRoot `conKbRoot` > header (current = Knowledge Base; public variant when not granted) > content > footer. Content: hero strip (navy2 or sky-tinted card) with title "Knowledge base", subtitle, and search field group (label "Search articles", placeholder "Search titles and summaries"); category chips row: "All" + 8 `'IT Category'` values (wrapping; selected = primary); active filter caption ("Showing <n> articles · <category> · '<q>'") + "Clear filters" (visible when any filter active). Body >= 960: article list (FillPortions 2) + reading pane (FillPortions 3); < 960 list, and "Read" replaces the list with the reading pane + "Back to articles".
- Article row: Title (16 Semibold), category pill (Info tone), Summary (2 lines), "Updated <date>" caption, "Read" button; selected row highlighted.
- Reading pane: Title (22 Bold), category pill, "Updated <date-time>", Summary (muted), Content as numbered steps (split Content on `Char(10)`, drop blank lines; each step numbered 1..n and wrapping — a bounded Gallery over the split lines or an equivalent fully-readable text region), then "Still need help?" card with text and button. Empty pane: "Select an article to read it."
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs, FieldGroups.
- Breakpoint source: `KnowledgeBaseScreen.Width`.
- Instance-specific measurements: articles <= 500 (bounded list height with scroll); chips longest "Accounts & Access"; step count unknown (bounded steps region with scroll).
- Data binding (exact semantics): `Filter(Filter('Knowledge Articles', 'Is Published' = 'Is Published (Knowledge Articles)'.Yes && (IsBlank(<category>) || Category = <category>)), IsBlank(<q>) || <q> in Title || <q> in Summary)` with `<q>` = trimmed search text; sorted Title ascending (or 'Modified On' descending — pick one and keep it). Inner filter delegable; outer substring search local and complete while published articles <= 500.
- State (local): selected category ('IT Category' value or Blank = All), selected article (record or Blank), phone reading flag.
- OnVisible: if `!IsBlank(gblKbFocusArticle)`: selected article := it, category := Blank, Reset search, phone reading flag true, then `Set(gblKbFocusArticle, Blank())`.
- Empty state: "No articles match your search" + Clear filters (driven by the same Items expression).

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| KB-CARD | Article row | Title, category, summary, updated | Title, Category, Summary, 'Modified On' | row texts + pill | date "mmm d, yyyy" | identity visible at 320 |
| KB-READ | Reading pane | Title, category, updated, content steps | Title, Category, 'Modified On', Content | texts + steps | steps from Content split on newline | every step fully readable |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| Reading pane content vs prompt | pane | selected article non-blank | prompt when blank |
| SURF-HDR-USER / NAV | header | shared | public variant when `IsBlank(gblPortalUser)` |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-KB-FILTER | none | search input; chips; Clear filters | Knowledge Articles | Items recompute; Clear resets category to All and search to blank | N/A | N/A | list, caption, empty state |
| ACT-KB-SELECT | row | "Read" OnSelect | ThisItem record | selected article := ThisItem; phone flag true | N/A | N/A | reading pane |
| ACT-KB-RAISE | selected article (else current category, else blank) | "Still need help? Raise a ticket" OnSelect | article Category | granted: `Set(gblTicketPrefill, {Category: <article>.Category, AssetTag: "", Source: "Knowledge Base"}); Navigate(NewTicketScreen, ScreenTransition.None)`; not granted: label "Sign in to raise a ticket", `Navigate(Screen1, ScreenTransition.Fade)` | N/A | N/A | NewTicket Category |
| ACT-NAV-* / ACT-SIGNOUT | shared | header | — | shared | — | — | — |

When no article is selected and a category chip is active, the raise button may prefill that category; with neither, it sets `gblTicketPrefill` Blank. Keep the record shape exact.

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
|---|---|---|
| Search input | "Search articles" | search group |

## Mutation Lifecycle Evidence

None (read-only screen).

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-KB-SEARCH | see index articles | "vpn"; chip Network & Wi-Fi; Clear | 2 published VPN; then 1; then all published | list + caption | unpublished never shown |
| SCN-KB-EMPTY | — | "zzz" | empty message + Clear filters | empty state | — |
| SCN-KB-RAISE | granted, Printing article selected | Still need help? | NewTicket Printing | nav | not granted -> Screen1 |
| SCN-NAV-PUBLIC | not granted | arrive from Screen1 | content visible, header Sign in, gated nav hidden | header | — |
| SCN-TICKET-SUGGEST (destination) | gblKbFocusArticle set | visible | that article in pane, filters reset | pane | focus cleared |
| SCN-RESPONSIVE | 1366/959/320 | view | chips wrap; list/pane stack | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

Knowledge Articles (Dataverse, read-only, <= 500): Title, Category (`'IT Category'`: Hardware, Software, 'Network & Wi-Fi', 'Accounts & Access', 'Email & Calendar', Printing, Security, Other), Summary, Content (multiline; newline-separated steps), 'Is Published' (`'Is Published (Knowledge Articles)'`: Yes, No), 'Modified On'.

## Required Variants

GroupContainer -> AutoLayout; Gallery -> Vertical.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| Gallery | article list, category chips (optional), content steps | Vertical | bounded heights |
| ModernTextInput | search | — | text output property from metadata |
| ModernButton | chips, Read, Clear filters, Still need help?, Back, header | — | 44px |
| ModernText | texts, pills | — | — |
| GroupContainer | root, cards, row shells | AutoLayout | — |
| ModernIcon / Image | header, empty-state icon | — | shared |
