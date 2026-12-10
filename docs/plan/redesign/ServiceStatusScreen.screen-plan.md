# Screen Plan: ServiceStatusScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/ServiceStatusScreen.pa.yaml`
- YAML key: ServiceStatusScreen
- Control name prefix: Stat

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conStatRoot` > header (user photo Image in user area) > `conStatBody` (not gated) > `conStatContent` (`Min(1200, ...)`; Height = `conStatTitleBlock.Height + 24 + conStatBanner.Height + 24 + conStatMain.Height`).
- `conStatTitleBlock`: `txtStatEyebrow`, `txtStatTitle`, `txtStatSubtitle`.
- `conStatBanner` (state-coloured Fill/Border via `nfServicesWithIssues`): `conStatBannerIconTile` > `icoStatBanner`; `conStatBannerText` > `txtStatBannerHeadline`, `txtStatBannerDetail`, `txtStatBannerChecked`; `btnStatRefresh`.
- `conStatMain`: `conStatSvcCard` (`galStatServices`, row pill `txtStatSvcPill`, `Width: =Parent.TemplateWidth`) + `conStatAnnCard` (announcements; inspect for a hand-built severity pill).

## Change and Preservation Contract

- Delta: one large HTML health banner whose gradient follows overall state (green / amber / red), merging the page title; service state (and announcement severity if hand-built) -> ModernBadge; cards radius 16; avatar -> ModernAvatar.
- Allowed: remove `conStatTitleBlock`, `txtStatEyebrow`, `txtStatTitle`, `txtStatSubtitle`, `conStatBannerIconTile`, `icoStatBanner`, `txtStatBannerHeadline`, `txtStatBannerDetail` (copy moves into HTML); add `htmStatHealth` and a wrapper band; keep `txtStatBannerChecked` and `btnStatRefresh` native (they are refresh feedback/action); replace `txtStatSvcPill` (and any announcement severity pill) with badges; update `conStatContent.Height`.
- Preserve exactly: `OnVisible`; `btnStatRefresh` (OnSelect, DisplayMode, Text, Icon, AccessibleLabel); `txtStatBannerChecked` text/colour formulas; `galStatServices` Items/Height/TemplateSize/Visible/TabIndex; announcements gallery; `locStatRefreshing`, `locStatRefreshFailed`, `locStatCheckedAt`; the existing overall-state predicate.

## Changes

1. Health band (e.g. ManualLayout `conStatHealthBand` with `htmStatHealth` behind and a transparent native overlay holding `txtStatBannerChecked` + `btnStatRefresh`; or an AutoLayout card where `htmStatHealth` is the full-width top part and the native row sits inside the same gradient by placing it in the overlay - builder chooses, the visual must read as one banner). HTML:
   - Background selection uses the existing predicate verbatim: `If(IsEmpty(nfServicesWithIssues), nfCssHealthyBg, !IsBlank(LookUp(nfServicesWithIssues, 'Service State' = 'Service State (IT Services)'.'Major Outage')), nfCssDangerBg, nfCssWarningBg)` plus `nfCssPanel` and `nfCssFont`.
   - Centred content: eyebrow "SYSTEM HEALTH"; page headline "Service status"; large status disc (white translucent circle with `&#10003;` / `&#9888;` / `&#10005;` per state); state headline = existing `txtStatBannerHeadline` copy (`CountIf(nfServicesWithIssues, true)` form, as already used); detail = existing `txtStatBannerDetail` copy (Concat of up to 3 affected service names, escaped).
   - Below/inside: native `txtStatBannerChecked` (white/`nfColorNavText` normally; keep its danger colour logic legible on the gradient - use a white-on-translucent pill or keep the existing colour on a light chip) and `btnStatRefresh` (white outline or light primary on the gradient, >= 44 high).
2. Badges: `txtStatSvcPill` -> `bdgStatSvcState` (existing Switch text, AccessibleLabel `"Current status " & <same Switch text>`); any hand-built announcement severity pill -> `bdgStatAnnSeverity` (severity mapping).
3. Cards: `conStatSvcCard`, `conStatAnnCard` radius `nfRadiusCard`; inner panels `nfRadiusInner`; empty states centred (already).
4. Avatar: header user photo Image -> `avtStatUser`.

## Layout and Visual Impact

- Applied policies: HorizontalReflow, TouchTarget44, LongestLabelFit, ContrastPairs, GalleryRows (preserved).
- Breakpoint source: `ServiceStatusScreen.Width >= 760/960`.
- Instance-specific measurements: band must fit eyebrow + 32/26 headline + disc + state headline + up to 2-line detail + checked text + 44 button at 343 width (stacked) and 1200 (row); `conStatMain` heights unchanged; service rows 163/213.
- Text fit: "Degraded Performance" badge; detail with 3 long service names + " and N more".
- Visual contract: white text on status gradients (tokens keep >= 4.5:1).
- Record presentation: service name, state badge, message, updated retained.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| stat/svc/state | `galStatServices` row | Service state | `ThisItem.'Service State'` | `bdgStatSvcState` | existing `txtStatSvcPill.Text` Switch (Operational ... "Unknown") | `conStatSvcTop` beside name (>= 760) / below (< 760) |
| stat/ann/severity | announcement row | Severity | `Severity.Value` | `bdgStatAnnSeverity` (only if a hand-built pill exists) | existing pill text | existing position |

## Controls to Add

`htmStatHealth` (HtmlViewer), optional `conStatHealthBand` wrapper; `bdgStatSvcState`, optional `bdgStatAnnSeverity`; `avtStatUser`.

## Controls to Remove

`conStatTitleBlock`, `txtStatEyebrow`, `txtStatTitle`, `txtStatSubtitle`, `conStatBannerIconTile`, `icoStatBanner`, `txtStatBannerHeadline`, `txtStatBannerDetail`, `conStatBannerText` (if emptied), `txtStatSvcPill`, announcement severity pill (if replaced), header user photo Image. `conStatBanner` may be kept as the native overlay row or removed if its two retained children are reparented.

## Properties to Update

`conStatContent.Height` (new band height replaces title block + banner); card radii.

## State-Driven Surface Visibility

None changed (whole-surface gating unchanged).

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-STAT-REFRESH | `!locStatRefreshing` | `btnStatRefresh.OnSelect` + screen `OnVisible` (preserved) | `'IT Services'`, `'IT Announcements'` | refresh, recollect `colAnnouncements`, set `locStatCheckedAt` / failure flag | N/A | N/A | `txtStatBannerChecked` (native), `htmStatHealth` state |
| A-NAV / A-SIGNOUT | — | header/nav (preserved) | N/A | existing | N/A | N/A | existing |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

None.

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-STAT | (a) all Operational (b) one Partial Outage (c) one Major Outage | Open | green / amber / red gradient; copy "All systems operational" / "1 service with issues" + affected list | `htmStatHealth` | 5 affected -> "... and 2 more" |
| S-PRESERVE-STAT | any | Refresh | "Refreshing…" disabled then "Last checked h:mm" | `btnStatRefresh`, `txtStatBannerChecked` | failure -> "Couldn't refresh..." legible on gradient |
| S-VIS-BADGE (Stat) | services in each state | Open | badges per mapping | `bdgStatSvcState` | blank -> "Unknown" neutral |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None.

## Control Decisions

- `HtmlViewer` (`Control: HtmlViewer`): `htmStatHealth`.
- `ModernBadge`: `bdgStatSvcState` (+ optional severity). `ModernAvatar`: `avtStatUser`.
- If a ManualLayout band is used: `GroupContainer` `Variant: ManualLayout`; reparented native controls get X/Y/Width/Height.
- Existing controls keep keywords/versions.
