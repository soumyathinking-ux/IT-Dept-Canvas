# Canvas App Plan

## Mode

EDIT

## Requirements

Source of truth: `/home/user/it-dept-app/canvas-app-requirements.md` (Original Request, approved clarifications, Change and Preservation Contract, Data contracts, Feasibility decisions, Capability Inventory). Summary of the approved edit:

- Modify Screen1: replace username/password sign-in with the signed-in Microsoft identity ("Signed in as" name, email, photo) and a "Continue to portal" action that checks `User().Email` against Dataverse **IT Portal Users**, writes one **Sign-in Logs** row per attempt and routes Active -> HomeScreen, no record / Disabled / Locked -> AccessDeniedScreen. Header links become real: Knowledge Base -> KnowledgeBaseScreen, System Status -> ServiceStatusScreen, Contact IT -> in-page primary Support Contact panel.
- Create HomeScreen (login success), AccessDeniedScreen (login failure), NewTicketScreen, MyTicketsScreen, KnowledgeBaseScreen, ServiceStatusScreen, MyDevicesScreen, all bound to the 6 Dataverse tables and 2 SharePoint lists. No placeholders, no mock data; consistent website look (navy header with nav + avatar + sign out, footer), cards, status pills, metric tiles, empty states, responsive.

## Change and Preservation Contract

| Field | Content |
|---|---|
| Requested delta | As in requirements: static login -> identity verification + audit + routing; six more working screens. Acceptance example: `Soumyaoffice@0p1k4.onmicrosoft.com` (IT Administrator, Active) presses Continue to portal -> one Sign-in Logs row (Outcome Granted, Reason "Active access") -> HomeScreen "Welcome back, <Full Name>" with an IT Administrator pill (SCN-LOGIN-GRANTED). |
| Allowed changes | Screen1.pa.yaml: conS1LoginCard contents and height, header nav handlers (btnS1NavKb/btnS1NavStatus/btnS1NavContact OnSelect), removal of username/password/remember/forgot/error controls, the redundant "or"/SSO pair, and context vars `locError`/`locSubmitted`. App.pa.yaml: App.Formulas + explicit `StartScreen: =Screen1`. _EditorState.pa.yaml: ScreensOrder. Seven new screen files. |
| Preserve | Screen1: `ScreenContainer1` (sole root, `LayoutOverflowY: =LayoutOverflow.Scroll`), `HeaderContainer1`, `conS1Brand` + children, `conS1Nav` geometry/appearance/text (`Visible: =Screen1.Width >= 760`, width 416), `MainContainer1` (960 breakpoint, min heights), `conS1LoginPane` (LayoutMinHeight 680, padding), `conS1Hero` and all children, `FooterContainer1` + `txtS1Copyright`/`txtS1FooterLinks`, palette literals, unversioned creation keywords. Existing `Theme: =PowerAppsTheme`. Data source schemas unchanged. |
| Affected dependencies | Sign-in routine (Screen1, AccessDeniedScreen) produces `gblPortalUser`/`gblDenyReason`/`gblLastSignIn` consumed by every new header, gated surfaces, HomeScreen, AccessDeniedScreen. `gblTicketPrefill` producers: header CTA/Home (blank), KnowledgeBaseScreen, MyDevicesScreen -> consumer NewTicketScreen. `gblFocusTicketNumber`: NewTicket/Home -> MyTickets. `gblKbFocusArticle`: NewTicket -> KnowledgeBase. IT Tickets written by NewTicket, AccessDenied, MyTickets (Close/Reopen) and observed by HomeScreen tiles/latest list and MyTickets. Full contracts: shared plan. |
| Assumptions | All 8 sources added and schema-verified (requirements). Bounds/delegation per shared plan "Data source classification". Security roles: every app user can read IT Portal Users, create/read own Sign-in Logs, create/read/write own IT Tickets. `Ticket Number` (server autonumber, unique, immutable) is the user-visible stable ticket ID used for selection and by-ID LookUp; the Patch result of a create is assumed to include it. Responsive breakpoints read the screen's own Width (Screen1 precedent). |
| Evidence | Compile success after coordinator application; static traces for every Action Contract below; Screen1 preservation diff (hero/header brand/nav geometry/footer/root); numeric layout budgets at 1366, 960/959, 760/759, 320. Runtime evaluation: NOT RUN until exercised. |

## Original Request Capability Inventory

| Requirement key | Original request clause | Capability family | Required outcome / scope | Required action(s) | Observer(s) | Scenario(s) |
|---|---|---|---|---|---|---|
| REQ-LOGIN-ID | Login screen verifies identity (approved Entra model) | App shell / security | Screen1 shows Microsoft name, email, photo; Continue looks up IT Portal Users by email and routes by Access Status | ACT-LOGIN-CONTINUE | Screen1 identity block; HomeScreen welcome; AccessDeniedScreen reason | SCN-LOGIN-GRANTED, SCN-LOGIN-NOTREG, SCN-LOGIN-DISABLED, SCN-LOGIN-LOCKED, SCN-LOGIN-LOGFAIL |
| REQ-LOGIN-AUDIT | Deployable, Dataverse-backed | Data lifecycle (create) | One Sign-in Logs row per attempt (Outcome, Reason, Attempted On, Email, Summary) | ACT-LOGIN-CONTINUE, ACT-DENIED-RETRY | Home access receipt line; AccessDenied attempt reference (both bound to `gblLastSignIn`) | SCN-LOGIN-GRANTED, SCN-LOGIN-NOTREG, SCN-DENIED-RETRY |
| REQ-LOGIN-LINKS | No placeholders on login header | Navigation / read | KB -> KnowledgeBaseScreen; System Status -> ServiceStatusScreen; Contact IT -> in-page primary contact panel (phone hidden when blank) | ACT-NAV-KB, ACT-NAV-STATUS, ACT-CONTACT-PANEL | KB/Status content; conS1ContactPanel | SCN-NAV-PUBLIC, SCN-CONTACT-PANEL |
| REQ-SUCCESS | Login success landing page | Analytics / dashboard read | HomeScreen welcome, role pill, department/job title, previous Granted sign-in, active announcements, 4 metric tiles, 5 quick actions, latest 5 tickets, service health strip | ACT-NAV-HOME, ACT-NAV-MYTICKETS, ACT-NAV-KB, ACT-NAV-STATUS, ACT-NAV-DEVICES, ACT-NAV-NEWTICKET, ACT-HOME-OPEN-TICKET | Home tiles, galleries | SCN-HOME-LOAD, SCN-HOME-EMPTY, SCN-HOME-OPEN-TICKET |
| REQ-FAILURE | Login failure page | Workflow + create | Reason-specific copy, attempt reference, support contact card, Try again, Request access (once per session, not for Locked), Back to login | ACT-DENIED-RETRY, ACT-DENIED-REQUEST, ACT-DENIED-BACK | AccessDenied reason/attempt/confirmation surfaces | SCN-DENIED-REQUEST, SCN-DENIED-LOCKED, SCN-DENIED-RETRY, SCN-DENIED-REQFAIL |
| REQ-TICKET-NEW | Raise a ticket | Data lifecycle (create) + validation | Validated form, optional device, live KB suggestions, server Ticket Number receipt, prefill | ACT-TICKET-SUBMIT, ACT-TICKET-RESET, ACT-TICKET-VIEWMINE, ACT-TICKET-OPEN-ARTICLE | NewTicket receipt; MyTickets list; Home tiles | SCN-TICKET-CREATE, SCN-TICKET-INVALID, SCN-TICKET-PREFILL, SCN-TICKET-RESET, SCN-TICKET-SUGGEST |
| REQ-TICKET-MINE | My requests | Exploration + workflow | Tabs, search, newest-first list with pills, detail pane, Close (Resolved->Closed) and Reopen (Resolved->New) | ACT-MYT-FILTER, ACT-MYT-SELECT, ACT-TICKET-CLOSE, ACT-TICKET-REOPEN | MyTickets list + detail + receipt; Home open tile | SCN-MYTICKETS-FILTER, SCN-MYTICKETS-EMPTY, SCN-TICKET-CLOSE, SCN-TICKET-REOPEN, SCN-TICKET-COMPOUND, SCN-TICKET-STALE |
| REQ-KB | Knowledge base | Exploration / read | Search (title/summary), category chips incl. All, published only, reading pane, Still need help? -> prefilled NewTicket | ACT-KB-FILTER, ACT-KB-SELECT, ACT-KB-RAISE | KB list + reading pane | SCN-KB-SEARCH, SCN-KB-EMPTY, SCN-KB-RAISE |
| REQ-STATUS | System status | Read / dashboard | Overall banner, services by Sort Order with state pill/message/updated, active announcements | ACT-NAV-STATUS | Status banner, services gallery, announcements gallery | SCN-STATUS-LOAD |
| REQ-DEVICES | SharePoint showcase | Read | My asset cards (tag, type icon, model, serial, status pill, purchase date, warranty remaining bar, expired warning), Report a problem, empty state | ACT-DEVICE-REPORT | Device cards; NewTicket prefill | SCN-DEVICES-LOAD, SCN-DEVICES-EMPTY, SCN-TICKET-PREFILL |
| REQ-NAV | Website look across app | App shell | Shared header (current highlight, avatar/name, Sign out) + footer on every new screen; gated content | ACT-SIGNOUT, ACT-NAV-* | Headers, gated surfaces | SCN-SIGNOUT, SCN-NAV-GUARD |
| REQ-LOOK | Complex and beautiful | Presentation | Shared Visual Contract, loading/empty states, responsive 960/760, 44px targets, labels | N/A | All screens | SCN-RESPONSIVE, SCN-S1-PRESERVE |

## Requirement Coverage

| Requirement | Planned affordance | Fidelity |
|---|---|---|
| Microsoft identity on login | Screen1 identity block: `User().Image` photo, `User().FullName`, `User().Email` under "Signed in as" | Exact |
| Access check vs IT Portal Users | btnS1SignIn ("Continue to portal") runs shared sign-in routine | Exact |
| Sign-in audit | Sign-in Logs Patch per attempt, receipts on Home/AccessDenied | Exact |
| Header Knowledge Base / System Status | btnS1NavKb / btnS1NavStatus navigate | Exact |
| Contact IT | btnS1NavContact + in-card "Contact IT support" toggle conS1ContactPanel bound to `nfPrimaryContact` | Exact |
| Success landing page | HomeScreen | Exact |
| Previous sign-in | Latest Granted log excluding current | Exact |
| Announcements (SharePoint) | `nfActiveAnnouncements` on Home and Status | Exact; long bodies: Approximation (body region sized for ~4 wrapped lines; longer text truncated) |
| Metric tiles | Open tickets, Resolved (30 days), Services with issues, My devices | Resolved-30-days uses `'Modified On'` of Resolved/Closed tickets: Approximation (no resolved-date column) |
| Quick actions | 5 cards with Open buttons | Exact |
| Failure page | AccessDeniedScreen | Exact |
| Request access | IT Tickets create, once per session, not for Locked | Exact (session-scoped, per approved scope) |
| Raise ticket | NewTicketScreen form + receipt | Exact |
| Live KB suggestions | Category + title-keyword (>= 4 chars) match on published articles | Exact |
| My tickets search | `StartsWith` on Title or Ticket Number (delegable for unbounded source) | Approximation: prefix match, not substring |
| Close / Reopen | Separate buttons on detail pane gated on canonical Resolved | Exact |
| Knowledge base | KnowledgeBaseScreen | Exact (substring search valid while <= 500 published articles) |
| Service status | ServiceStatusScreen | Exact |
| My devices | MyDevicesScreen | Exact |
| Warranty progress bar | Nested GroupContainer track/fill bar (no undescribed control) | Exact |
| Website header/footer everywhere | Per-screen header/footer instances (shared contract) | Exact; Screen1 keeps its preserved one-tier header |
| Sign out | Clears portal session state, returns to Screen1 (Microsoft session remains) | Exact per approved feasibility |

## Required Record Fields

| Field key | Screen | Record surface | Required field | Source field | Presentation requirement |
|---|---|---|---|---|---|
| S1-ID-PHOTO | Screen1 | Identity block | Photo | `User().Image` | Image 48–56px, rounded if supported |
| S1-ID-NAME | Screen1 | Identity block | Name | `User().FullName` | Full text, wraps |
| S1-ID-EMAIL | Screen1 | Identity block | Email | `User().Email` | Full text, wraps (34+ chars at 320 wide) |
| S1-CONTACT | Screen1 | Contact panel | Channel, hours, phone, email | `nfPrimaryContact`.'Channel Name', 'Support Hours', Phone (hidden when blank), Email | Phone/email as ModernLink tel:/mailto: |
| HOME-WELCOME | HomeScreen | Banner | Full name, role, job title, department | `gblPortalUser`.'Full Name', 'Portal Role', 'Job Title', Department | "Welcome back, <Full Name>", role pill, "<Job Title> · <Department>" (blank-safe) |
| HOME-ACCESS | HomeScreen | Access receipt line | Outcome, time, email, reason; previous sign-in | `gblLastSignIn`.Outcome/'Attempted On'/Email/Reason; previous Granted log 'Attempted On' | "Access granted · <date-time>" + "Previous sign-in: <date-time>" or "This is your first sign-in" |
| HOME-ANN | HomeScreen, ServiceStatusScreen | Announcement row | Severity, title, body, publish date, pinned | `nfActiveAnnouncements` Severity.Value, Title, Body, PublishOn, IsPinned | Severity pill + accent; pinned marker; body wraps |
| HOME-TICKET-ROW | HomeScreen | Latest ticket row | Number, title, status, created | 'Ticket Number', Title, 'Ticket Status', 'Created On' | Title full (wrap 2 lines), status pill, View button |
| HOME-SVC-CHIP | HomeScreen | Health strip item | Service name, state | 'Service Name', 'Service State' | State-toned chip |
| DENY-ATTEMPT | AccessDeniedScreen | Attempt reference | Outcome, reason, time, email, reference | `gblLastSignIn`.Outcome, Reason, 'Attempted On', Email, 'Sign-in Log' (GUID text) | Labeled rows |
| DENY-CONTACT | AccessDeniedScreen | Support card | Channel, hours, phone (hidden when blank), email | `nfPrimaryContact` fields | Links for phone/email |
| DENY-RECEIPT | AccessDeniedScreen | Request confirmation | Ticket Number, Title, Category, Priority, Status, Requester email | `gblAccessRequestTicket` fields | Labeled rows |
| NEWT-RECEIPT | NewTicketScreen | Receipt | Ticket Number, Title, Category, Priority, Status, Description (incl. device line), Requester name + email, Created On | Patch result fields | Labeled rows; description wraps |
| NEWT-DEVICE | NewTicketScreen | Device option | Tag, model | `nfMyAssets` Title, Model | Selectable chip/row |
| NEWT-SUGGEST | NewTicketScreen | Suggested article | Title, summary | Knowledge Articles Title, Summary | Read button |
| MYT-ROW | MyTicketsScreen | List row | Number, title, status, priority, category, created | 'Ticket Number', Title, 'Ticket Status', Priority, Category, 'Created On' | Identity (number + title) and status visible at every width |
| MYT-DETAIL | MyTicketsScreen | Detail pane | Number, title, status, priority, category, description, resolution, created, modified, requester | all listed fields | Description/resolution wrap; "No resolution yet" when blank |
| KB-CARD | KnowledgeBaseScreen | Article row | Title, category, summary, updated | Title, Category, Summary, 'Modified On' | Summary wraps 2 lines |
| KB-READ | KnowledgeBaseScreen | Reading pane | Title, category, updated, content steps | Title, Category, 'Modified On', Content (split on newline) | Every step readable, numbered |
| STAT-SVC | ServiceStatusScreen | Service row | Name, state, message, updated | 'Service Name', 'Service State', 'Status Message', 'Modified On' | State pill; message wraps |
| DEV-CARD | MyDevicesScreen | Device card | Tag, type icon + label, model, serial, status, purchase date, warranty remaining/expired | Title, DeviceType.Value, Model, SerialNumber, AssetStatus.Value, PurchaseDate, WarrantyExpires | Progress bar + text; expired warning in Danger tone; blank dates handled |

## State-Driven Surface Visibility

| Surface key | Owner screen | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|---|
| SURF-GATE | HomeScreen, NewTicketScreen, MyTicketsScreen, MyDevicesScreen | Page content container / sign-in-required card | content: `!IsBlank(gblPortalUser)`; card: `IsBlank(gblPortalUser)` | Granted -> content; signed out -> card only |
| SURF-HDR-USER | All new screens | Header user area / Sign in button | user area: `!IsBlank(gblPortalUser)`; Sign in: `IsBlank(gblPortalUser)` | mutually exclusive |
| SURF-HDR-NAV | All new screens | Home, My Tickets, My Devices, New ticket buttons | `!IsBlank(gblPortalUser)` | hidden when not granted; KB/Status always visible |
| SURF-S1-CONTACT | Screen1 | conS1ContactPanel | local toggle true | shown after Contact IT; hidden after Close / second toggle |
| SURF-S1-ERROR | Screen1 | sign-in error text | local error text non-blank | shown after lookup/log failure; cleared at next attempt start |
| SURF-DENY-REQUEST | AccessDeniedScreen | Request access button | `gblDenyReason in ["NotRegistered","Disabled"]` (explicit comparisons); enabled only when `IsBlank(gblAccessRequestTicket)` | hidden for Locked/blank; disabled after a request |
| SURF-DENY-RECEIPT | AccessDeniedScreen | Request confirmation card | `!IsBlank(gblAccessRequestTicket)` | after successful request, for the rest of the session |
| SURF-NEWT-RECEIPT | NewTicketScreen | Receipt card vs form | receipt: local last-ticket non-blank; form: blank | receipt replaces form until Raise another / next visit |
| SURF-MYT-RECEIPT | MyTicketsScreen | Close/Reopen result banner | local last-transition record non-blank and its number = selected number | cleared on selection change or next mutation start |

## Action Contracts

| Requested action | Preconditions | Entry point | Owner screen | Control and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|---|---|
| ACT-LOGIN-CONTINUE | Not busy | "Continue to portal" | Screen1 | btnS1SignIn.OnSelect | IT Portal Users by Email (unique); Sign-in Logs new row ('Sign-in Log' GUID) | Shared sign-in routine; Granted -> HomeScreen; Denied -> AccessDeniedScreen; failure -> stay + error | Sign-in Logs: Summary, Email, Outcome, Reason, 'Attempted On'; state gblLastSignIn, gblPortalUser, gblDenyReason | Feedback: Receipt - `gblLastSignIn` Outcome, Reason, 'Attempted On', Email rendered on Home access line / AccessDenied attempt reference | Home HOME-ACCESS; AccessDenied DENY-ATTEMPT; Home previous-sign-in query on Sign-in Logs |
| ACT-NAV-KB | none | btnS1NavKb; header nav 3; Home quick action | Screen1, all new | OnSelect | N/A | `Navigate(KnowledgeBaseScreen, ...)` | N/A | N/A | KB visible |
| ACT-NAV-STATUS | none | btnS1NavStatus; header nav 4; Home quick action / health strip "View status" | Screen1, all new | OnSelect | N/A | `Navigate(ServiceStatusScreen, ...)` | N/A | N/A | Status visible |
| ACT-NAV-HOME / ACT-NAV-MYTICKETS / ACT-NAV-DEVICES | gblPortalUser non-blank | header nav 1/2/5; Home quick actions | all new | OnSelect | N/A | Navigate per shared table | N/A | N/A | destination visible, current-page highlight |
| ACT-NAV-NEWTICKET | gblPortalUser non-blank | header CTA; Home quick action; empty-state buttons | all new | OnSelect | N/A | `Set(gblTicketPrefill, Blank())` then Navigate(NewTicketScreen) | N/A | N/A | blank form with Priority Medium |
| ACT-CONTACT-PANEL | none | btnS1NavContact (>= 760) or in-card "Contact IT support" | Screen1 | OnSelect | Support Contacts via `nfPrimaryContact` | Toggle panel visibility | N/A | N/A | conS1ContactPanel fields |
| ACT-SIGNOUT | gblPortalUser non-blank | header "Sign out" | all new | OnSelect (exact shared handler) | N/A | Clears shared session state, Navigate(Screen1) | state only | N/A | Screen1 visible; gated surfaces show sign-in card if revisited |
| ACT-HOME-OPEN-TICKET | row exists | latest-ticket "View" | HomeScreen | row button OnSelect | IT Tickets 'Ticket Number' | `Set(gblFocusTicketNumber, ThisItem.'Ticket Number')`, Navigate(MyTicketsScreen) | N/A | N/A | MyTickets detail shows that number |
| ACT-DENIED-RETRY | gblDenyReason non-blank; not busy | "Try again" | AccessDeniedScreen | button OnSelect | as ACT-LOGIN-CONTINUE (Refresh IT Portal Users first) | Granted -> HomeScreen; still denied -> stay, reason/attempt re-render | same as ACT-LOGIN-CONTINUE | Feedback: Receipt - attempt reference shows the new log's 'Attempted On', Outcome, Reason (plus "Checked again" note) | DENY-ATTEMPT bound to gblLastSignIn |
| ACT-DENIED-REQUEST | gblDenyReason = "NotRegistered" or "Disabled"; IsBlank(gblAccessRequestTicket); not busy | "Request access" | AccessDeniedScreen | button OnSelect | IT Tickets new row ('Ticket Number' returned) | Create ticket; set gblAccessRequestTicket to result; on error message, no state change | Title = "Portal access request for " & User().Email; Category 'IT Category'.'Accounts & Access'; Priority 'Priority (IT Tickets)'.Medium; 'Ticket Status' New; 'Requester Email' User().Email; 'Requester Name' User().FullName; Description (reason + attempt time) | Feedback: Receipt - Ticket Number, Title, Category, Priority, Status, Requester Email, Description shown in confirmation card | DENY-RECEIPT bound to gblAccessRequestTicket; button disabled "Access requested" |
| ACT-DENIED-BACK | none | "Back to login" | AccessDeniedScreen | button OnSelect | N/A | Exact Sign out handler | state only | N/A | Screen1 |
| ACT-TICKET-SUBMIT | gblPortalUser non-blank; not submitting | "Submit ticket" | NewTicketScreen | button OnSelect | IT Tickets new row; stable ID 'Ticket Number' from Patch result | If invalid: set attempted flag, show messages, no write. If valid: Patch create; on success capture result, show receipt (form hidden); on error show message, keep inputs | Title (Trim), Category, Priority, Description (Trim + optional device line), 'Ticket Status' New, 'Requester Email' nfMyEmail, 'Requester Name' Coalesce(gblPortalUser.'Full Name', User().FullName) | Feedback: Receipt - NEWT-RECEIPT all written fields + Ticket Number + Created On | Receipt; MyTickets Open tab and Home tiles read IT Tickets (same live source, no sync step) |
| ACT-TICKET-RESET | any | "Raise another" (receipt) / "Clear form" (form) | NewTicketScreen | button OnSelect | N/A | Clear receipt, reset inputs (Title "", Category blank, Priority Medium, Description "", device none, attempted false), `Set(gblTicketPrefill, Blank())` | none (no source write) | N/A | blank form visible |
| ACT-TICKET-VIEWMINE | receipt visible | "View my tickets" | NewTicketScreen | button OnSelect | receipt 'Ticket Number' | `Set(gblFocusTicketNumber, <receipt>.'Ticket Number')`; Navigate(MyTicketsScreen) | N/A | N/A (destination focus for SUBMIT receipt) | MyTickets selects same number |
| ACT-TICKET-OPEN-ARTICLE | suggestion visible | suggestion "Read" | NewTicketScreen | row button OnSelect | Knowledge Articles record | `Set(gblKbFocusArticle, ThisItem)`; Navigate(KnowledgeBaseScreen) | N/A | N/A | KB reading pane shows it |
| ACT-MYT-FILTER | gated | tab buttons Open / Resolved & Closed / All; search input; Clear search | MyTicketsScreen | OnSelect / input change | IT Tickets | List Items = delegable filter by requester + tab + search, newest first | N/A | N/A | MYT-ROW list, tab counts, empty states |
| ACT-MYT-SELECT | row visible | row "View" | MyTicketsScreen | row button OnSelect | 'Ticket Number' | local selected number := ThisItem.'Ticket Number'; clear transition receipt; phone shows detail | N/A | N/A | MYT-DETAIL via LookUp by number |
| ACT-TICKET-CLOSE | selected ticket canonical status = Resolved; not busy | "Close ticket" on detail | MyTicketsScreen | button OnSelect | IT Tickets LookUp('Ticket Number' = selected) | Re-read canonical status; if Resolved -> Patch 'Ticket Status' Closed; else reject with message, no write | 'Ticket Status' Resolved -> Closed | Feedback: Receipt - number, title, operation "Closed", old status Resolved, new status from Patch result | Detail pill, list pill, tab membership (Resolved & Closed) |
| ACT-TICKET-REOPEN | selected ticket canonical status = Resolved; not busy | "Reopen ticket" on detail | MyTicketsScreen | button OnSelect | same | Re-read; if Resolved -> Patch 'Ticket Status' New; set tab "Open"; else reject | 'Ticket Status' Resolved -> New | Feedback: Receipt - number, title, operation "Reopened", old Resolved, new status from Patch result | Detail/list pills; Open tab; Home open-ticket tile |
| ACT-KB-FILTER | none | search input, category chips (All + 8), Clear filters | KnowledgeBaseScreen | input/OnSelect | Knowledge Articles | Items = published, category, search (title/summary) | N/A | N/A | KB-CARD list, active filter text, empty state |
| ACT-KB-SELECT | row visible | row "Read" | KnowledgeBaseScreen | row button OnSelect | Knowledge Articles record | local selected article := ThisItem | N/A | N/A | KB-READ |
| ACT-KB-RAISE | article selected (or category chip) | "Still need help? Raise a ticket" | KnowledgeBaseScreen | button OnSelect | article Category | granted: KB prefill record + Navigate(NewTicketScreen); not granted: Navigate(Screen1) | N/A | N/A | NewTicket category prefilled |
| ACT-DEVICE-REPORT | gated, card visible | "Report a problem" | MyDevicesScreen | card button OnSelect | asset Title (tag) | Devices prefill record + Navigate(NewTicketScreen) | N/A | N/A | NewTicket Hardware + device selected |

## Mutation Lifecycle Evidence

| Action | Receipt binding | Canonical source and observer | Requested destination and observer | Stable ID continuity | Synchronization when sources differ | Destination focus |
|---|---|---|---|---|---|---|
| ACT-LOGIN-CONTINUE | Feedback: Receipt - Patch result captured in `gblLastSignIn` before navigation | Sign-in Logs; Home previous-sign-in query excludes `gblLastSignIn.'Sign-in Log'` | HomeScreen access line or AccessDenied attempt reference | 'Sign-in Log' GUID of the Patch result | N/A - receipt reads captured result | N/A |
| ACT-DENIED-RETRY | Feedback: Receipt - same capture | same | AccessDeniedScreen attempt reference (re-rendered) or HomeScreen | new 'Sign-in Log' GUID | N/A | N/A |
| ACT-DENIED-REQUEST | Feedback: Receipt - Patch result in `gblAccessRequestTicket` | IT Tickets | AccessDeniedScreen confirmation card | 'Ticket Number' of result | N/A | N/A |
| ACT-TICKET-SUBMIT | Feedback: Receipt - Patch result in local last-ticket state, captured before resetting inputs | IT Tickets | MyTicketsScreen list/detail via "View my tickets" | 'Ticket Number' -> `gblFocusTicketNumber` -> MyTickets selected number | N/A - same live source | MyTickets selects by number (tab All, search cleared) |
| ACT-TICKET-CLOSE | Feedback: Receipt - Patch result + old status captured in local transition state | IT Tickets LookUp by 'Ticket Number' | MyTickets detail + list | selected 'Ticket Number' throughout | N/A - same live source | selection retained |
| ACT-TICKET-REOPEN | same | same | MyTickets detail + list (tab switched to Open) | same | N/A | selection retained, tab Open |

## Mutation Field Ledger

| Action | Field | Classification | Canonical pre-state or input | Write or preservation mechanism | Receipt/proof binding | Post-state observer |
|---|---|---|---|---|---|---|
| ACT-LOGIN-CONTINUE / ACT-DENIED-RETRY | Summary (text) | Changed | decision + User().Email | create | not shown separately (derived from Outcome + Email) | Sign-in Logs row |
| same | Email | Changed | User().Email | create | receipt line email | Home previous-sign-in filter |
| same | Outcome (choice) | Changed | decision | create | receipt Outcome pill/text | same |
| same | Reason | Changed | decision reason text | create | receipt reason | — |
| same | Attempted On | Changed | Now() | create | receipt time | previous-sign-in sort |
| ACT-DENIED-REQUEST | Title, Category, Priority, Ticket Status, Requester Email, Requester Name, Description | Changed | fixed values / User() / gblDenyReason + gblLastSignIn | create | DENY-RECEIPT rows (Requester shown as email) | IT Tickets (visible in MyTickets after access is granted) |
| ACT-TICKET-SUBMIT | Title | Changed | title input (Trim) | create | receipt Title | MYT-ROW/MYT-DETAIL |
| same | Category | Changed | local selected category | create | receipt Category | MYT-ROW |
| same | Priority | Changed | local selected priority (default Medium) | create | receipt Priority | MYT-ROW pill |
| same | Description | Changed | description input (Trim) + device line when a device is selected | create | receipt Description (full) | MYT-DETAIL |
| same | Ticket Status | Changed | literal New | create | receipt Status pill | MYT-ROW; Home open tile |
| same | Requester Email / Requester Name | Changed | nfMyEmail / Coalesce(gblPortalUser.'Full Name', User().FullName) | create | receipt "Submitted by <name> (<email>)" | MyTickets requester filter |
| same | Ticket Number, Created On | Changed (server) | server autonumber / timestamp | returned by Patch | receipt Ticket Number, Created On | MyTickets |
| ACT-TICKET-CLOSE | Ticket Status | Changed | canonical LookUp by number = Resolved | partial Patch {'Ticket Status': Closed} | receipt old/new | detail/list pills |
| ACT-TICKET-REOPEN | Ticket Status | Changed | canonical = Resolved | partial Patch {'Ticket Status': New} | receipt old/new | detail/list pills, Open tab |
| ACT-TICKET-CLOSE / REOPEN | Title, Description, Category, Priority, Resolution, Requester Email/Name | Preserved | canonical record | omitted from partial Patch | detail pane re-reads by number | MYT-DETAIL |

## Functional Test Matrix

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-LOGIN-GRANTED | IT Portal Users row Email = signed-in email, Active, IT Administrator | Continue to portal (Screen1) | 1 Sign-in Logs row (Granted, "Active access", Attempted On now, Email); gblPortalUser = row; HomeScreen "Welcome back, <Full Name>", IT Administrator pill (Purple), access line "Access granted · <time>" | HomeScreen banner + access line | Button disabled while checking (no double log) |
| SCN-LOGIN-NOTREG | no row for email | Continue | 1 log (Denied, "No IT Portal Users record"); AccessDeniedScreen "You're not registered for the IT portal"; Request access visible | AccessDenied title + attempt reference | — |
| SCN-LOGIN-DISABLED | row with Disabled | Continue | log Denied "Access status Disabled"; "Your portal access is disabled"; Request access visible | AccessDenied | blank status -> treated as Disabled ("Access status not active") |
| SCN-LOGIN-LOCKED | row with Locked | Continue | log Denied "Access status Locked"; "Your account is locked"; Request access hidden | AccessDenied | — |
| SCN-LOGIN-LOGFAIL | Sign-in Logs write fails (e.g. offline) | Continue | no navigation; error text visible on card; gbl state unchanged | Screen1 error | next attempt clears error first |
| SCN-CONTACT-PANEL | primary contact Phone blank, Email set | Contact IT (header) / Contact IT support (card) | panel shows channel, hours, email link; phone row hidden; Close hides | conS1ContactPanel | no Is Primary=Yes -> first contact; no contacts -> "Support contact details are unavailable" |
| SCN-NAV-PUBLIC | not verified | btnS1NavKb / btnS1NavStatus | KnowledgeBaseScreen / ServiceStatusScreen with content; header shows Sign in, gated nav hidden | KB/Status | Still need help? shows "Sign in to raise a ticket" -> Screen1 |
| SCN-HOME-LOAD | user has tickets New, On Hold, Resolved (modified 10 days ago), Closed (modified 40 days ago); 1 Degraded service; 3 assets; announcements: 1 pinned active, 1 expired, 1 future | open HomeScreen | tiles Open 2, Resolved (30 days) 1, Services with issues 1, My devices 3; announcements only the active pinned one; latest tickets 4 newest first; health strip shows Degraded chip Warning | Home tiles/galleries | previous sign-in excludes the current log |
| SCN-HOME-EMPTY | new user, no tickets/assets, all services Operational, no active announcements, first sign-in | open HomeScreen | tiles 0/0/0/0; "No active announcements"; "You haven't raised any tickets yet" + New ticket; "All systems operational"; "This is your first sign-in" | Home empty states | — |
| SCN-HOME-OPEN-TICKET | latest list shows INC-000012 | View on that row | MyTicketsScreen with INC-000012 in detail, tab All | MyTickets detail | gblFocusTicketNumber cleared after apply |
| SCN-SIGNOUT | granted, on MyTicketsScreen | Sign out | all shared session state blank; Screen1 shown; Continue required again (new log) | Screen1 | revisiting a gated screen shows sign-in-required card |
| SCN-NAV-GUARD | gblPortalUser blank | reach Home/NewTicket/MyTickets/MyDevices | sign-in-required card only, Go to sign-in -> Screen1 | gated card | — |
| SCN-DENIED-REQUEST | NotRegistered | Request access | IT Tickets row ("Portal access request for <email>", Accounts & Access, Medium, New, requester); confirmation card shows INC number + fields; button disabled "Access requested" | DENY-RECEIPT | after Try again (still denied) button stays disabled for the session |
| SCN-DENIED-REQFAIL | create fails | Request access | error message; no confirmation; button enabled | AccessDenied | — |
| SCN-DENIED-LOCKED | Locked | view page | Request access hidden; text instructs contacting the service desk; contact card visible | AccessDenied | — |
| SCN-DENIED-RETRY | Disabled, admin then sets Active | Try again | new Granted log; HomeScreen | Home access line | still denied -> new Denied log, attempt time updates, page stays |
| SCN-TICKET-CREATE | granted; device LT-0042 assigned | Title "Laptop won't connect to VPN", Network & Wi-Fi, High, description, device LT-0042, Submit | IT Tickets row with all fields, status New, description ends "Related device: LT-0042 (<model>, S/N <serial>)"; receipt shows server Ticket Number and every field; form hidden | NewTicket receipt; MyTickets Open tab top row | submit failure -> message, inputs kept, no receipt |
| SCN-TICKET-INVALID | blank form | Title "VPN", no category, blank description, Submit | no write; three visible messages (title 5–200 chars, choose category, describe problem) | NewTicket validation | correcting inputs clears messages declaratively; 5 chars accepted; > 200 rejected |
| SCN-TICKET-PREFILL | — | (a) MyDevices Report a problem on LT-0042; (b) KB Still need help? on a Printing article; (c) header New ticket | (a) Hardware + LT-0042 selected, "Prefilled from My Devices"; (b) Printing, no device; (c) blank, Priority Medium | NewTicket inputs | prefill AssetTag not in nfMyAssets -> no device selected |
| SCN-TICKET-RESET | receipt visible | Raise another | receipt hidden; form blank; no source change | NewTicket | Clear form on the form does the same |
| SCN-TICKET-SUGGEST | published Printing articles "Printer offline", "Clear a paper jam"; unpublished Printing "Old driver"; Software "Install Teams" | Category Printing, Title "printer jam in tray 2" | suggestions show both published Printing articles only; Read opens KB with that article | suggestions list | category blank -> "Choose a category to see suggestions" |
| SCN-MYTICKETS-FILTER | INC-1 New, INC-2 In Progress, INC-3 Resolved, INC-4 Closed | tabs; search "INC-000003"; Clear search | Open: 1,2; Resolved & Closed: 3,4; All: 4 rows newest first; search -> only INC-3 (in its tab/All); clear restores | MyTickets list + tab counts | — |
| SCN-MYTICKETS-EMPTY | no tickets / no match | view / search "zzz" | "No tickets in this view" + New ticket; "No tickets match 'zzz'" + Clear search | empty states | — |
| SCN-TICKET-CLOSE | INC-3 Resolved selected | Close ticket | 'Ticket Status' Closed; receipt "INC-000003 · Resolved -> Closed"; list pill Closed; Close/Reopen hidden | detail/list/receipt | — |
| SCN-TICKET-REOPEN | INC-5 Resolved selected | Reopen ticket | status New; receipt "Resolved -> New"; tab Open shows INC-5; Home open tile +1 | detail/list/receipt | — |
| SCN-TICKET-COMPOUND | INC-5 Resolved | Reopen, then try Close on same record | Reopen writes New; Close unavailable (canonical New); after service desk sets Resolved again and screen re-reads, Close writes Closed with old value Resolved read at mutation time | detail + receipt | — |
| SCN-TICKET-STALE | INC-6 shown Resolved, agent changed it to In Progress | Close (or Reopen) | handler re-reads canonical In Progress, rejects with "This ticket is no longer Resolved", no write | message, detail re-read | — |
| SCN-KB-SEARCH | published: "Connect to VPN" (Network & Wi-Fi), "VPN token reset" (Accounts & Access), "Printer offline" (Printing); unpublished "VPN legacy" | search "vpn"; then chip Network & Wi-Fi; Clear filters | "vpn": 2 published VPN articles; + chip: only "Connect to VPN"; clear: all published | KB list + active filter text | — |
| SCN-KB-EMPTY | — | search "zzz" | "No articles match" + Clear filters | KB empty state | — |
| SCN-KB-RAISE | granted, "Printer offline" selected | Still need help? | NewTicket with Printing selected | NewTicket | not granted -> Screen1 |
| SCN-STATUS-LOAD | 6 services (1 Degraded, 1 Under Maintenance), active announcements | open ServiceStatusScreen | banner "2 services with issues" (Warning); rows by Sort Order with pills, message, updated; active announcements | Status | all Operational -> "All systems operational" (Success); any Major Outage -> Danger banner |
| SCN-DEVICES-LOAD | 3 assets for me (laptop warranty 14 months left, monitor expired, phone no warranty date), 1 asset for another user | open MyDevicesScreen | 3 cards; bar ~proportional remaining; monitor "Warranty expired <date>" Danger; phone "No warranty date"; other user's asset absent | Device cards | blank PurchaseDate -> text only, no bar |
| SCN-DEVICES-EMPTY | none assigned | open | "No devices are assigned to you" + New ticket | empty card | — |
| SCN-RESPONSIVE | widths 1366, 959, 759, 320 | view each screen | header/nav reachable (icon-only < 960), panes stack < 960, all primary actions reachable via root scroll, no horizontal clipping | layout evidence | Screen1 branches unchanged |
| SCN-S1-PRESERVE | — | diff Screen1 | hero, brand, nav geometry/labels, footer, root, MainContainer1 bindings unchanged | YAML diff | — |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
|---|---|---|
| NewTicket title input | "Title" + caption "5–200 characters" with live count | title field group (label, input, validation) |
| NewTicket category chips | "Category" | category field group |
| NewTicket priority chips | "Priority" | priority field group |
| NewTicket description input | "Description" | description field group |
| NewTicket related device picker (optional) | "Related device (optional)" | device field group |
| MyTickets search input | "Search tickets" | toolbar search group |
| KB search input | "Search articles" | toolbar search group |

## Layout Budget Contracts

| Screen / container | Applied policies | Instance-specific measurements | Protected controls |
|---|---|---|---|
| Screen1 conS1LoginCard | LongestLabelFit, TouchTarget44, ContrastPairs | card <= 616 tall in every state (pane min 680 - padding 64); width `Min(420, Parent.Width - 32)` preserved; email up to 40 chars wraps at 320 | btnS1SignIn, contact panel links |
| Shared header (each new screen) | HorizontalReflow, TouchTarget44, LongestLabelFit, ContrastPairs | top 64 + nav 52; >= 960 text nav sum <= 960; < 960 icon-only 316 <= 320 | Sign out, Sign in, nav buttons |
| Two-pane screens (MyTickets, KB) | HorizontalReflow, GalleryRows, ScrollableRoot | >= 960 side-by-side; < 960 list -> detail replace with Back to list | Close/Reopen, Still need help? |
| Home tiles / quick actions | HorizontalReflow, LongestLabelFit | 4 tiles: 4-up >= 960, 2-up >= 480, 1-up below; 5 quick-action cards wrap | quick-action buttons |
| NewTicket form | FieldGroups, TouchTarget44 | 8 category chips (longest "Accounts & Access", "Network & Wi-Fi"); 4 priority chips; device list <= 20; form/suggestions side-by-side >= 960 | Submit, receipt fields |
| Galleries | GalleryRows | bounded heights; tickets unbounded (scroll + paging); assets <= 20; services <= 50; announcements <= 100; articles <= 500 | row action buttons |

## Viewport Containment Contracts

| Screen | Root control | Layout variant | Width binding | Height binding | Overflow policy |
|---|---|---|---|---|---|
| Screen1 (preserved) | ScreenContainer1 | AutoLayout | `ScreenContainer1.Width: =Parent.Width` | `ScreenContainer1.Height: =Parent.Height` | vertical scroll (preserved) |
| HomeScreen | conHomeRoot | AutoLayout | `conHomeRoot.Width: =Parent.Width` | `conHomeRoot.Height: =Parent.Height` | vertical scroll |
| AccessDeniedScreen | conDenyRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |
| NewTicketScreen | conNewTRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |
| MyTicketsScreen | conMyTRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |
| KnowledgeBaseScreen | conKbRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |
| ServiceStatusScreen | conStatRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |
| MyDevicesScreen | conDevRoot | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll |

## Working Directory

/home/user/it-dept-app

## Discovery Summary

- Existing screens: Screen1 only
- Layout: AutoLayout root with one ManualLayout hero (conS1Hero)
- Data sources: IT Portal Users, Sign-in Logs, IT Tickets, Knowledge Articles, IT Services, Support Contacts (Dataverse); IT Announcements, IT Hardware Assets (SharePoint) — added and schema-verified by coordinator
- Controls: selected types GroupContainer, ModernText, ModernButton, ModernTextInput, ModernIcon, ModernLink, Image (described by coordinator this session) and Gallery (listed; builders describe). Not selected: ModernBadge, ModernAvatar, ModernTabList, ModernProgressBar, ModernDropdown, ModernMetricCard, ModernCard, ModernCombobox, ModernRadio, ModernSpinner, ModernPersona (see briefs' Control Decisions)

## Dispatch

| Action | Screen | Target File | YAML Key | Name Prefix | Screen Brief |
|---|---|---|---|---|---|
| Modify | Screen1 | `/home/user/it-dept-app/Screen1.pa.yaml` | Screen1 | S1 | `/home/user/it-dept-app/Screen1.screen-plan.md` |
| Create | HomeScreen | `/home/user/it-dept-app/HomeScreen.pa.yaml` | HomeScreen | Home | `/home/user/it-dept-app/HomeScreen.screen-plan.md` |
| Create | AccessDeniedScreen | `/home/user/it-dept-app/AccessDeniedScreen.pa.yaml` | AccessDeniedScreen | Deny | `/home/user/it-dept-app/AccessDeniedScreen.screen-plan.md` |
| Create | NewTicketScreen | `/home/user/it-dept-app/NewTicketScreen.pa.yaml` | NewTicketScreen | NewT | `/home/user/it-dept-app/NewTicketScreen.screen-plan.md` |
| Create | MyTicketsScreen | `/home/user/it-dept-app/MyTicketsScreen.pa.yaml` | MyTicketsScreen | MyT | `/home/user/it-dept-app/MyTicketsScreen.screen-plan.md` |
| Create | KnowledgeBaseScreen | `/home/user/it-dept-app/KnowledgeBaseScreen.pa.yaml` | KnowledgeBaseScreen | Kb | `/home/user/it-dept-app/KnowledgeBaseScreen.screen-plan.md` |
| Create | ServiceStatusScreen | `/home/user/it-dept-app/ServiceStatusScreen.pa.yaml` | ServiceStatusScreen | Stat | `/home/user/it-dept-app/ServiceStatusScreen.screen-plan.md` |
| Create | MyDevicesScreen | `/home/user/it-dept-app/MyDevicesScreen.pa.yaml` | MyDevicesScreen | Dev | `/home/user/it-dept-app/MyDevicesScreen.screen-plan.md` |

## App Changes

### Before builders

Replace `/home/user/it-dept-app/App.pa.yaml` with exactly (preserves `Theme`, adds named formulas and explicit StartScreen):

```yaml
App:
  Properties:
    Formulas: |-
      =nfColorNavy = RGBA(15, 23, 42, 1);
      nfColorNavy2 = RGBA(30, 41, 59, 1);
      nfColorSky = RGBA(2, 132, 199, 1);
      nfColorSkyLight = RGBA(56, 189, 248, 1);
      nfColorPage = RGBA(241, 245, 249, 1);
      nfColorSurface = RGBA(255, 255, 255, 1);
      nfColorBorder = RGBA(226, 232, 240, 1);
      nfColorText = RGBA(15, 23, 42, 1);
      nfColorMuted = RGBA(71, 85, 105, 1);
      nfColorNavText = RGBA(226, 232, 240, 1);
      nfColorFooterText = RGBA(148, 163, 184, 1);
      nfColorSuccessFg = RGBA(21, 128, 61, 1);
      nfColorSuccessBg = RGBA(220, 252, 231, 1);
      nfColorWarningFg = RGBA(180, 83, 9, 1);
      nfColorWarningBg = RGBA(254, 243, 199, 1);
      nfColorDangerFg = RGBA(185, 28, 28, 1);
      nfColorDangerBg = RGBA(254, 226, 226, 1);
      nfColorInfoFg = RGBA(3, 105, 161, 1);
      nfColorInfoBg = RGBA(224, 242, 254, 1);
      nfColorNeutralFg = RGBA(71, 85, 105, 1);
      nfColorNeutralBg = RGBA(241, 245, 249, 1);
      nfColorPurpleFg = RGBA(109, 40, 217, 1);
      nfColorPurpleBg = RGBA(237, 233, 254, 1);
      nfMyEmail = User().Email;
      nfPrimaryContact = With(
          {primaryContact: LookUp('Support Contacts', 'Is Primary' = 'Is Primary (Support Contacts)'.Yes)},
          If(IsBlank(primaryContact), First('Support Contacts'), primaryContact)
      );
      nfActiveAnnouncements = Sort(
          Filter('IT Announcements', PublishOn <= Today() && (IsBlank(ExpiresOn) || ExpiresOn >= Today())),
          If(IsPinned, 100000, 0) + DateDiff(Date(2000, 1, 1), PublishOn, TimeUnit.Days),
          SortOrder.Descending
      );
      nfServicesWithIssues = Filter('IT Services', 'Service State' <> 'Service State (IT Services)'.Operational);
      nfMyAssets = Filter('IT Hardware Assets', AssignedToEmail = nfMyEmail);
    StartScreen: =Screen1
    Theme: =PowerAppsTheme
```

Notes: `nfActiveAnnouncements` sorts pinned first then newest PublishOn with one numeric key (no SharePoint internal column names; <= 100 rows so local evaluation is complete). If compile rejects any formula, the coordinator reports the exact diagnostic; builders depend on the names and types in the shared plan, not these bodies.

### After builders

None

## Editor State Changes

`/home/user/it-dept-app/_EditorState.pa.yaml` final content:

```yaml
EditorState:
  ScreensOrder:
    - Screen1
    - HomeScreen
    - AccessDeniedScreen
    - NewTicketScreen
    - MyTicketsScreen
    - KnowledgeBaseScreen
    - ServiceStatusScreen
    - MyDevicesScreen
```

ComponentDefinitionsOrder: None (no component definitions).
