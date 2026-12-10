# Screen Plan: LoginScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/LoginScreen.pa.yaml`
- YAML key: LoginScreen
- Control name prefix: S1

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (tokens, HTML rules, badge/avatar contracts, naming). Theme tokens are applied by the coordinator before you start; confirm they compile.

## Current State

- Root `ScreenContainer1` (AutoLayout, vertical, scroll) > `HeaderContainer1` (72 high, literal navy fill, brand + nav buttons) > `MainContainer1` (horizontal >= 960 / vertical, white) > `FooterContainer1`.
- `MainContainer1` > `conS1Hero` (ManualLayout: `imgS1Hero` photo, `conS1HeroShade` overlay, `txtS1HeroEyebrow`, `txtS1HeroTitle`, `txtS1HeroBody`, `txtS1HeroPoints`, positioned via `txtS1HeroEyebrow.X/Y`) and `conS1LoginPane` > `conS1LoginCard` (title, subtitle, `conS1Identity` with `conS1PhotoFrame` > `imgS1UserPhoto` + name/email texts, error text, `btnS1SignIn`, help note, contact button, `conS1ContactPanel`). Card `Height` is an explicit sum of child heights.
- Many literal RGBA fills/colours instead of `nfColor*` tokens.

## Change and Preservation Contract

- Delta: hero becomes one HtmlViewer panel (gradient + glow, eyebrow, large centred headline, body, check-mark feature list); sign-in card heading/subtitle centred; ModernAvatar for the signed-in user; stronger primary button; content centred in a max-1200 column; literal colours swapped for tokens.
- Allowed: remove `imgS1Hero`, `conS1HeroShade`, `txtS1HeroEyebrow`, `txtS1HeroTitle`, `txtS1HeroBody`, `txtS1HeroPoints` (display-only, replaced by `htmS1Hero`; their only references are each other); remove `conS1PhotoFrame` + `imgS1UserPhoto` (replaced by `avtS1User`); restyle every other control; add wrapper container(s) for centring; update `conS1LoginCard.Height`, `conS1Identity` sizing and any other sum formula.
- Preserve exactly: `btnS1SignIn.OnSelect`, `DisplayMode`, `Text`; `btnS1NavKb/Status/Contact`, `btnS1ContactInline`, `btnS1ContactClose`, `btnS1ContactCall`, `btnS1ContactEmail` handlers/visibility; `txtS1SignInError` text/visibility; `txtS1HelpNote`, `txtS1ContactDetails` formulas; `locS1Busy`, `locS1SignInError`, `locS1ShowContact`; `txtS1UserName`/`txtS1UserEmail` bindings; root/scroll; breakpoints 480/760/960.
- Dependencies: none cross-screen beyond tokens.

## Changes

1. Hero: replace the hero children with one HtmlViewer `htmS1Hero` (`Control: HtmlViewer`). HTML (inline styles, shared tokens): root div `nfCssFont & nfCssHeroBg & nfCssPanel`, centred text; eyebrow "INFORMATION TECHNOLOGY DEPARTMENT"; headline "Everything IT, one secure sign-in." (32/26 per shared type roles); body "Raise tickets, track requests, manage devices and browse the knowledge base from the IT Service Desk portal."; three feature rows each with a check glyph in a small accent circle (`nfCssAccentBg`): "24/7 incident reporting", "Software and hardware requests", "Live status of IT services". At < 960 the band may show eyebrow + headline only (as today) within its smaller height. Keep `conS1Hero` as the sized holder (or place the HtmlViewer directly in its slot) with the existing breakpoint sizing semantics (FillPortions 1 at >= 960; fixed band height < 960, currently 280).
2. Centred column: at >= 960 the hero panel and sign-in pane sit side by side inside a centred column `Min(nfContentMaxWidth, LoginScreen.Width - 80)` with a 24 gap and vertical page padding, on `nfColorPage`; the hero is a rounded floating panel (radius 16, shadow) rather than full-bleed. At < 960 they stack full width with 16 side padding. Header and footer remain full-bleed (switch their literal navy fills to `nfColorNavy`, footer text to `nfColorFooterText`).
3. Sign-in card: card radius `nfRadiusCard`, `DropShadow.Regular`, border `nfColorBorder`; `txtS1LoginTitle` and `txtS1LoginSub` `Align.Center` (title may use `nfSizeHeadline` capped to fit, or stay 26-28 Bold - builder proves fit in 356 px inner width at 375).
4. Identity: replace `conS1PhotoFrame` + `imgS1UserPhoto` with ModernAvatar `avtS1User` (48 at >= 480, 40 below; name `User().FullName`, image `User().Image`, `AccessibleLabel: ="Profile photo of " & User().FullName`). Keep `txtS1IdentityCaption`, `txtS1UserName`, `txtS1UserEmail`; identity row may stay horizontal (avatar + text) or centre-stack - builder chooses and updates `conS1Identity.Height` and the card height sum.
5. Stronger primary button: `btnS1SignIn` keeps handler/text/DisplayMode; set `BasePaletteColor: =nfColorBrand`, Height 48 (and `LayoutMinHeight` 48), `FontWeight.Semibold`, Size 16, stretched to card width. Update card height sum (+4).
6. Token swap: literal `RGBA(15, 23, 42, 1)` fills -> `nfColorNavy`; `RGBA(241, 245, 249, 1)` -> `nfColorPage`; `RGBA(2, 132, 199, 1)` -> `nfColorSky`; `RGBA(56, 189, 248, 1)` -> `nfColorSkyLight`; text colours -> `nfColorText` / `nfColorMuted` / `nfColorNavText` as semantically matched. `LoadingSpinnerColor` may become `nfColorSky`.

## Layout and Visual Impact

- Applied policies: ResponsiveRoot (preserved), HorizontalReflow, TouchTarget44, LongestLabelFit, ContrastPairs.
- Breakpoint source: existing `LoginScreen.Width >= 480 / 760 / 960`.
- Instance-specific measurements: `MainContainer1.LayoutMinHeight` currently 680 (>= 960) / 960 (stacked) - recompute for the new padding/column; card width `Min(420, Parent.Width - 32)`; `conS1LoginPane.LayoutMinWidth` 480 at >= 960. Prove at 375 / 768 / 1366 that the hero HTML is not clipped, the card fits, contact panel open state fits, and all buttons are reachable.
- Text fit: headline 34 chars at 26px inside a 343 px band (2 lines); feature rows wrap; card title "Sign in".
- Visual contract: shared Surfaces/Actions roles.
- Record presentation: N/A.

## Required Record Fields

N/A (no record surfaces).

## Controls to Add

- `htmS1Hero` - HtmlViewer, hero panel per Change 1; `Padding*: =0`, transparent Fill.
- `avtS1User` - ModernAvatar per Change 4.
- Optional `conS1Column` (GroupContainer AutoLayout) for the centred column.

## Controls to Remove

`imgS1Hero`, `conS1HeroShade`, `txtS1HeroEyebrow`, `txtS1HeroTitle`, `txtS1HeroBody`, `txtS1HeroPoints`, `conS1PhotoFrame`, `imgS1UserPhoto`.

## Properties to Update

- `btnS1SignIn`: BasePaletteColor `=nfColorBrand`, Height/LayoutMinHeight `=48`, Size `=16` (handler/Text/DisplayMode/AccessibleLabel preserved).
- `txtS1LoginTitle`, `txtS1LoginSub`: `Align: =Align.Center`.
- `conS1LoginCard`: Radius* `=nfRadiusCard`; Height sum updated.
- Literal colours -> tokens per Change 6.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| login-contact | `conS1ContactPanel` | `=locS1ShowContact` (preserved) | Open after Contact IT; hidden otherwise |
| login-error | `txtS1SignInError` | `=!IsBlank(locS1SignInError)` (preserved) | After failed verification |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-SIGNIN | `!locS1Busy` | `btnS1SignIn.OnSelect` (preserved verbatim) | `'IT Portal Users'` by email; new `'Sign-in Logs'` row | Granted -> Home; denied -> AccessDenied; error -> `locS1SignInError` | `'Sign-in Logs'` Summary, Email, Outcome, Reason, 'Attempted On' | Feedback: Preserve - static proof the handler is unchanged | `txtS1SignInError`; destination screens |
| A-CONTACT | none | `btnS1NavContact`, `btnS1ContactInline`, `btnS1ContactClose` (preserved) | N/A | toggle `locS1ShowContact` | N/A | N/A | `conS1ContactPanel.Visible` |
| A-NAV | none | `btnS1NavKb`, `btnS1NavStatus` (preserved) | N/A | Navigate KB / Status | N/A | N/A | destination |

## Data Entry Label Contracts

None (no inputs).

## Mutation Lifecycle Evidence

A-SIGNIN: Feedback: Preserve - `Set(gblLastSignIn, logRecord)`, `gblPortalUser`/`gblDenyReason` sets and navigation unchanged; canonical `'Sign-in Logs'`; destinations Home (`txtHomeAccess`) / AccessDenied (`conDenyAttempt`); stable ID `gblLastSignIn.'Sign-in Log'`; no new focus.

## Mutation Field Ledger

A-SIGNIN creates Summary, Email, Outcome, Reason, 'Attempted On' (Changed) via the unchanged Patch; proof = byte-identical handler text.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-LOGIN | Not signed in | Open at 1366 and 375 | Single HTML hero panel with eyebrow, centred headline, body + 3 check features (>= 960); centred card heading/subtitle; avatar shows photo/initials | `htmS1Hero`, `avtS1User` | 375: no overlap/clipping; hero shows eyebrow + headline |
| S-VIS-CENTER (login slice) | width 1366 | Open | Hero + pane inside a centred <= 1200 column | column container width | 959 vs 960 boundary switches stacked/split cleanly |
| S-PRESERVE-SIGNIN-GRANT | Active user | Continue to portal | Navigate Home | handler unchanged | Lookup error -> error text visible, card height grows correctly |
| S-PRESERVE-SIGNIN-DENY | Locked user | Continue to portal | Navigate AccessDenied | handler unchanged | N/A |
| S-PRESERVE-DIAG | edits done | compile/check | 0 errors/warnings/issues | coordinator | N/A |

## Imagery Assignments

`imgS1Hero` (server-room photo URL) is removed and replaced by the CSS gradient in `htmS1Hero`. No new imagery.

## Control Decisions

- `HtmlViewer` (query identity `HtmlViewer`, keyword `Control: HtmlViewer`, classic): describe before use; target `htmS1Hero`. Use `HtmlText`, `Padding*`, `Width/Height` or `FillPortions`/`LayoutMin*` per returned metadata; no Radius props (radius/shadow live in HTML). If an `AccessibleLabel` input is returned, set it to "IT Service Desk: Everything IT, one secure sign-in."; otherwise rely on the readable HTML text.
- `ModernAvatar` (query identity `ModernAvatar`): describe before use; target `avtS1User`; bind returned name/image inputs per shared Avatar contract.
- Existing `ModernButton`, `ModernText`, `ModernIcon`, `GroupContainer` keep their keywords/versions; no upgrades.
