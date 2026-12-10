# Canvas App Shared Plan

Edit: "Midnight Aurora" visual polish of all 8 screens. Zero behaviour change. This file owns only cross-screen values and interfaces; each screen brief owns its local delta. App YAML is coordinator-owned; the exact `App.Formulas` text is in `canvas-app-plan.md` > App Changes > Before builders and must be applied and compiled before any builder starts.

## Aesthetic Direction

- Palette: deep indigo -> azure gradient hero bands (HTML) on a soft slate page; white elevated cards; one strong accent, electric blue `#2563EB` -> cyan `#06B6D4`; existing semantic success / warning / danger / info / neutral / purple pairs retained unchanged.
- Primary background: `nfColorPage` = RGBA(243, 245, 250, 1)
- Accent: `nfColorBrand` (= `nfColorSky`) = RGBA(37, 99, 235, 1); secondary accent `nfColorAccent` = RGBA(6, 182, 212, 1) (decorative only: never as a text colour or as a background behind white text); text-safe cyan `nfColorAccentText` = RGBA(14, 116, 144, 1)
- Text primary: `nfColorText` = RGBA(15, 23, 42, 1)
- Text secondary: `nfColorMuted` = RGBA(71, 85, 105, 1)
- Header / nav chrome: `nfColorNavy` = RGBA(30, 27, 75, 1), `nfColorNavy2` = RGBA(49, 46, 129, 1), `nfColorNavText` = RGBA(224, 231, 255, 1), `nfColorFooterText` = RGBA(165, 180, 252, 1). Existing headers/footers/nav bars keep their structure and bindings; they pick up the refined values automatically through the existing token references.
- Typography: Segoe UI stack; page headline 32 Bold, section 20 Semibold, body 15, captions 12-13.

## Visual Contract

- Type roles:
  - Page headline (hero/banner, HTML): 32px / line-height 40px / 700 at screen width >= 760; 26px / 34px below 760. White.
  - Eyebrow (HTML): 12px / 600 / letter-spacing 0.12em / uppercase / `#67E8F9` on indigo hero (use `rgba(255,255,255,0.85)` on the green/amber/red status gradients).
  - Hero body (HTML): 15px / 22px / `#E0E7FF`.
  - Section heading (native ModernText): `nfSizeSection` (20), `FontWeight.Semibold`, `nfColorText` (existing 20-pt section headings already conform; keep).
  - Body: `nfSizeBody` (15) for new or changed text surfaces (HTML, banners, receipts that are restyled with AutoHeight). Existing 14-pt body/list/form text whose height is fixed or estimated by formula may stay 14; do not bulk-resize such controls unless you also prove fit.
  - Captions: 12-13, `nfColorMuted`.
- Spacing scale: 4 / 8 / 12 / 16 / 24 / 32. Card padding 20 (>= 760) / 16 (< 760) as today; hero inner padding 32 (>= 760) / 20 (< 760); section gap 24 (existing `LayoutGap: =24` on content columns).
- Surfaces:
  - Page: `nfColorPage` on screen and root container `Fill` (already bound on 7 screens; LoginScreen switches its literal slate fills to tokens).
  - Card: `Fill: =nfColorSurface`, `BorderColor: =nfColorBorder`, `BorderThickness: =1`, all four `Radius*: =nfRadiusCard` (16), `DropShadow.Semilight` for standard cards, `DropShadow.Regular` for primary/hero-adjacent cards (login card, receipts, gate cards).
  - Inner panel / callout / empty state / gallery row card: `Radius*: =nfRadiusInner` (12), no shadow, existing semantic `*Bg` fills.
  - Icon tiles: `Radius*: =nfRadiusControl` (10) or full circle; KPI/section icon tiles may use the accent pair (`nfColorInfoBg` + `nfColorBrand` icon) or their existing semantic pair.
  - HTML hero / banner panel: one HtmlViewer whose root `<div>` carries `nfCssHeroBg` (or a status gradient) + `nfCssPanel` (radius 16 + shadow, `overflow:hidden`) + `nfCssFont`; the HtmlViewer control itself has transparent Fill and `Padding*: =0`.
- Actions: unchanged handler bindings. Primary = existing `ButtonAppearance.Primary` / default appearance with `BasePaletteColor: =nfColorSky` (now electric blue) and white text; secondary = `ButtonAppearance.Outline` with `nfColorSky`; tertiary = `ButtonAppearance.Subtle`; disabled = existing `DisplayMode` formulas (never changed). Header outline buttons keep `nfColorSkyLight` (now cyan-300) on indigo. LoginScreen's primary sign-in button is the only approved "stronger" variant (see its brief). All interactive controls keep >= 44 px height.
- Density: desktop (>= 960) multi-column as today inside a centred column max 1200; tablet (760-959) and phone (< 760) keep existing stacking branches. Centred text only for: hero/banner headlines and their counts, KPI values/labels/captions (Home), empty states, success/receipt panel heads, login card heading/subtitle, access-denied status panel. Body, list, table-like detail and form text stays left-aligned.

## Layout Strategy

Policies: `ResponsiveRoot` (preserve every existing root: `ScreenContainer1` on LoginScreen, `con<Prefix>Root` elsewhere; all are sole top-level children with `Width/Height: =Parent.*` and `LayoutOverflowY: =LayoutOverflow.Scroll`), `NestedVisibleChildren`, `ScrollableRoot` (root is the only scroll owner, except the existing inner scroll owner `conKbPane` on KnowledgeBaseScreen which is preserved; HtmlViewers must be sized so they never show an internal scrollbar), `TouchTarget44`, `HorizontalReflow`, `LongestLabelFit` (badges), `ContrastPairs`, `GalleryRows` (preserve existing gallery Height/TemplateSize/WrapCount formulas).

- Breakpoints: existing `<Screen>.Width >= 480 / 760 / 960 / 1200` comparisons on each screen are the only breakpoint source. Do not introduce `App.Width`.
- Content column (shared contract): `Width: =Min(nfContentMaxWidth, <Screen>.Width - 2 * If(<Screen>.Width >= 960, 40, 16))`, `AlignInContainer: =AlignInContainer.Center`, inside a parent with `LayoutAlignItems: =LayoutAlignItems.Center`. Already present (literal 1200) on Home, NewTicket, MyTickets, KnowledgeBase, ServiceStatus, MyDevices: keep, optionally swapping the literal 1200 for `nfContentMaxWidth` (same value). LoginScreen gains it (see brief). AccessDeniedScreen keeps its existing `Min(1000, ...)` centred column (<= 1200 rule satisfied).
- Header, nav bar and footer containers stay full-bleed with their existing padding, heights (116 header = 64 + 52) and visibility; body-height formulas such as `<Screen>.Height - 172` are preserved.
- Evidence widths: 375, 768, 1366, plus boundary pairs 479/480, 759/760, 959/960 for any changed branch. Narrowest supported rendered width: 360.
- Explicit `Height` formulas that sum child heights (very common in this app) must be updated in the same edit whenever a child is added, removed, reparented or re-sized; a stale sum is a clipping defect.
- HtmlViewer sizing: either `AutoHeight: =true` with every ancestor height formula reading the HtmlViewer's `.Height`, or a fixed per-breakpoint `Height` whose HTML content is proven to fit (headline wrap included) at 375/768/1366. The HTML root `<div>` should set `box-sizing:border-box` and a `min-height` equal to the control height (string-concatenated from the control's own `Self.Height`) when it must fill a fixed band.

## Imagery

### Asset Pool

None. No new images are fetched; the gradient bands are pure CSS.

### Screen Assignments

| Screen | Target control or purpose | Asset ID | Fit/crop intent | Accessible label |
| ------ | ------------------------- | -------- | --------------- | ---------------- |
| LoginScreen | `imgS1Hero` (existing server-room photo) | N/A - removed | Replaced by the HTML gradient hero `htmS1Hero` per approved per-screen plan ("Hero becomes one HtmlViewer panel") | N/A |
| HomeScreen | `imgHomeBanner` (same photo URL) | N/A - removed | Replaced by the HTML gradient backdrop `htmHomeBanner` per approved plan ("Gradient welcome banner (HTML)") | N/A |
| All gated screens + Login | User photo `Image` controls | N/A - replaced | Replaced by `ModernAvatar` bound to `User().Image` (see Cross-Screen Contracts) | Existing label `"Profile photo of " & User().FullName` |

## Named State

No new variables, collections, context variables, data sources or connectors. All existing state is preserved exactly (names, producers, consumers, initialisation and reset): `gblPortalUser`, `gblDenyReason`, `gblLastSignIn`, `gblTicketPrefill`, `gblFocusTicketNumber`, `gblKbFocusArticle`, `gblAccessRequestTicket`, `colMyTickets`, `colMyAssets`, `colAnnouncements`, `locKbPublished` and every `loc*` context variable; named formulas `nfMyEmail`, `nfPrimaryContact`, `nfActiveAnnouncements`, `nfServicesWithIssues`, `nfMyAssets`.

### New theme tokens (coordinator-applied, read-only for builders)

| Token | Type | Value / use |
| ----- | ---- | ----------- |
| `nfColorBrand` | Color | RGBA(37, 99, 235, 1) electric blue (same value as refined `nfColorSky`) |
| `nfColorAccent` | Color | RGBA(6, 182, 212, 1) cyan, decorative only |
| `nfColorAccentText` | Color | RGBA(14, 116, 144, 1) cyan text on white |
| `nfColorIndigo` | Color | RGBA(30, 27, 75, 1) hero base |
| `nfColorHeroText` | Color | RGBA(255, 255, 255, 1) |
| `nfRadiusCard` / `nfRadiusInner` / `nfRadiusControl` | Number | 16 / 12 / 10 |
| `nfContentMaxWidth` | Number | 1200 |
| `nfSizeHeadline` / `nfSizeSection` / `nfSizeBody` / `nfSizeCaption` | Number | 32 / 20 / 15 / 12 |
| `nfCssFont` | Text (CSS declarations) | Segoe UI font stack |
| `nfCssHeroBg` | Text | indigo -> azure gradient with cyan/blue radial glows |
| `nfCssHealthyBg` / `nfCssWarningBg` / `nfCssDangerBg` | Text | green / amber / red status gradients (all keep >= 4.5:1 against white text at every stop) |
| `nfCssAccentBg` | Text | blue -> cyan accent gradient (thin bars, step circles, icon discs; never behind body text) |
| `nfCssPanel` | Text | `border-radius:16px;box-shadow:...;overflow:hidden;` |
| `nfCssEyebrow` / `nfCssHeadline` / `nfCssHeroBody` | Text | type roles above (headline is the 32px desktop size; append an override `font-size:26px;line-height:34px;` below 760) |
| `nfCssGlassChip` | Text | translucent white stat chip for counts inside hero bands |

Each `nfCss*` token is a string of CSS declarations ending in `;`, intended to be concatenated into an inline `style="..."` attribute, for example:

```
="<div style=""" & nfCssFont & nfCssHeroBg & nfCssPanel & "box-sizing:border-box;padding:32px;text-align:center;"">" & ... & "</div>"
```

### HTML content rules (shared interface for every HtmlViewer)

- Inline `style` attributes only; no `<style>`, `<script>`, `<link>`, `<img>`, `<svg>`, iframes, event attributes or external URLs/fonts. Glyphs come from basic HTML entities or letters/digits inside CSS circles (for example `&#10003;` check, `&#33;` exclamation, `&#9888;` warning sign, `&#10005;` cross). Do not use emoji code points (rendering varies by device font).
- Every data value concatenated into HTML is escaped with this exact pattern (inline; no UDFs):
  `Substitute(Substitute(Substitute(<text>, "&", "&amp;"), "<", "&lt;"), ">", "&gt;")`
  Static literal copy written by the builder needs no escaping.
- HTML formulas read only: existing globals/context variables, cached collections (`colMyTickets`, `colMyAssets`, `colAnnouncements`), existing named formulas used the same way they are already used on that screen, or the output properties of existing controls on the same screen (for example `txtHomeTileOpenValue.Text`). No new `CountRows`/`Filter`/`LookUp` against `'IT Tickets'`, `'IT Services'`, `'Knowledge Articles'`, `'Sign-in Logs'`, `'IT Portal Users'` or any other data source may be introduced; `CountIf(collection, ...)` and `CountRows(collection)` are fine.
- Text rendered only inside HTML must not be the sole carrier of an interactive affordance, validation message or mutation feedback. Those stay native.

### Dataset bounds (unchanged, for badge/row fit)

| Source | Class | Maximum | Invariant / invalidation |
| ------ | ----- | ------- | ------------------------ |
| `colMyTickets` | Mutable local cache of live `'IT Tickets'` (per requester) | Unknown (bounded only by the data-row limit of `ClearCollect`) | Refilled on MyTicketsScreen OnVisible and after close/reopen; never truncate for layout |
| `colMyAssets` | Mutable local cache of live `'IT Hardware Assets'` | Unknown | Refilled OnVisible on Home/NewTicket/MyDevices |
| `colAnnouncements` | Mutable local cache of `nfActiveAnnouncements` | Unknown | Refilled on Home/ServiceStatus |
| `'IT Services'` | Live | Unknown | Read directly as today |
| `Choices('IT Category')` | Fixed option set | 9 (All + 8 chips on KB; 8 choices) | Invalidated if the choice column changes |

## Control Naming

- Existing controls keep their names, creation keywords (`Control:`), variants and versions. Never rename an existing control.
- New controls: `<type><Prefix><Role>` with the screen's existing prefix (`S1`, `Home`, `Deny`, `NewT`, `MyT`, `Kb`, `Stat`, `Dev`). Type abbreviations: `htm` HtmlViewer, `bdg` ModernBadge, `avt` ModernAvatar, `con` GroupContainer, `txt` ModernText, `ico` ModernIcon. Examples: `htmHomeBanner`, `bdgMyTRowStatus`, `avtKbUser`, `conLoginColumn` is NOT valid (wrong prefix) - use `conS1Column`.
- Repeated patterns (header avatar, ticket-status badge) are instantiated per screen under that screen's prefix; no name is reused across screens.
- Names already in use that new controls must not collide with: `conNewTStep1..3` / `txtNewTStep1Num..` (NewTicket "What happens next" card). New form step headings therefore use `conNewTFormStep1..3` / `txtNewTFormStep1..3` or similar.

## Cross-Screen Contracts

Navigation targets, `Navigate` transitions, sign-out resets and prefill/focus hand-offs are unchanged (exact existing formulas preserved): `gblTicketPrefill` (KB / MyDevices -> NewTicket), `gblFocusTicketNumber` (Home / NewTicket -> MyTickets), `gblKbFocusArticle` (NewTicket -> KB), `gblDenyReason` + `gblLastSignIn` (Login / AccessDenied).

### Badge role contract (every ModernBadge in the app)

Each status/priority/state/category pill becomes a `ModernBadge` that shows exactly the replaced pill's existing visible text formula and uses this value -> role mapping (identical to the existing pill colours):

| Domain | Value -> role |
| ------ | ------------- |
| Ticket status (`'Ticket Status (IT Tickets)'`) | New -> info; In Progress -> purple; On Hold -> warning; Resolved -> success; Closed -> neutral; blank/other -> neutral |
| Priority (`'Priority (IT Tickets)'`) | Low -> neutral; Medium -> info; High -> warning; Critical -> danger |
| Service state (`'Service State (IT Services)'`) | Operational -> success; Degraded Performance -> warning; Partial Outage -> warning; Major Outage -> danger; Under Maintenance -> purple; blank -> neutral ("Unknown") |
| Announcement severity (`Severity.Value`) | Info -> info; Advisory -> warning; Critical -> danger; other -> neutral |
| Portal role (`'Portal Role (IT Portal Users)'`) | Employee -> neutral; Service Desk Agent -> info; IT Administrator -> purple |
| Access status (AccessDenied) | `IsBlank(gblDenyReason)` -> neutral "No attempt"; otherwise danger "Access denied" |
| Sign-in outcome | Granted -> success; otherwise danger |
| Asset status (`AssetStatus.Value`) | In Use -> success; In Stock -> info; In Repair -> warning; Retired -> neutral; other -> neutral |
| Warranty state (new, MyDevices) | blank `WarrantyExpires` -> neutral "No warranty date"; days left < 0 -> danger "Warranty expired"; days left <= 30 or remaining share <= 25% -> warning "Expiring soon"; otherwise success "In warranty" (same thresholds as existing `txtDevWarrantyText.Color`) |
| KB category | info (single role) |

Role -> ModernBadge styling, resolved from the builder's own `describe_control` response:
1. If ModernBadge exposes colour inputs that accept a Color (background/fill and foreground/text), bind them to the role's existing token pair: info `nfColorInfoBg`/`nfColorInfoFg`, success `nfColorSuccessBg`/`nfColorSuccessFg`, warning `nfColorWarningBg`/`nfColorWarningFg`, danger `nfColorDangerBg`/`nfColorDangerFg`, purple `nfColorPurpleBg`/`nfColorPurpleFg`, neutral `nfColorNeutralBg`/`nfColorNeutralFg`.
2. Otherwise use its returned theme-colour enum, picking for each role the FIRST member that exists in this order: info [Informative, Brand]; success [Success]; warning [Warning]; danger [Danger, Severe]; purple [Important, Brand]; neutral [Subtle, Informative]; and the first returned appearance among [Tint, Filled, Outline]. Every builder applies the same rule, so all screens converge.
3. `AccessibleLabel` is required on every badge: reuse the replaced pill's AccessibleLabel expression, rewriting any `Self.Text` reference to the explicit text expression (do not assume ModernBadge outputs `Text`).
4. Badges fit their longest label (`LongestLabelFit`): "Degraded Performance", "Service Desk Agent", "Accounts & Access", "Email & Calendar", "Uncategorized", "Warranty expired", "Expiring soon", "In Progress", "Access denied".
5. Badges are display-only: no `OnSelect`, no TabIndex change.

### Avatar contract (every ModernAvatar)

- Replaces the screen's user-photo `Image` (and LoginScreen's `conS1PhotoFrame` circle) at the same position and size (36 x 36 in headers so the existing `con<Prefix>UserArea.Width` formulas stay valid; 48/40 on LoginScreen by its existing breakpoint).
- Name input: `Coalesce(gblPortalUser.'Full Name', User().FullName)` on gated headers; `User().FullName` on LoginScreen. Image input: `User().Image`. Initials fallback is the control's own behaviour.
- `AccessibleLabel: ="Profile photo of " & User().FullName` (existing text). `Visible` = the replaced Image's existing `Visible` formula verbatim.

## YAML Conventions

- Formula prefix `=`; every property value is a Power Fx formula string.
- Multi-line or quote-heavy formulas (all HtmlText bodies) use `|-` block scalars.
- Power Fx string literals use double quotes; a literal `"` inside a string is doubled (`""`). Use single quotes for HTML attribute-internal CSS values such as font names so the HTML stays readable: `style=""font-family:'Segoe UI'""`.
- Enum names exactly as returned by `describe_control` for the selected control (for example `=ButtonAppearance.Primary` as already used). Quote dotted enum identifiers when the returned name contains a dot.
- Existing gallery template-row `Width` bindings are preserved verbatim (`=Parent.TemplateWidth` on Home/MyTickets/ServiceStatus galleries, `=<gallery>.TemplateWidth` elsewhere). Any newly created container that becomes a gallery template row uses `Width: =<galleryName>.TemplateWidth`, never a literal.
- Every new visible control has `AccessibleLabel` where the control supports it; interactive galleries keep `TabIndex: =0`.
- Do not edit `App.pa.yaml` or `_EditorState.pa.yaml`; report any missing shared token to the coordinator.
