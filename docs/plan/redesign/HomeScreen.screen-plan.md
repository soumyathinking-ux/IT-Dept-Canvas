# Screen Plan: HomeScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/HomeScreen.pa.yaml`
- YAML key: HomeScreen
- Control name prefix: Home

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conHomeRoot` (scroll) > `conHomeHeader` (top bar with `imgHomeAvatar`, `txtHomeUserName`, sign-out/sign-in; nav bar) > `conHomeBody` (`Visible: =!IsBlank(gblPortalUser)`) > `conHomeContent` (already `Min(1200, ...)` centred; Height = sum of banner + ann card + metrics + quick + cols + 4*24) > `conHomeGate` (signed-out card).
- `conHomeBanner` (ManualLayout, heights 250/270/340/420): `imgHomeBanner` photo + `conHomeBannerShade` (AutoLayout overlay) with `txtHomeEyebrow`, `txtHomeWelcome` ("Welcome back, ..."), `conHomeRoleRow` (`txtHomeRolePill` hand-built pill + `txtHomeJobDept`), `txtHomeAccess`, `txtHomePrevSignIn`.
- KPI tiles `conHomeTileOpen/Resolved/Svc/Dev`: top row = icon tile + value (left), then label + caption (left). Value texts: `txtHomeTileOpenValue`, `txtHomeTileResolvedValue`, `txtHomeTileSvcValue`, `txtHomeTileDevValue`.
- Hand-built pills: `txtHomeRolePill`, `txtHomeAnnSeverity` (in `galHomeAnn`), `txtHomeTicketStatus` (in `galHomeTickets`), `txtHomeHealthChipState` (in `galHomeHealth`). `txtHomeAnnCount` is a count chip (may stay or become a badge; neutral/info).
- Gallery rows use `Width: =Parent.TemplateWidth` (preserve verbatim).

## Change and Preservation Contract

- Delta: gradient HTML welcome banner greeting by time of day and first name with live counts; KPI tiles with centred values and accent icons; pills -> ModernBadge; avatar -> ModernAvatar; cards radius 16.
- Allowed: replace `imgHomeBanner` with HtmlViewer backdrop `htmHomeBanner`; remove `txtHomeEyebrow` and `txtHomeWelcome` (content moves into HTML); replace `txtHomeRolePill`, `txtHomeAnnSeverity`, `txtHomeTicketStatus`, `txtHomeHealthChipState` with badges; replace `imgHomeAvatar` with `avtHomeUser`; restructure KPI tile internals (reparent within tile); update sum formulas (`conHomeContent.Height`, banner heights, tile heights).
- Preserve exactly: `HomeScreen.OnVisible`; all nav/sign-out/quick action/View handlers; `galHomeAnn/galHomeQuick/galHomeTickets/galHomeHealth` Items, Height, TemplateSize, WrapCount, Visible, TabIndex, AccessibleLabel; KPI value formulas (`txtHomeTile*Value.Text`), `txtHomeJobDept`, `txtHomeAccess`, `txtHomePrevSignIn` text formulas and names; gate surfaces; header user-area width formula (avatar stays 36).
- Dependencies: banner counts read existing control outputs; no new queries.

## Changes

1. Banner: keep `conHomeBanner` (ManualLayout) as the band; replace `imgHomeBanner` with HtmlViewer `htmHomeBanner` as its first (back-most) child filling the band; HTML root `nfCssFont & nfCssHeroBg & nfCssPanel`. HTML content (top area, centred): eyebrow "IT SERVICE DESK · ACCESS VERIFIED"; headline greeting; a row of glass chips (`nfCssGlassChip`) with live counts:
   - Greeting semantics: `If(Hour(Now()) < 12, "Good morning", Hour(Now()) < 17, "Good afternoon", "Good evening") & ", " & <first name>` where first name = first space-separated token of `Trim(Coalesce(gblPortalUser.'Full Name', User().FullName))`, escaped per shared rule.
   - Counts: open tickets = `txtHomeTileOpenValue.Text` ("1 open ticket" / "N open tickets"), services with issues = `txtHomeTileSvcValue.Text`, devices = `txtHomeTileDevValue.Text`. Do not duplicate their queries.
   `conHomeBannerShade` stays as the transparent overlay (Fill transparent, radius kept) carrying the native `bdgHomeRole` + `txtHomeJobDept` row and `txtHomeAccess` / `txtHomePrevSignIn` lines (restyled white / `nfColorNavText`, centred), positioned below the HTML text area. Builder sets band heights per breakpoint so HTML text and overlay rows never overlap and nothing clips (prove at 375/768/1366), and updates `conHomeContent.Height`.
2. Role pill -> ModernBadge `bdgHomeRole` (text `Text(gblPortalUser.'Portal Role')`, role per contract). Ticket status -> `bdgHomeTicketStatus` (text `Text(ThisItem.'Ticket Status')`). Severity -> `bdgHomeAnnSeverity` (text `ThisItem.Severity.Value`). Health chip state -> `bdgHomeHealthState` (text `If(IsBlank(ThisItem.'Service State'), "Unknown", Text(ThisItem.'Service State'))`). `txtHomeAnnCount` may become `bdgHomeAnnCount` (info) keeping its text/visibility.
3. KPI tiles: centred vertical stack per tile - accent icon disc (existing semantic tile colours or `nfColorInfoBg` + brand icon), value (32 Bold, `Align.Center`), label (13 Semibold, centred), caption (12 muted, centred). Keep tile height 168 unless proven otherwise; keep all value/label/caption control names and formulas. Radius `nfRadiusCard`.
4. Avatar: `imgHomeAvatar` -> `avtHomeUser` (36, Visible `=!IsBlank(gblPortalUser)`).
5. Cards (`conHomeAnnCard`, tiles, quick cards, tickets/health panels, gate card): Radius* `nfRadiusCard`; inner rows/empty states `nfRadiusInner`; empty states (`conHomeAnnEmpty`, `conHomeTicketsEmpty`) text centred (tickets empty already centred; announcements empty: centre icon + texts by stacking vertically if it fits within the existing 104 height or adjust height + card sum).

## Layout and Visual Impact

- Applied policies: HorizontalReflow, LongestLabelFit, ContrastPairs, GalleryRows (preserved), TouchTarget44.
- Breakpoint source: existing `HomeScreen.Width >= 480/760/960/1200`.
- Instance-specific measurements: column 1200 at 1366 (83 px margins), 343 at 375; banner heights currently 250/270/340/420 (adjust as needed); metrics 168 / 352 / 720; quick gallery rows 190; ticket rows 124; health chips 72.
- Text fit: greeting with long first names (e.g. "Good afternoon, Alexandria") at 26px in 303 px HTML width wraps to 2 lines - budget it; badge longest labels "Service Desk Agent", "Degraded Performance", "In Progress".
- Visual contract: shared hero/card/badge roles.
- Record presentation: ticket row keeps number + date meta, title, status badge, View button.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| home/recent/status | `galHomeTickets` row | Ticket status | `'Ticket Status'` choice | `bdgHomeTicketStatus` | text `=Text(ThisItem.'Ticket Status')` | In `conHomeTicketInfo` where the pill was |
| home/health/state | `galHomeHealth` chip | Service state | `'Service State'` | `bdgHomeHealthState` | text `=If(IsBlank(ThisItem.'Service State'), "Unknown", Text(ThisItem.'Service State'))` | Under service name |
| home/ann/severity | `galHomeAnn` row | Severity | `Severity.Value` | `bdgHomeAnnSeverity` | text `=ThisItem.Severity.Value` | In `conHomeAnnMeta` before pin/date |
| home/banner/role | banner | Portal role | `gblPortalUser.'Portal Role'` | `bdgHomeRole` | text `=Text(gblPortalUser.'Portal Role')` | Banner overlay row with job/department |

## Controls to Add

- `htmHomeBanner` (HtmlViewer) - Change 1.
- `bdgHomeRole`, `bdgHomeTicketStatus`, `bdgHomeAnnSeverity`, `bdgHomeHealthState`, optional `bdgHomeAnnCount` (ModernBadge).
- `avtHomeUser` (ModernAvatar).

## Controls to Remove

`imgHomeBanner`, `txtHomeEyebrow`, `txtHomeWelcome`, `txtHomeRolePill`, `txtHomeAnnSeverity`, `txtHomeTicketStatus`, `txtHomeHealthChipState`, `imgHomeAvatar` (and `txtHomeAnnCount` only if replaced by `bdgHomeAnnCount`). Confirm no remaining references in the file.

## Properties to Update

- `conHomeBannerShade.Fill` -> transparent; overlay text colours white/`nfColorNavText`, centred.
- KPI tile internals per Change 3; `txtHomeTile*Value/Label/Caption` `Align: =Align.Center`.
- Card radii per Change 5; `conHomeContent.Height` and banner height formulas updated.
- Optionally `conHomeContent.Width` literal 1200 -> `nfContentMaxWidth`.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
| ----------- | --------------- | --------------- | ------------------------- |
| home-body | `conHomeBody` | `=!IsBlank(gblPortalUser)` (preserved) | Signed in -> banner + content; signed out -> `conHomeGate` |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-NAV | existing Visible rules | nav bar buttons, `btnHomeQuickAction`, `btnHomeViewAllTickets`, `btnHomeTicketView`, `btnHomeViewStatus`, `btnHomeTicketsEmptyNew`, `btnHomeSignIn` (preserved) | N/A | Navigate + existing `gblTicketPrefill`/`gblFocusTicketNumber` sets | N/A | N/A | destination |
| A-SIGNOUT | signed in | `btnHomeSignOut.OnSelect` (preserved) | N/A | globals blanked, Navigate Login | N/A | N/A | LoginScreen |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

None (no mutations on this screen). `txtHomeAccess` remains the observer of A-SIGNIN's `gblLastSignIn`.

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-CENTER | Signed in, 1366 | Open | `conHomeContent` 1200 wide centred; KPI values/labels centred | widths, `Align` | 375: 343 wide, no overflow |
| S-VIS-HERO-HOME | "Jordan Lee", 3 open, 09:15 | Open | "Good morning, Jordan", "3 open tickets" chip, role badge | `htmHomeBanner`, `bdgHomeRole` | 14:00/19:00 greetings; "1 open ticket"; escaped `&` |
| S-VIS-BADGE (home) | tickets New/In Progress/On Hold/Resolved/Closed; services in all states; Info/Advisory/Critical announcements | Open | badges with matching roles and identical text | `bdg*` | blank service state -> "Unknown" neutral |
| S-VIS-AVATAR | Signed in | Open | `avtHomeUser` 36x36 in header | header | signed out -> hidden; Sign in button shown |
| S-PRESERVE-DIAG | done | compile/check | clean; no delegation warning from banner (reads control outputs only) | coordinator | N/A |

## Imagery Assignments

`imgHomeBanner` (photo URL) removed; replaced by CSS gradient in `htmHomeBanner`. No new imagery.

## Control Decisions

- `HtmlViewer` (query `HtmlViewer`, `Control: HtmlViewer`): `htmHomeBanner` inside ManualLayout `conHomeBanner` (X/Y/Width/Height), `Padding*: =0`. AccessibleLabel only if returned.
- `ModernBadge` (query `ModernBadge`): `bdgHomeRole`, `bdgHomeTicketStatus`, `bdgHomeAnnSeverity`, `bdgHomeHealthState` (+ optional count). Styling per shared Badge role contract (colour inputs first, else enum preference lists). Three of these live inside gallery templates - confirm the returned control supports gallery containment (it is a standard modern control).
- `ModernAvatar` (query `ModernAvatar`): `avtHomeUser`.
- Existing controls keep keywords/versions.
