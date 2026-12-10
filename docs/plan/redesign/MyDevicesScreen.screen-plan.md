# Screen Plan: MyDevicesScreen

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/MyDevicesScreen.pa.yaml`
- YAML key: MyDevicesScreen
- Control name prefix: Dev

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md`.

## Current State

- `conDevRoot` > header (user photo Image in user area) > `conDevBody` (`!IsBlank(gblPortalUser)`) > `conDevContent` (`Min(1200, ...)`; Height = `conDevTitleBlock.Height + 24 + If(conDevSummary.Visible, conDevSummary.Height + 24, 0) + If(galDevGrid.Visible, galDevGrid.Height, conDevEmpty.Height)`) > gate.
- `conDevTitleBlock`: `txtDevTitle`, `txtDevSubtitle`. `conDevSummary` (Visible `!IsEmpty(colMyAssets)`): `conDevChips` (three hand-built pill containers `conDevChipAll/Repair/Expired` with icons + count texts) + `txtDevSummaryCaption`.
- `galDevGrid` (WrapCount 3/2/1, TemplateSize 360/400, row cap formula preserved) > `conDevCard` (`Width: =galDevGrid.TemplateWidth`): head (`conDevTypeTile`, `txtDevTag`, `txtDevType`, `txtDevStatus` hand-built pill), details rows, `conDevWarranty` (label, pct, bar, text, expired callout), `btnDevReport`.
- `conDevEmpty` centred empty card.

## Change and Preservation Contract

- Delta: gradient HTML banner with device counts; polished device cards (radius 16, clearer head); asset (repair) state and warranty state as ModernBadges; avatar -> ModernAvatar.
- Allowed: replace `conDevTitleBlock`, `txtDevTitle`, `txtDevSubtitle` with `htmDevBanner`; remove `conDevChips` and its children (three counts move into the banner as glass chips - hand-built pill containers directly replaced); keep `conDevSummary` with `txtDevSummaryCaption` (or reparent the caption) and update its height; replace `txtDevStatus` with `bdgDevStatus`; add `bdgDevWarranty`; replace header photo Image; update `conDevContent.Height` and `conDevSummary.Height`.
- Preserve exactly: `OnVisible`; `galDevGrid` Items/Height (incl. row cap)/TemplateSize/WrapCount/Visible/TabIndex/AccessibleLabel; `btnDevReport` handler; warranty pct/bar/text/expired formulas; detail rows; empty state and gate.

## Changes

1. Banner `htmDevBanner`: hero gradient, centred; eyebrow "IT ASSETS"; headline "My devices"; body = existing subtitle copy; three glass chips (only when `!IsEmpty(colMyAssets)`; otherwise a single "No devices assigned" chip): `CountIf(colMyAssets, true)` devices, `CountIf(colMyAssets, AssetStatus.Value = "In Repair")` in repair, `CountIf(colMyAssets, !IsBlank(WarrantyExpires) && WarrantyExpires < Today())` warranties expired - same expressions and singular/plural copy as the removed chip texts.
2. Card head: `txtDevStatus` -> `bdgDevStatus` (text `Coalesce(ThisItem.AssetStatus.Value, "Unknown")`, asset mapping). Add `bdgDevWarranty` in `conDevWarrantyHead` (replacing nothing; may sit right of the "Warranty" label where `txtDevWarrantyPct` is, with pct kept or moved) using the warranty mapping and texts "No warranty date" / "Warranty expired" / "Expiring soon" / "In warranty"; thresholds identical to `txtDevWarrantyText.Color` logic (left <= 30 days or remaining share <= 25% -> warning). Keep `txtDevWarrantyExpired` callout, bar and text.
3. Card polish: `conDevCard` radius `nfRadiusCard`, `DropShadow.Semilight`; type tile uses accent pair; inner callouts `nfRadiusInner`; `btnDevReport` unchanged except styling tokens. Card content must stay within TemplateSize 360 / 400 (prove sum incl. new badge).
4. Avatar: header user photo Image -> `avtDevUser`.

## Layout and Visual Impact

- Applied policies: GalleryRows (preserved), LongestLabelFit, HorizontalReflow, TouchTarget44, ContrastPairs.
- Breakpoint source: `MyDevicesScreen.Width >= 760/1200`.
- Instance-specific measurements: card 360 (>= 760) / 400 high, width = TemplateWidth (3 cols at >= 1200 -> ~384 px at 1200 column); head row 44 with tile 44 + title column + status badge; warranty head 18 (badge may need 24 - rebalance within card budget).
- Text fit: "In Repair", "Expiring soon", "Warranty expired" badges; asset tags.
- Visual contract: shared.
- Record presentation: tag, type, status badge, model, serial, purchased, warranty (badge + bar + text), Report button on every card.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
| --------- | -------------- | -------------- | ------------ | ------------- | ------------- | ------------------------ |
| dev/card/status | `conDevCard` head | Asset status | `ThisItem.AssetStatus.Value` | `bdgDevStatus` | text `=Coalesce(ThisItem.AssetStatus.Value, "Unknown")` | head row right |
| dev/card/warranty | `conDevWarranty` | Warranty state | `ThisItem.WarrantyExpires`, `ThisItem.PurchaseDate` | `bdgDevWarranty` | role/text per shared warranty mapping | warranty head |

## Controls to Add

`htmDevBanner`; `bdgDevStatus`, `bdgDevWarranty`; `avtDevUser`.

## Controls to Remove

`conDevTitleBlock`, `txtDevTitle`, `txtDevSubtitle`, `conDevChips`, `conDevChipAll`, `icoDevChipAll`, `txtDevChipAll`, `conDevChipRepair`, `icoDevChipRepair`, `txtDevChipRepair`, `conDevChipExpired`, `icoDevChipExpired`, `txtDevChipExpired`, `txtDevStatus`, `imgDevAvatar` (header user photo; replaced by `avtDevUser`, keep `Visible: =!IsBlank(gblPortalUser)` and `conDevUserArea.Width` unchanged since avatar stays 36). Verify the exact repair/expired chip child names in YAML before deleting.

## Properties to Update

`conDevContent.Height`, `conDevSummary.Height` (caption only), card radii.

## State-Driven Surface Visibility

None changed.

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ------ | ------------- | --------------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-DEV-REPORT | card visible | `btnDevReport.OnSelect` (preserved) | `colMyAssets` `Title` | `gblTicketPrefill` {Hardware, AssetTag, "My Devices"}; Navigate NewTicket | N/A | N/A | NewTicket linked device |
| A-NAV / A-SIGNOUT | — | header/nav/empty-state buttons (preserved) | N/A | existing | N/A | N/A | existing |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

None.

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-HERO-OTHER (Dev) | 4 devices, 1 in repair, 1 expired | Open | Banner chips "4 devices", "1 in repair", "1 warranty expired" | `htmDevBanner` | 0 devices -> "No devices assigned"; centred empty card |
| S-VIS-BADGE (Dev) | devices in each status; warranties blank/expired/20 days/2 years | Open | status + warranty badges per mapping | `bdgDevStatus`, `bdgDevWarranty` | blank status -> "Unknown" |
| S-PRESERVE-DEV | LT-0042 | Report a problem | NewTicket with Hardware + LT-0042 | NewTicket | N/A |
| S-PRESERVE-DIAG | done | compile/check | clean | coordinator | N/A |

## Imagery Assignments

None.

## Control Decisions

- `HtmlViewer` (`Control: HtmlViewer`): `htmDevBanner`.
- `ModernBadge`: `bdgDevStatus`, `bdgDevWarranty` (inside `galDevGrid` template). `ModernAvatar`: `avtDevUser`.
- Existing controls keep keywords/versions.
