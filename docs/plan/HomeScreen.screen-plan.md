# Screen Plan: HomeScreen (login success landing page)

## Assignment

- Action: Create
- Target file: `/home/user/it-dept-app/HomeScreen.pa.yaml`
- YAML key: HomeScreen
- Control name prefix: Home

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (header/footer, Named State, Visual Contract, tone table, nav map). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Specification

### Change and Preservation Contract

- Delta: new gated dashboard shown after a Granted sign-in. Allowed: this file only. Preserve app palette/website look via shared named formulas; do not modify other screens or App.
- Dependencies: reads `gblPortalUser`, `gblLastSignIn`, `nfMyEmail`, `nfActiveAnnouncements`, `nfServicesWithIssues`, `nfMyAssets`, IT Tickets, Sign-in Logs, IT Services; writes `gblTicketPrefill` (Blank) and `gblFocusTicketNumber`; Sign out handler.
- Evidence: SCN-HOME-LOAD/EMPTY/OPEN-TICKET traces, layout budgets at 1366/959/759/320.

- Purpose: welcome the verified user and surface everything at a glance: who they are, sign-in receipt, announcements, metrics, quick actions, latest tickets, service health.
- Layout: ResponsiveRoot `conHomeRoot` (NestedVisibleChildren) > shared header > page content (gated) > shared footer. Page content sections top to bottom:
  1. Welcome banner (img-01 background + navy shade; ManualLayout permitted here as in Screen1's conS1Hero, fixed height, text positioned from Parent.Width): "Welcome back, <Full Name>" (28/24 Bold white), role pill (Portal Role tone), "<Job Title> · <Department>" (blank-safe), access receipt line.
  2. Announcements card: active announcements (severity pill + accent, pinned marker, title, body, publish date) or empty state "No active announcements".
  3. Metric tiles (4): My open tickets, Resolved (last 30 days), Services with issues, My devices — icon, value, label; 4-up >= 960, 2-up >= 480, 1-up below.
  4. Quick actions (5 cards): New ticket, My tickets, Knowledge base, Service status, My devices — icon tile, title, one-line description, full-width button.
  5. Two columns >= 960 (stacked below): "My latest tickets" (5 rows) and "Service health" (strip of service chips + overall summary + "View status" button).
- Applied policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, GalleryRows, LongestLabelFit, ContrastPairs.
- Breakpoint source: `HomeScreen.Width` (960 / 760 / 480).
- Instance-specific measurements: announcements <= 100 (gallery bounded, scroll); latest tickets exactly <= 5 rows; services <= 50 (strip/gallery bounded); tiles values up to 4 digits.
- Text fit: names up to ~60 chars wrap within banner; role pill longest "Service Desk Agent"; tile labels "Resolved (last 30 days)", "Services with issues".
- Visual hierarchy: banner title > section headings (20 Semibold) > card titles > body/captions; primary actions sky.
- Core visualization: metric tiles + service health strip bound to live sources; truthful zeros/empty states (SCN-HOME-EMPTY).
- Controls: GroupContainers (cards/sections), ModernText, ModernButton, ModernIcon, Image (banner, avatar), Gallery (announcements, latest tickets, health strip).
- Data binding (exact semantics):
  - Open tickets: `CountRows(Filter('IT Tickets', 'Requester Email' = nfMyEmail && ('Ticket Status' = New || 'In Progress' || 'On Hold')))` (option values fully qualified).
  - Resolved (30 days): status Resolved or Closed and `'Modified On' >= DateAdd(Today(), -30, TimeUnit.Days)`, same requester filter.
  - Services with issues: `CountRows(nfServicesWithIssues)`. My devices: `CountRows(nfMyAssets)`.
  - Latest tickets: requester filter, sorted `'Created On'` descending, first 5 (delegable filter/sort, FirstN after).
  - Previous sign-in: first Sign-in Logs row with `Email = nfMyEmail`, `Outcome = 'Outcome (Sign-in Logs)'.Granted`, `'Sign-in Log' <> gblLastSignIn.'Sign-in Log'`, sorted `'Attempted On'` descending.
  - Health strip: IT Services sorted by `'Sort Order'` ascending.
- Navigation: shared header (current = Home); quick actions per shared nav map (New ticket sets `gblTicketPrefill` Blank); latest-ticket "View" (ACT-HOME-OPEN-TICKET); "View status" -> ServiceStatusScreen; empty-state "New ticket" -> NewTicketScreen (prefill Blank).
- State: no new shared state; screen may use local context only for layout-independent UI.
- Screen properties: Fill `nfColorPage`; LoadingSpinner Data style with `nfColorSky` if the screen metadata supports it.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| HOME-WELCOME | Banner | Name, role, job title, department | `gblPortalUser`.'Full Name', 'Portal Role', 'Job Title', Department | banner texts + role pill | `"Welcome back, " & gblPortalUser.'Full Name'`; pill tone per shared table | Banner; wraps; blank job/department parts omitted |
| HOME-ACCESS | Banner receipt line | Outcome, time, email; previous sign-in | `gblLastSignIn`.Outcome, 'Attempted On', Email, Reason; previous log 'Attempted On' | caption texts | e.g. "Access granted · Dec 9, 2026 9:41 AM · <email>" and "Previous sign-in: <date-time>" / "This is your first sign-in" | Banner bottom, light-sky text on shade |
| HOME-ANN | Announcement row | Severity, title, body, publish date, pinned | `nfActiveAnnouncements` Severity.Value, Title, Body, PublishOn, IsPinned | row texts + pill | tone per Severity; "Pinned" marker when IsPinned | Body wraps (~4 lines budget; Approximation for longer) |
| HOME-TICKET-ROW | Latest ticket row | Number, title, status, created | 'Ticket Number', Title, 'Ticket Status', 'Created On' | row texts + pill + View | Status tone per table | Number + title + pill visible at 320 (row stacks) |
| HOME-SVC-CHIP | Health strip | Name, state | 'Service Name', 'Service State' | chip | tone per Service State | Horizontal strip or wrapped chips |

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-GATE | page content / sign-in-required card | `!IsBlank(gblPortalUser)` / `IsBlank(gblPortalUser)` | granted vs signed out |
| SURF-HDR-USER | header user area / Sign in | shared | shared |
| SURF-HDR-NAV | gated nav buttons | `!IsBlank(gblPortalUser)` | shared |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-NAV-HOME / MYTICKETS / KB / STATUS / DEVICES / NEWTICKET | per shared header | header buttons; quick-action buttons | N/A | exact shared OnSelect | N/A | N/A | destination |
| ACT-SIGNOUT | granted | header Sign out | N/A | exact shared handler | state | N/A | Screen1 |
| ACT-HOME-OPEN-TICKET | row exists | latest row "View" OnSelect | 'Ticket Number' | `Set(gblFocusTicketNumber, ThisItem.'Ticket Number'); Navigate(MyTicketsScreen, ScreenTransition.None)` | N/A | N/A | MyTickets selects it |

Observed receipt (ACT-LOGIN-CONTINUE, Feedback: Receipt): HOME-ACCESS renders `gblLastSignIn` Outcome, 'Attempted On', Email (Reason may appear in tooltip/caption).

## Data Entry Label Contracts

None.

## Mutation Lifecycle Evidence

Observer only: ACT-LOGIN-CONTINUE receipt via `gblLastSignIn`; ACT-TICKET-SUBMIT / CLOSE / REOPEN changes appear in tiles and latest list because they read IT Tickets directly (no sync step).

## Mutation Field Ledger

None owned.

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-LOGIN-GRANTED (destination) | Granted routine just ran | HomeScreen visible | welcome name, role pill, access line from gblLastSignIn | banner | — |
| SCN-HOME-LOAD | see index | open | tiles 2 / 1 / 1 / 3; one active pinned announcement; 4 tickets newest first; Degraded chip Warning | tiles, galleries | previous sign-in excludes current log |
| SCN-HOME-EMPTY | new user, nothing | open | zeros; "No active announcements"; "You haven't raised any tickets yet" + New ticket; "All systems operational"; "This is your first sign-in" | empty states | — |
| SCN-HOME-OPEN-TICKET | INC-000012 in latest | View | MyTickets detail INC-000012 | nav | — |
| SCN-NAV-GUARD | gblPortalUser blank | view | sign-in-required card only | gate | — |
| SCN-SIGNOUT | granted | Sign out | Screen1, state cleared | header | — |
| SCN-RESPONSIVE | 1366/959/759/320 | view | tiles reflow, columns stack, all buttons reachable | budgets | — |

## Imagery Assignments

| Target | Asset | URL | Fit | Accessible label |
|---|---|---|---|---|
| Welcome banner background (under `RGBA(15, 23, 42, 0.78)` shade) | img-01 | https://cdn.hubblecontent.osi.office.net/m365content/publish/25474d7b-2fd0-4f14-b751-5d4e3c787e97/thumbnails/xlarge.jpg | `ImagePosition.Fill`, full banner | Decorative `=""` |

## Relevant Data Source Schemas

- IT Portal Users (via `gblPortalUser`): 'Full Name', 'Portal Role' (`'Portal Role (IT Portal Users)'`: Employee, Service Desk Agent, IT Administrator), Department, 'Job Title'.
- Sign-in Logs: Email, Outcome (`'Outcome (Sign-in Logs)'`), 'Attempted On' (DateTime), Reason, 'Sign-in Log' (Guid key).
- IT Tickets: Title, 'Ticket Number' (text), 'Ticket Status' (`'Ticket Status (IT Tickets)'`: New, In Progress, On Hold, Resolved, Closed), 'Requester Email', 'Created On', 'Modified On'.
- IT Services: 'Service Name', 'Service State' (`'Service State (IT Services)'`), 'Sort Order' (number).
- IT Announcements (SharePoint) via `nfActiveAnnouncements`: Title, Body, Severity (choice `.Value`), PublishOn, IsPinned.
- IT Hardware Assets via `nfMyAssets` (count only).

## Required Variants

GroupContainer -> AutoLayout (all), ManualLayout (welcome banner only); Gallery -> Vertical (announcements, latest tickets), Horizontal (health strip) — confirm names from metadata.

## Control Decisions

| Query identity | Target roles | Variant | Constraints |
|---|---|---|---|
| GroupContainer | root, header tiers, sections, cards, tiles, gallery row shells, banner | AutoLayout; ManualLayout for banner | one AutoLayout shell per gallery template |
| ModernText | all text, status/role pills | — | pills via Fill/Color/Radius (no ModernBadge) |
| ModernButton | nav, CTA, Sign out/Sign in, quick actions, View, View status | — | `ButtonAppearance`/`ButtonLayout` from metadata; 44px |
| ModernIcon | brand, tile icons, quick-action icons | — | valid Icon names from metadata |
| Image | banner background, header avatar | — | `User().Image` for avatar |
| Gallery | announcements, latest tickets, health strip | Vertical / Horizontal | numeric Height, TemplateSize, TemplatePadding; not described by planner — describe before use |

Not selected: ModernCard (placeholder slots + image band), ModernMetricCard / ModernBadge / ModernAvatar (not described; tiles/pills/avatar built from described controls for exact palette control).
