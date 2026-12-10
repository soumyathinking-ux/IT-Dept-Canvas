# Screen Plan: KnowledgeBaseScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/KnowledgeBaseScreen.pa.yaml`
- YAML key: KnowledgeBaseScreen
- Control name prefix: Kb

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conKbRoot` > header (`imgKbAvatar`, Visible `!IsBlank(gblPortalUser)`) > `conKbBody` (not gated) > `conKbContent` (`Min(1200, ...)`; Height = `If(wide || !locKbReading, conKbHero.Height + 24 + conKbFilters.Height + 24, 0) + conKbMain.Height`) > footer.
- `conKbHero` (AutoLayout, `nfColorNavy2` fill, radius 14, Height 272/288, Visible `KnowledgeBaseScreen.Width >= 960 || !locKbReading`): `conKbHeroText` (`txtKbHeroEyebrow`, `txtKbHeroTitle`, `txtKbHeroSubtitle`, `conKbSearchGroup` > `txtKbSearchLabel` + `inpKbSearch`) + `conKbHeroArt` (icon disc).
- `conKbFilters` (category chip buttons, results caption, clear). `conKbMain`: `conKbListCard` (`galKbArticles`, rows with `txtKbArticleCategory` pill) + `conKbPane` (inner scroll owner; reader: `txtKbReadTitle`, `conKbReadMeta` with `txtKbReadCategory` pill, `txtKbReadSummary`, `txtKbStepsHeading`, `txtKbReadSteps` text built from `locKbArticle.Content` lines, `conKbHelp` with `btnKbRaiseTicket`).

## Change and Preservation Contract

- Delta: search-first gradient banner; article reader steps in HTML with numbered step circles; category pills -> ModernBadge; avatar -> ModernAvatar; cards radius 16.
- Allowed: wrap `conKbHero` in a new ManualLayout band `conKbHeroBand` whose first child is HtmlViewer `htmKbHero` (gradient backdrop) and second child is the reparented `conKbHero` with transparent Fill (all its children and `inpKbSearch` intact); move `conKbHero.Visible` and the 272/288 height to the band; replace `txtKbReadSteps` with HtmlViewer `htmKbSteps`; replace `txtKbArticleCategory`, `txtKbReadCategory` with badges; replace `imgKbAvatar`; update `conKbContent.Height` to reference the band.
- Preserve exactly: `OnVisible`; `inpKbSearch` (all properties, name, label); chip buttons; `btnKbClearFilters`, `btnKbListEmptyClear`, `btnKbArticleRead`, `btnKbBack`, `btnKbRaiseTicket` handlers; `galKbArticles` Items/Height/Visible/TemplateSize 208/`Width: =galKbArticles.TemplateWidth`; `txtKbResultsCaption`; `conKbPane` scroll owner and visibility; `conKbPaneEmpty`, list empty state; KB remains usable signed out.

## Changes

1. Search-first band: `conKbHeroBand` (ManualLayout, same Height/Visible formulas `conKbHero` has today, radius via HTML) > `htmKbHero` (X 0, Y 0, full size; HTML root `nfCssFont & nfCssHeroBg & nfCssPanel` + `min-height` = band height; decorative glow/shapes only, or a subtle right-side book motif made from CSS circles at >= 760) > `conKbHero` (Fill transparent, no shadow, X 0 / Y 0 / full size). Keep native `txtKbHeroEyebrow` (now `nfColorSkyLight`), `txtKbHeroTitle` (white, may grow to 32 Bold at >= 760 with proven height), `txtKbHeroSubtitle` (`nfColorNavText`), `txtKbSearchLabel` (white), `inpKbSearch`. Hero text may centre at < 760; the search box stays the visual focus (full available width up to 560). `conKbHeroArt` may be removed only if the HTML provides the equivalent decorative art; otherwise keep.
2. Reader HTML `htmKbSteps` (AutoHeight in `conKbPane`; Visible `=!IsBlank(locKbArticle)`): one row per non-blank content line, preserving the existing derivation `Filter(Split(Substitute(locKbArticle.Content, Char(13), ""), Char(10)), !IsBlank(Trim(Value)))`, ordered as today; each row = 28 px circle (`nfCssAccentBg`, white digit) + escaped line text (15px, `#0F172A`, line-height 22px), left-aligned; zero lines -> the existing copy "No steps have been added to this article yet." Escape every line with the shared pattern.
3. Badges: `txtKbArticleCategory` -> `bdgKbArticleCategory` (text `If(IsBlank(ThisItem.Category), "Uncategorized", Text(ThisItem.Category))`, info); `txtKbReadCategory` -> `bdgKbReadCategory` (same with `locKbArticle.Category`).
4. Cards: `conKbListCard`, `conKbPane` radius `nfRadiusCard`; `conKbHelp`, empty panels `nfRadiusInner`; empty-state texts stay centred.
5. Avatar: `imgKbAvatar` -> `avtKbUser`.

## Layout and Visual Impact

- Applied policies: ScrollableRoot (root + existing inner `conKbPane` only), HorizontalReflow, TouchTarget44, LongestLabelFit, ContrastPairs, GalleryRows (preserved).
- Breakpoint source: `KnowledgeBaseScreen.Width >= 480/760/960`.
- Instance-specific measurements: band 272 (>= 760) / 288; hero text column with search width `Min(560, Parent.Width)`; `htmKbSteps` grows with content inside the scrolling pane (no internal HtmlViewer scrollbar); article rows 208.
- Text fit: badge "Accounts & Access", "Email & Calendar", "Uncategorized"; title wraps at 343.
- Visual contract: shared; search label/input contrast on gradient >= 4.5:1.
- Record presentation: row category badge, title, summary, updated, Read button retained.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| kb/row/category | `galKbArticles` row | Category | `ThisItem.Category` | `bdgKbArticleCategory` | text `=If(IsBlank(ThisItem.Category), "Uncategorized", Text(ThisItem.Category))` | top of `conKbArticleInfo` |
| kb/read/category | reader meta | Category | `locKbArticle.Category` | `bdgKbReadCategory` | text `=If(IsBlank(locKbArticle.Category), "Uncategorized", Text(locKbArticle.Category))` | `conKbReadMeta` |
| kb/read/steps | reader | Steps | `locKbArticle.Content` | `htmKbSteps` | derivation above, rendered as HTML | after `txtKbStepsHeading` |

## Controls to Add

`conKbHeroBand` (GroupContainer ManualLayout), `htmKbHero`, `htmKbSteps` (HtmlViewer); `bdgKbArticleCategory`, `bdgKbReadCategory`; `avtKbUser`.

## Controls to Remove

`txtKbReadSteps`, `txtKbArticleCategory`, `txtKbReadCategory`, `imgKbAvatar` (`conKbHeroArt`/`icoKbHeroArt` only if replaced by HTML art).

## Properties to Update

`conKbHero` Fill transparent, DropShadow None, Visible moved to band; `conKbContent.Height` references `conKbHeroBand.Height`; radii.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| kb-hero | `conKbHeroBand` | `=KnowledgeBaseScreen.Width >= 960 || !locKbReading` (moved from `conKbHero`) | Wide or list mode visible; narrow reading hidden |
| kb-steps | `htmKbSteps` | `=!IsBlank(locKbArticle)` | Article selected |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-KB-READ | article listed / focus hand-off | `btnKbArticleRead.OnSelect`, `OnVisible` (preserved) | `'Knowledge Article'` id | `locKbArticle`, `locKbReading` | N/A | N/A | reader incl. `htmKbSteps` |
| A-KB-RAISE | — | `btnKbRaiseTicket.OnSelect` (preserved) | N/A | `gblTicketPrefill`; Navigate NewTicket (or Login) | N/A | N/A | NewTicket prefill |
| Filter/search | — | `inpKbSearch`, chip buttons, clear buttons (preserved) | N/A | `locKbCategory`, search text | N/A | N/A | `galKbArticles`, caption |
| A-NAV / A-SIGNOUT | — | header/nav/back (preserved) | N/A | existing | N/A | N/A | existing |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
| -------------- | ------------------------ | ------------------- |
| `inpKbSearch` | `txtKbSearchLabel` "Search articles" | `conKbSearchGroup` (unchanged, inside reparented `conKbHero`) |

## Mutation Lifecycle Evidence

None (no mutations).

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-KB | list mode 1366 | Open; type "vpn" | Gradient band behind title + search; list filters | band, `inpKbSearch` | 375 reading mode: band hidden; Back visible |
| S-PRESERVE-KB | Article with 3 lines incl. "<b>" text | Read; Raise a ticket | 3 numbered circles, literal "<b>" shown escaped; NewTicket prefilled | `htmKbSteps` | empty content -> fallback copy |
| S-VIS-BADGE (KB) | articles in several categories | Open | category badges info role | `bdgKbArticleCategory` | blank -> "Uncategorized" |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None.

## Control Decisions

- `HtmlViewer` (`Control: HtmlViewer`): `htmKbHero` (ManualLayout child: X/Y/Width/Height), `htmKbSteps` (AutoLayout child, `AutoHeight` per returned metadata).
- `GroupContainer` variant `ManualLayout` for `conKbHeroBand` (same keyword family already used in this app on Login/Home).
- `ModernBadge`: two badges (one in gallery). `ModernAvatar`: `avtKbUser`.
- Reparenting `conKbHero` into a ManualLayout parent: it needs X/Y/Width/Height there; its AutoLayout-only child properties (FillPortions etc.) must be removed/ignored per the returned containment rules.
- Existing controls keep keywords/versions.
