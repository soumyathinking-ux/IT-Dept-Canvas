# Screen Plan: MyDevicesScreen

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/MyDevicesScreen.pa.yaml`
- YAML key: MyDevicesScreen
- Control name prefix: Dev

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (`nfMyAssets`, gblTicketPrefill Devices shape, AssetStatus tones, header/footer). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new gated SharePoint-backed device page. Allowed: this file only.
- Dependencies: reads `nfMyAssets`; produces Devices prefill record; header per shared contract.
- Evidence: SCN-DEVICES-* and SCN-TICKET-PREFILL (source) traces.

- Purpose: show the hardware assigned to the user, warranty health, and a one-tap problem report.
- Layout: ResponsiveRoot `conDevRoot` > header (current = My Devices) > gated content > footer. Content: title "My devices" + subtitle; summary strip of small stat chips ("<n> devices", "<n> in repair", "<n> warranty expired") computed from `nfMyAssets`; device card grid: 3 columns >= 1200, 2 columns >= 760, 1 column below (Gallery with WrapCount or equivalent; builder proves row height for the tallest card).
- Device card: type icon tile (sky tint; icon by DeviceType.Value: Laptop, Desktop, Monitor, Phone, Tablet, Peripheral -> valid ModernIcon names), Title (asset tag, 16 Semibold), DeviceType label, AssetStatus pill, labeled rows Model, Serial number, Purchased <date>; warranty block: progress bar (GroupContainer track `nfColorNeutralBg` with inner fill width = track width × remaining fraction; fill tone Success when > 25% remaining, Warning when <= 25%, none when expired) + text "<n> months remaining · until <date>" / Danger "Warranty expired <date>" / "No warranty date"; "Report a problem" secondary button full card width.
- Warranty math: remaining fraction = clamp((WarrantyExpires - Today) / (WarrantyExpires - PurchaseDate), 0, 1) using DateDiff in days; when PurchaseDate blank or total <= 0 -> show text only (no bar); expired when WarrantyExpires < Today().
- Ordering: `nfMyAssets` sorted by DeviceType.Value then Title (local; <= 20 rows).
- Empty state: "No devices are assigned to you" + "If this is wrong, raise a ticket." + "New ticket" (prefill Blank).
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs.
- Breakpoint source: `MyDevicesScreen.Width`.
- Instance-specific measurements: <= 20 assets per user (gallery height may fit all rows at the widest branch; otherwise bounded with scroll); longest pill "In Repair"; serial numbers up to ~20 chars wrap.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| DEV-CARD | Device card | Tag, type icon + label, model, serial, status, purchase date, warranty remaining/expired | Title, DeviceType.Value, Model, SerialNumber, AssetStatus.Value, PurchaseDate, WarrantyExpires | card texts, icon, pill, bar | tones per shared table; dates "mmm d, yyyy" | all visible on card at every width |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-GATE | content / sign-in card | shared | shared |
| Empty state | empty card | `IsEmpty(nfMyAssets)` | — |
| Warranty bar / expired warning | per card | dates present / expired | bar hidden when no dates; warning only when expired |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-DEVICE-REPORT | granted; card visible | "Report a problem" OnSelect | ThisItem.Title (asset tag) | `Set(gblTicketPrefill, {Category: 'IT Category'.Hardware, AssetTag: ThisItem.Title, Source: "My Devices"}); Navigate(NewTicketScreen, ScreenTransition.None)` | N/A | N/A | NewTicket Hardware + device selected |
| ACT-NAV-NEWTICKET (empty state) / ACT-NAV-* / ACT-SIGNOUT | shared | — | — | shared | — | — | — |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

None (read-only).

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-DEVICES-LOAD | 3 assets for me + 1 for someone else | open | 3 cards with all fields; bars proportional; expired warning; "No warranty date" | cards | blank PurchaseDate -> text only |
| SCN-DEVICES-EMPTY | none | open | empty state + New ticket | empty card | — |
| SCN-TICKET-PREFILL (source) | LT-0042 card | Report a problem | NewTicket Hardware + LT-0042 | nav | — |
| SCN-NAV-GUARD | not granted | view | sign-in card | gate | — |
| SCN-RESPONSIVE | 1366/959/320 | view | 3/2/1 columns; button reachable | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

IT Hardware Assets (SharePoint, read-only, <= 20 per user) via `nfMyAssets`: Title (asset tag), DeviceType (choice `.Value`: Laptop, Desktop, Monitor, Phone, Tablet, Peripheral), Model, SerialNumber, AssignedToEmail, AssetStatus (choice `.Value`: In Use, In Stock, In Repair, Retired), PurchaseDate (Date), WarrantyExpires (Date).

## Required Variants

GroupContainer -> AutoLayout; Gallery -> Vertical (with WrapCount).

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| Gallery | device grid | Vertical | WrapCount responsive; TemplateSize covers tallest card |
| GroupContainer | root, cards, progress track/fill, summary chips | AutoLayout (track may be ManualLayout if the fill width must be positioned; keep it inside the card) | — |
| ModernText | texts, pills | — | — |
| ModernButton | Report a problem, header | — | 44px |
| ModernIcon | device type icons, brand | — | valid names from metadata |
| Image | header avatar | — | shared |

Not selected: ModernProgressBar (not described in planning; custom bar gives exact tone control). If the builder's direct description of ModernProgressBar is used instead, keep the same fraction/tone semantics.
