# Screen Plan: ServiceStatusScreen

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/ServiceStatusScreen.pa.yaml`
- YAML key: ServiceStatusScreen
- Control name prefix: Stat

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (public access model, `nfServicesWithIssues`, `nfActiveAnnouncements`, Service State / Severity tones, header/footer). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new public status page over Dataverse IT Services and SharePoint IT Announcements. Allowed: this file only.
- Dependencies: reads `nfServicesWithIssues`, `nfActiveAnnouncements`, IT Services; header per shared contract.
- Evidence: SCN-STATUS-LOAD and SCN-NAV-PUBLIC traces.

- Purpose: show live health of IT services and current announcements.
- Layout: ResponsiveRoot `conStatRoot` > header (current = Service Status) > content > footer. Content: title "Service status" + subtitle; overall banner card (tone fill, icon, headline, sub-line "Last checked <time>", "Refresh" secondary button); >= 960 two columns: services list (FillPortions 3) and announcements (FillPortions 2); stacked below.
- Banner: `CountRows(nfServicesWithIssues) = 0` -> Success "All systems operational"; else headline "<n> service(s) with issues" — Danger tone when any service is `'Service State (IT Services)'.'Major Outage'`, otherwise Warning.
- Service row: Service Name (15 Semibold), state pill (tone per table; blank -> Neutral "Unknown"), Status Message (wraps, muted; hide when blank), "Updated <date-time>" from 'Modified On'; left accent bar in state tone.
- Announcements: `nfActiveAnnouncements` rows: severity pill + accent, "Pinned" marker, Title, Body (wraps; ~5-line budget, Approximation beyond), "Published <date>" (+ "until <ExpiresOn>" when set). Empty: "No active announcements."
- Refresh behavior: OnVisible and the Refresh button run `Refresh('IT Services'); Refresh('IT Announcements')` and set a local last-checked time `Now()`.
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs.
- Breakpoint source: `ServiceStatusScreen.Width`.
- Instance-specific measurements: services <= 50 and announcements <= 100 (bounded gallery heights with scroll); pill longest "Degraded Performance".
- Data binding: services `Sort('IT Services', 'Sort Order', SortOrder.Ascending)`.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| STAT-SVC | Service row | Name, state, message, updated | 'Service Name', 'Service State', 'Status Message', 'Modified On' | row texts + pill | tone per table | row stacks pill under name below 760 |
| HOME-ANN | Announcement row | Severity, title, body, publish/expiry, pinned | Severity.Value, Title, Body, PublishOn, ExpiresOn, IsPinned | row texts + pill | tone per Severity | body wraps |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| Banner tone | banner card | issue count / Major Outage presence | Success / Warning / Danger |
| Announcements empty | empty text | `IsEmpty(nfActiveAnnouncements)` | — |
| SURF-HDR-USER / NAV | header | shared | public variant when not granted |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-NAV-STATUS (destination) | none | arrival | N/A | content renders from live sources | N/A | N/A | banner, lists |
| Refresh (local, supports REQ-STATUS) | none | Refresh button OnSelect | IT Services, IT Announcements | re-query; last-checked time updates | N/A | N/A | banner sub-line |
| ACT-NAV-* / ACT-SIGNOUT | shared | header | — | shared | — | — | — |

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

None.

## Mutation Field Ledger

None.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-STATUS-LOAD | 6 services, 1 Degraded, 1 Under Maintenance | open | banner "2 services with issues" Warning; rows by Sort Order with pills/messages/updated; active announcements only | banner, lists | all Operational -> Success; any Major Outage -> Danger |
| SCN-NAV-PUBLIC | not granted | arrive from Screen1 | content visible; header Sign in | header | — |
| SCN-RESPONSIVE | 1366/959/320 | view | columns stack; Refresh reachable | budgets | — |

## Imagery Assignments

None.

## Relevant Data Source Schemas

- IT Services (Dataverse, read-only, <= 50): 'Service Name', 'Service State' (`'Service State (IT Services)'`: Operational, 'Degraded Performance', 'Partial Outage', 'Major Outage', 'Under Maintenance'), 'Status Message', 'Sort Order' (number), 'Modified On'.
- IT Announcements (SharePoint, <= 100) via `nfActiveAnnouncements`: Title, Body (multiline), Severity (choice `.Value`: Info, Advisory, Critical), PublishOn (Date), ExpiresOn (Date), IsPinned (Boolean).

## Required Variants

GroupContainer -> AutoLayout; Gallery -> Vertical.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| Gallery | services, announcements | Vertical | bounded heights |
| ModernText | texts, pills | — | — |
| ModernButton | Refresh, header | — | 44px |
| ModernIcon | banner icon, brand | — | valid names (e.g. "CheckmarkCircle", "Warning", "ErrorCircle") |
| GroupContainer | root, banner, cards, row shells, accent bars | AutoLayout | — |
| Image | header avatar | — | shared |
