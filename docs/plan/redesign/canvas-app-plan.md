# Canvas App Plan

## Mode

EDIT

## Requirements

Original request: "Works good, looks clunky. Please create proper HTML based screens, themes and modern controls and centered texts as much as required to polish the app."

Approved plan ("Midnight Aurora", maker: "Yes, go ahead with the redesign"): visual polish of all 8 existing screens - HtmlViewer gradient hero bands, refined theme tokens, ModernBadge/ModernAvatar replacing hand-built pills/avatars, centred emphasis text and a centred max-1200 content column. Zero behaviour change. Full per-screen table: `/home/user/it-dept-app/canvas-app-requirements.md` > Original Request.

## Change and Preservation Contract

| Field | Content |
|---|---|
| Requested delta | Plain, flat, left-heavy screens -> polished themed screens with HTML gradient hero bands, elevated cards (radius 16), ModernBadge/ModernAvatar and centred emphasis text. Acceptance: HomeScreen at 1366 px shows `conHomeContent` 1200 px wide and centred (83 px each side), a gradient HTML banner greeting "Good morning/afternoon/evening, {first name}" with the live open-ticket count, and each recent-ticket status as a coloured ModernBadge. |
| Allowed changes | Visual properties (Fill, Color, Size, FontWeight, Align, VerticalAlign, Radius*, DropShadow, Padding*, LayoutGap, LayoutMaxWidth, AlignInContainer, LayoutJustifyContent, Width/Height formulas needed for the new composition); `App.Formulas` palette values and new theme tokens (coordinator, Before builders); adding HtmlViewer, ModernBadge, ModernAvatar and plain wrapper GroupContainers; removing only the display-only controls they directly replace (plain hero/title/headline ModernText, hand-built pill texts/containers, user-photo Images and their frames, the two hero photo Images + shade containers on Login/Home) after moving any needed AccessibleLabel and updating every in-file reference; reparenting within the same screen. Coupled repairs: parent `Height` sum formulas that reference added/removed/resized children must be updated in the same edit. |
| Preserve | Every behaviour formula (OnSelect, OnVisible, OnChange, Items, filters, Patch/IfError flows, Navigate targets, Set/UpdateContext/ClearCollect/Reset/Refresh), every data binding and named formula, all globals/collections/context vars (see shared plan Named State), names of all interactive and data-bearing controls (inputs, buttons, galleries, links, value texts), creation keywords/variants of retained controls, gallery template-row `Width` bindings verbatim, breakpoints 480/760/960/1200, root scroll strategy and the existing inner scroll owner `conKbPane`, `_EditorState` order, `App.StartScreen`, `App.Theme`, AccessibleLabel/TabIndex on retained and new controls, zero compile errors/warnings, zero accessibility-checker and App Checker issues, no new delegation warnings. |
| Affected dependencies | In-file references to removed controls (e.g. `txtS1HeroEyebrow.X`, `txtDenyTitle.Height`, `conNewTPageHead.Height`, `conMyTTitleBlock.Height`, `conStatTitleBlock.Height`, `conDevTitleBlock.Height`, `conDevSummary.Height`) must be rewritten; gallery `.Selected`/`.TemplateWidth` consumers unchanged. Cross-screen: only the shared `App.Formulas` tokens (coordinator-owned). |
| Assumptions | HtmlViewer (classic, `Control: HtmlViewer`) renders inline CSS incl. linear/radial gradients, border-radius, box-shadow; no external fonts/scripts/images. ModernBadge and ModernAvatar are available (list_controls this session); builders run `describe_control` before use. HtmlViewer has no AccessibleLabel per catalog: its HTML text is rendered as readable DOM text; no essential action/feedback is HTML-only. No new data sources, connectors or mutations. Dataset bounds: shared plan > Named State. |
| Evidence | Compile 0 errors / 0 warnings; accessibility checker + App Checker 0 issues; Studio sync matches local; existing journeys (S-PRESERVE-*) trace to unchanged formulas; numeric layout evidence at 375 / 768 / 1366 and changed breakpoint boundaries. |

## Original Request Capability Inventory

| Requirement key | Original request clause | Capability family | Required outcome / scope | Required action(s) | Observer(s) | Scenario(s) |
| --------------- | ----------------------- | ----------------- | ------------------------ | ------------------ | ----------- | ----------- |
| R-HTML | "proper HTML based screens" | Static presentation | Every screen has an HtmlViewer gradient hero/banner with text bound to existing data; LoginScreen hero, AccessDenied status panel, ServiceStatus health banner and KB reader steps are HTML | N/A (presentation) | `htmS1Hero`, `htmHomeBanner`, `htmDenyStatus`, `htmNewTBanner`, `htmMyTBanner`, `htmKbHero` + `htmKbSteps`, `htmStatHealth`, `htmDevBanner` | S-VIS-HERO-LOGIN, S-VIS-HERO-HOME, S-VIS-HERO-DENY, S-VIS-HERO-STAT, S-VIS-HERO-KB, S-VIS-HERO-OTHER |
| R-THEME | "themes" | Static presentation | Midnight Aurora tokens in App.Formulas used by all screens; consistent card radius/shadow/page fill | N/A | `App.Formulas`, card `Radius*`/`DropShadow`, root `Fill` | S-VIS-THEME |
| R-MODERN | "modern controls" | Static presentation | Status/priority/state/category/role pills are ModernBadge; user avatars are ModernAvatar; no classic controls added except HtmlViewer | N/A | `bdg*`, `avt*` controls | S-VIS-BADGE, S-VIS-AVATAR |
| R-CENTER | "centered texts as much as required" | Static presentation | Hero headlines, KPI values, empty states, receipts, login heading, access-denied panel centred; content column centred max 1200 | N/A | content column widths; `Align` on listed texts | S-VIS-CENTER |
| R-POLISH | "polish the app" / "works good" | Preservation | All behaviour, bindings, accessibility and zero-diagnostic state preserved | A-SIGNIN, A-CONTACT, A-NAV, A-SIGNOUT, A-DENY-RETRY, A-DENY-REQUEST, A-DENY-BACK, A-NEWT-SUBMIT, A-NEWT-RESET, A-MYT-SELECT, A-MYT-CLOSE, A-MYT-REOPEN, A-KB-READ, A-KB-RAISE, A-STAT-REFRESH, A-DEV-REPORT | Existing receipts/observers listed per action | S-PRESERVE-SIGNIN-GRANT, S-PRESERVE-SIGNIN-DENY, S-PRESERVE-DENY-REQUEST, S-PRESERVE-NEWT, S-PRESERVE-MYT-CLOSE, S-PRESERVE-MYT-REOPEN, S-PRESERVE-MYT-COMPOUND, S-PRESERVE-KB, S-PRESERVE-STAT, S-PRESERVE-DEV, S-PRESERVE-DIAG |

## Requirement Coverage

| Requirement | Planned affordance | Fidelity |
| ----------- | ------------------ | -------- |
| HTML based screens | One HtmlViewer hero/banner per screen (gradient, glow, radius, shadow, inline CSS) bound to existing data; KB reader steps rendered as HTML numbered circles | Exact |
| Themes | Refined `nfColor*` values + new `nf*` tokens (colours, radii, sizes, CSS strings); cards radius 16 with Semilight/Regular shadows on slate page | Exact |
| Modern controls | ModernBadge for every hand-built pill (ticket status, priority, service state, severity, role, access/outcome, asset status, warranty, KB category); ModernAvatar for every user photo | Exact |
| Centred texts | Centred hero headlines/counts, Home KPI tiles, empty states, receipt heads, login card heading/subtitle, AccessDenied status panel; centred <= 1200 column on all screens (AccessDenied keeps 1000) | Exact |
| Type scale body 15 | Applied to new/changed text surfaces; existing 14-pt fixed/estimated-height body text may stay 14 | Approximation: bulk-resizing ~hundreds of fixed-height 14-pt controls would break proven text fit with no behavioural gain |
| Polish without breaking | All handlers/bindings preserved; Feedback: Preserve for every mutation | Exact |

## Required Record Fields

| Field key | Screen | Record surface | Required field | Source field | Presentation requirement |
| --------- | ------ | -------------- | -------------- | ------------ | ------------------------ |
| home/recent/status | HomeScreen | `galHomeTickets` row | Ticket status | `'Ticket Status'` (choice) | ModernBadge, text `Text(ThisItem.'Ticket Status')`, role per badge contract; ticket number/date meta, title and View button unchanged |
| home/health/state | HomeScreen | `galHomeHealth` chip | Service state | `'Service State'` | ModernBadge, text `If(IsBlank(ThisItem.'Service State'), "Unknown", Text(ThisItem.'Service State'))`; service name unchanged |
| home/ann/severity | HomeScreen | `galHomeAnn` row | Severity | `Severity.Value` | ModernBadge, text `ThisItem.Severity.Value`; pin icon, date, title, body unchanged |
| home/banner/role | HomeScreen | banner | Portal role | `gblPortalUser.'Portal Role'` | ModernBadge, text `Text(gblPortalUser.'Portal Role')` |
| myt/row/status, myt/row/priority | MyTicketsScreen | `galMyTList` row | Status, priority | `'Ticket Status'`, `Priority` | Two ModernBadges; number, title, category/opened caption, View button unchanged |
| myt/detail/status, myt/detail/priority | MyTicketsScreen | detail head | Status, priority | same, via existing `LookUp('IT Tickets', 'Ticket Number' = locMyTSelected && 'Requester Email' = nfMyEmail)` | Two ModernBadges using the existing LookUp expressions verbatim |
| newt/rcpt/status, newt/rcpt/priority | NewTicketScreen | receipt | Status, priority | `locLastTicket` | ModernBadges bound to `locLastTicket.'Ticket Status'` / `.Priority` |
| deny/rcpt/status, deny/rcpt/priority | AccessDeniedScreen | access-request receipt | Status, priority | `gblAccessRequestTicket` | ModernBadges |
| deny/attempt/outcome | AccessDeniedScreen | attempt card | Outcome | `gblLastSignIn.Outcome` | ModernBadge |
| stat/svc/state | ServiceStatusScreen | `galStatServices` row | Service state | `'Service State'` | ModernBadge with existing Switch text; name, message, updated unchanged |
| stat/ann/severity | ServiceStatusScreen | announcement row | Severity | `Severity.Value` | ModernBadge (if a hand-built severity pill exists there) |
| kb/row/category, kb/read/category | KnowledgeBaseScreen | `galKbArticles` row, reader meta | Category | `Category` | ModernBadge, text `If(IsBlank(...Category), "Uncategorized", Text(...Category))` |
| dev/card/status | MyDevicesScreen | `galDevGrid` card | Asset status | `AssetStatus.Value` | ModernBadge, text `Coalesce(ThisItem.AssetStatus.Value, "Unknown")` |
| dev/card/warranty | MyDevicesScreen | `galDevGrid` card | Warranty state | `WarrantyExpires`, `PurchaseDate` | New ModernBadge per badge contract; existing warranty bar/text/expired callout retained |

## State-Driven Surface Visibility

| Surface key | Owner screen | Surface control | State predicate | Visible and hidden states |
| ----------- | ------------ | --------------- | --------------- | ------------------------- |
| home-body | HomeScreen | `conHomeBody` (contains `htmHomeBanner`) | `=!IsBlank(gblPortalUser)` (preserved) | Signed in: banner visible; signed out: `conHomeGate` shown instead |
| newt-receipt | NewTicketScreen | `conNewTReceipt` | `=!IsBlank(locLastTicket)` (preserved) | After successful submit; hidden while form shown |
| myt-receipt | MyTicketsScreen | `conMyTReceipt` | `=!IsBlank(locMyTReceipt) && locMyTReceipt.Number = locMyTSelected` (preserved) | After close/reopen of the selected ticket; hidden on dismiss/selection change |
| deny-receipt | AccessDeniedScreen | `conDenyReceipt` | `=!IsBlank(gblAccessRequestTicket)` (preserved) | After access request; hidden before |
| kb-hero | KnowledgeBaseScreen | hero band (new wrapper around `conKbHero`) | `=KnowledgeBaseScreen.Width >= 960 || !locKbReading` (moved verbatim from `conKbHero.Visible`) | Wide or list mode visible; narrow reading mode hidden |

## Action Contracts

All actions are existing and unchanged; every mutation uses `Feedback: Preserve`. Builders prove the handler text is byte-identical before/after.

| Requested action | Preconditions | Entry point | Owner screen | Control and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
| ---------------- | ------------- | ----------- | ------------ | ----------------- | -------------------- | ---------------------------- | ------------------ | ----------------- | --------------------- |
| A-SIGNIN Sign in | `!locS1Busy` | "Continue to portal" | LoginScreen | `btnS1SignIn.OnSelect` (preserved) | `'IT Portal Users'` by `Email = User().Email`; new `'Sign-in Logs'` row | Granted -> `gblPortalUser` set, Navigate HomeScreen; denied -> `gblDenyReason`, Navigate AccessDeniedScreen; error -> `locS1SignInError` | `'Sign-in Logs'`: Summary, Email, Outcome, Reason, 'Attempted On' | Feedback: Preserve - `gblLastSignIn` = Patch result; static proof of the five writes in unchanged handler | `txtHomeAccess` (Home) / `conDenyAttempt` (Deny); `txtS1SignInError` |
| A-CONTACT Toggle contact | none | "Contact IT" / "Contact IT support" / "Close" | LoginScreen | `btnS1NavContact`, `btnS1ContactInline`, `btnS1ContactClose` OnSelect (preserved) | N/A | `locS1ShowContact` toggled; error cleared | N/A | N/A | `conS1ContactPanel.Visible`, `txtS1HelpNote.Visible` |
| A-NAV Navigate | per existing Visible rules | header nav, quick actions, View buttons | all | existing nav buttons OnSelect (preserved) | N/A | Navigate to existing targets; `gblTicketPrefill`/`gblFocusTicketNumber` sets preserved | N/A | N/A | Destination screen |
| A-SIGNOUT Sign out | signed in | "Sign out" | all gated headers | `btn<Prefix>SignOut.OnSelect` (preserved) | N/A | Globals blanked; Navigate LoginScreen | N/A | N/A | LoginScreen visible |
| A-DENY-RETRY Try again | `!IsBlank(gblDenyReason)`, not busy | "Try again" | AccessDeniedScreen | `btnDenyRetry.OnSelect` (preserved) | `'IT Portal Users'`; new `'Sign-in Logs'` row | Granted -> Home; still denied -> `locCheckedNote`; failure -> `locRetryError` | `'Sign-in Logs'` five fields | Feedback: Preserve - `gblLastSignIn`; `txtDenyCheckedNote`, `txtDenyRetryError` | `conDenyAttempt` fields; reason-aware `htmDenyStatus` reads `gblDenyReason` |
| A-DENY-REQUEST Request access | `IsBlank(gblAccessRequestTicket)` and reason NotRegistered/Disabled | "Request access" | AccessDeniedScreen | `btnDenyRequest.OnSelect` (preserved) | new `'IT Tickets'` row (`'Ticket Number'`) | `gblAccessRequestTicket` = created ticket | Title, Category, Priority, 'Ticket Status', 'Requester Email', 'Requester Name', Description | Feedback: Preserve - existing `conDenyReceipt` (number, title, status, priority, category, requester, description, next) | `conDenyReceipt` badges `bdgDenyRcptStatus`/`bdgDenyRcptPriority` bound to `gblAccessRequestTicket` |
| A-DENY-BACK Back to login | not busy | "Back to login" | AccessDeniedScreen | `btnDenyBack.OnSelect` (preserved) | N/A | Globals blanked; Navigate LoginScreen | N/A | N/A | LoginScreen |
| A-NEWT-SUBMIT Submit ticket | valid title (5-200), category, priority, description; signed in; not submitting | "Submit ticket" | NewTicketScreen | `btnNewTSubmit.OnSelect` (preserved) | new `'IT Tickets'` row | `locLastTicket` = created; Notify success; receipt shown | Title, Category, Priority, Description (+ device line), 'Ticket Status' = New, 'Requester Email', 'Requester Name' | Feedback: Preserve - existing `conNewTReceipt` fields (number, title, category, requester, email, status, priority, created, description) | `conNewTReceipt`; MyTickets list via `gblFocusTicketNumber` |
| A-NEWT-RESET Clear / Raise another | not submitting | "Clear form" / "Raise another" | NewTicketScreen | `btnNewTClear`, `btnNewTRaiseAnother` OnSelect (preserved) | N/A | Form state reset, prefill cleared | N/A | N/A | `conNewTCols` visible, inputs reset |
| A-MYT-SELECT View ticket | row visible | "View" | MyTicketsScreen | `btnMyTRowView.OnSelect` (preserved) | `colMyTickets` `'Ticket Number'` | `locMyTSelected`, `locMyTShowDetail` | N/A | N/A | `conMyTDetailBody` |
| A-MYT-CLOSE Close ticket (Resolved -> Closed) | selected ticket status = Resolved; not busy | "Close ticket" | MyTicketsScreen | `btnMyTClose.OnSelect` (preserved) | `'IT Tickets'` by `'Ticket Number' = locMyTSelected` | Status Resolved -> Closed; `colMyTickets` refreshed | 'Ticket Status' | Feedback: Preserve - `locMyTReceipt` {Number, Title, Operation, OldStatus, RequestedStatus, NewStatus} rendered by `conMyTReceipt` | `bdgMyTDetailStatus` (LookUp) + `bdgMyTRowStatus` (`colMyTickets`) |
| A-MYT-REOPEN Reopen ticket (Resolved -> New) | selected ticket status = Resolved; not busy | "Reopen ticket" | MyTicketsScreen | `btnMyTReopen.OnSelect` (preserved) | same | Status Resolved -> New; `locMyTTab` = "Open"; cache refreshed | 'Ticket Status' | Feedback: Preserve - same receipt record with Operation "Reopen ticket" | same observers |
| A-KB-READ Read article | article listed | "Read" (list) / NewTicket "Read" | KnowledgeBaseScreen | `btnKbArticleRead.OnSelect`; KB OnVisible focus hand-off (preserved) | `'Knowledge Articles'` record | `locKbArticle`, `locKbReading` | N/A | N/A | Reader: `txtKbReadTitle`, `bdgKbReadCategory`, `htmKbSteps` |
| A-KB-RAISE Raise ticket from KB | none (signed-out path goes to Login) | "Raise a ticket" | KnowledgeBaseScreen | `btnKbRaiseTicket.OnSelect` (preserved) | N/A | `gblTicketPrefill` {Category, AssetTag:"", Source:"Knowledge Base"}; Navigate NewTicket | N/A | N/A | NewTicket `conNewTPrefill` + selected category chip |
| A-STAT-REFRESH Refresh status | not refreshing | "Refresh" | ServiceStatusScreen | `btnStatRefresh.OnSelect` + OnVisible (preserved) | `'IT Services'`, `'IT Announcements'` | Refresh; `colAnnouncements` recollected; `locStatCheckedAt` | N/A | N/A | `txtStatBannerChecked` (native, preserved) and `htmStatHealth` gradient/state |
| A-DEV-REPORT Report a problem | device card visible | "Report a problem" | MyDevicesScreen | `btnDevReport.OnSelect` (preserved) | `colMyAssets` `Title` (asset tag) | `gblTicketPrefill` {Hardware, AssetTag, "My Devices"}; Navigate NewTicket | N/A | N/A | NewTicket linked device text |

## Mutation Lifecycle Evidence

| Action | Receipt binding | Canonical source and observer | Requested destination and observer | Stable ID continuity | Synchronization when sources differ | Destination focus |
| ------ | --------------- | ----------------------------- | ---------------------------------- | -------------------- | ----------------------------------- | ----------------- |
| A-SIGNIN | Feedback: Preserve - `Set(gblLastSignIn, logRecord)` and navigation (unchanged) | `'Sign-in Logs'`; `txtHomeAccess` / `conDenyAttempt` read `gblLastSignIn` | Home or AccessDenied | `gblLastSignIn.'Sign-in Log'` | N/A - global holds the Patch result | N/A - no new focus in Preserve mode |
| A-DENY-RETRY | Feedback: Preserve - `gblLastSignIn`, `locCheckedNote`, `locRetryError` | `'Sign-in Logs'`; `conDenyAttempt` | AccessDenied (same screen) or Home | `gblLastSignIn.'Sign-in Log'` | N/A | N/A |
| A-DENY-REQUEST | Feedback: Preserve - `conDenyReceipt` bound to `gblAccessRequestTicket` | `'IT Tickets'`; `conDenyReceipt` | same screen | `gblAccessRequestTicket.'Ticket Number'` | N/A - global holds Patch result | N/A |
| A-NEWT-SUBMIT | Feedback: Preserve - `conNewTReceipt` bound to `locLastTicket` + Notify | `'IT Tickets'`; `conNewTReceipt` | MyTickets via `btnNewTViewMine` (`gblFocusTicketNumber`) | `locLastTicket.'Ticket Number'` | MyTickets OnVisible `ClearCollect(colMyTickets, ...)` (preserved) | Existing `gblFocusTicketNumber` focus preserved |
| A-MYT-CLOSE / A-MYT-REOPEN | Feedback: Preserve - `conMyTReceipt` bound to `locMyTReceipt` | `'IT Tickets'`; detail badge via LookUp | `galMyTList` row badge via `colMyTickets` | `locMyTSelected` = `saved.'Ticket Number'` | `ClearCollect(colMyTickets, ...)` after Patch (preserved) | Existing selection preserved; reopen sets `locMyTTab` "Open" (preserved) |

## Mutation Field Ledger

| Action | Field | Classification | Canonical pre-state or input | Write or preservation mechanism | Receipt/proof binding | Post-state observer |
| ------ | ----- | -------------- | ---------------------------- | ------------------------------- | --------------------- | ------------------- |
| A-SIGNIN / A-DENY-RETRY | Summary, Email, Outcome, Reason, 'Attempted On' | Changed (create) | decision/reason computed in handler; `User().Email`; `Now()` | `Patch('Sign-in Logs', Defaults(...), {...})` unchanged | Static: unchanged handler text; `gblLastSignIn` | `txtHomeAccess`, `conDenyAttempt`, `bdgDenyOutcome` |
| A-DENY-REQUEST | Title, Category, Priority, 'Ticket Status', 'Requester Email', 'Requester Name', Description | Changed (create) | literals + `User()` + `gblDenyReason`/`gblLastSignIn` | unchanged Patch | `conDenyReceipt` existing fields + badges | same |
| A-NEWT-SUBMIT | Title, Category, Priority, Description, 'Ticket Status', 'Requester Email', 'Requester Name' | Changed (create) | `inpNewTTitle`, `locCategory`, `locPriority`, `inpNewTDesc`, `locDeviceTag` device lookup | unchanged Patch | `conNewTReceipt` existing fields + `bdgNewTRcptStatus`/`bdgNewTRcptPriority` | same |
| A-MYT-CLOSE | 'Ticket Status' | Changed (Resolved -> Closed) | `current.'Ticket Status'` after `Refresh` | `Patch('IT Tickets', current, {'Ticket Status': ...Closed})` unchanged | `txtMyTReceiptOld`/requested/saved texts | `bdgMyTDetailStatus`, `bdgMyTRowStatus` |
| A-MYT-REOPEN | 'Ticket Status' | Changed (Resolved -> New) | same | `Patch(... .New)` unchanged | same receipt | same |
| A-MYT-CLOSE / A-MYT-REOPEN | Title, Priority, Category, Description, Resolution, requester fields | Preserved | canonical record `current` | omitted from partial Patch | Static: Patch record lists only 'Ticket Status' | detail fields / `bdgMyTDetailPriority` |

## Functional Test Matrix

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
| -------- | ----- | ---- | ---- | ---------------- | ------------------------- |
| S-VIS-CENTER | Signed in, HomeScreen, width 1366 | Open Home | `conHomeContent.Width` = 1200, centred (83 px margins); KPI values/labels centred; empty states centred | `conHomeContent`, KPI text `Align` | At 375: column = 343 px wide, still centred, no horizontal overflow |
| S-VIS-HERO-HOME | `gblPortalUser.'Full Name'` = "Jordan Lee", 3 open tickets, local time 09:15 | Open Home | `htmHomeBanner` gradient shows "Good morning, Jordan" and "3 open tickets" (value read from `txtHomeTileOpenValue.Text`); role ModernBadge visible | `htmHomeBanner.HtmlText`, `bdgHomeRole` | 14:00 -> "Good afternoon"; 19:00 -> "Good evening"; 1 open ticket -> singular "1 open ticket"; name with `&` renders escaped |
| S-VIS-HERO-LOGIN | Not signed in | Open LoginScreen at 1366 and 375 | One HTML hero panel: eyebrow, large centred headline, body, 3 check-mark features (body/features may hide < 960); sign-in card heading/subtitle centred; ModernAvatar of User() | `htmS1Hero`, `avtS1User` | No overlap/clipping at 375; card buttons reachable |
| S-VIS-HERO-DENY | `gblDenyReason` = "Locked" / "NotRegistered" / "Disabled" / blank | Open AccessDenied | Centred HTML status panel shows the reason-specific title and explanation (same copy as the replaced texts) with a danger-toned illustration; blank reason -> neutral "No recent sign-in attempt" | `htmDenyStatus` | Locked warning callout `conDenyLocked` still visible only for Locked |
| S-VIS-HERO-STAT | (a) no issues (b) 1 Partial Outage (c) 1 Major Outage | Open ServiceStatus | `htmStatHealth` uses `nfCssHealthyBg` / `nfCssWarningBg` / `nfCssDangerBg` respectively; headline/detail copy identical to replaced texts; Refresh button and "Last checked" text remain native and work | `htmStatHealth`, `btnStatRefresh`, `txtStatBannerChecked` | Refresh failure -> danger caption text preserved |
| S-VIS-HERO-KB | KB list mode | Open KB; type in search | Gradient band behind the existing eyebrow/title/subtitle and search box; typing filters list as before | hero band, `inpKbSearch`, `galKbArticles` | Narrow reading mode hides band (`locKbReading`) |
| S-VIS-HERO-OTHER | Signed in | Open NewTicket, MyTickets, MyDevices | Each has an HTML gradient banner with the page headline and live context (NewTicket: requester/prefill; MyTickets: open/resolved/all counts from `colMyTickets`; MyDevices: device/in-repair/expired counts from `colMyAssets`) | `htmNewTBanner`, `htmMyTBanner`, `htmDevBanner` | 0 tickets / 0 devices -> counts show 0, empty states still centred |
| S-VIS-BADGE | Tickets in each status/priority, services in each state, assets in each status | Visit Home, MyTickets, NewTicket receipt, AccessDenied receipt, ServiceStatus, KB, MyDevices | Every former pill is a ModernBadge with identical text and role colour per badge contract | `bdg*` controls | Blank status -> neutral; "Degraded Performance" fits without clipping |
| S-VIS-AVATAR | Signed in | View any gated header and LoginScreen card | ModernAvatar shows photo or initials, same size/position, label "Profile photo of ..." | `avt*` | Signed out: header avatar hidden (Visible preserved) |
| S-VIS-THEME | App opened | Any screen | Page slate `nfColorPage`; cards radius 16 + Semilight/Regular shadow; headers indigo | root/card properties | N/A |
| S-PRESERVE-SIGNIN-GRANT | Active portal user | Continue to portal | Log row Granted, Navigate Home; `txtHomeAccess` shows "Access granted · ..." | `btnS1SignIn` handler text, Home | Lookup error -> `txtS1SignInError` visible |
| S-PRESERVE-SIGNIN-DENY | Locked user | Continue to portal | Log row Denied, Navigate AccessDenied; status panel "Your account is locked" | `htmDenyStatus`, `conDenyAttempt` | N/A |
| S-PRESERVE-DENY-REQUEST | NotRegistered, no request yet | Request access | Ticket created; `conDenyReceipt` with status badge New (info) and priority badge Medium (info); button shows "Access requested" disabled | `conDenyReceipt` | Patch error -> `txtDenyRequestError` |
| S-PRESERVE-NEWT | Valid form | Submit ticket | Receipt replaces form; status badge New, priority badge as chosen; centred receipt head; View my tickets focuses that number | `conNewTReceipt`, MyTickets | Invalid title -> field error + fix summary unchanged; no Patch |
| S-PRESERVE-MYT-CLOSE | Ticket INC-000123 Resolved, selected | Close ticket | Status Closed; receipt Operation "Close ticket", old Resolved, new Closed; detail + row badges Closed (neutral) | `conMyTReceipt`, `bdgMyTDetailStatus`, `bdgMyTRowStatus` | Ticket no longer Resolved -> `locMyTError` message, no write |
| S-PRESERVE-MYT-REOPEN | Ticket INC-000124 Resolved, selected | Reopen ticket | Status New; tab switches to Open; badges New (info) | same | same negative |
| S-PRESERVE-MYT-COMPOUND | INC-000125 Resolved, selected | Reopen, then try to close same ticket | After reopen status New, `conMyTActions` hidden (only Resolved shows actions), so Close is unavailable; badge New | `conMyTActions.Visible`, badges | N/A |
| S-PRESERVE-KB | Article with 3 content lines | Read; then Raise a ticket | Reader HTML shows 3 numbered circle steps in order with escaped text; Raise -> NewTicket prefilled with article category, Source "Knowledge Base" | `htmKbSteps`, NewTicket prefill banner | Empty content -> "No steps have been added to this article yet." |
| S-PRESERVE-STAT | Status screen | Refresh | Refresh flow unchanged; gradient recomputes from `nfServicesWithIssues` | `btnStatRefresh`, `htmStatHealth` | Failure caption preserved |
| S-PRESERVE-DEV | Device LT-0042 | Report a problem | NewTicket opens with Hardware + linked device LT-0042 | NewTicket | No devices -> centred empty state |
| S-PRESERVE-DIAG | All edits applied | Compile + run checkers | 0 errors, 0 warnings, 0 accessibility issues, 0 App Checker issues, no delegation warnings | coordinator compile | Any new warning blocks acceptance |

## Data Entry Label Contracts

| Required input | Persistent visible label | Shared field region |
| -------------- | ------------------------ | ------------------- |
| `inpNewTTitle` | `txtNewTTitleLabel` "Title" (preserved) | `conNewTTitleGroup` (preserved; may move under step 2 heading) |
| `inpNewTDesc` | `txtNewTDescLabel` "Description" (preserved) | `conNewTDescGroup` (preserved) |
| `inpMyTSearch` | `txtMyTSearchLabel` (preserved) | `conMyTSearchField` (preserved) |
| `inpKbSearch` | `txtKbSearchLabel` "Search articles" (preserved; white on hero gradient) | `conKbSearchGroup` (preserved) |

## Layout Budget Contracts

| Screen / container | Applied policies | Instance-specific measurements | Protected controls |
| ------------------ | ---------------- | ------------------------------ | ------------------ |
| LoginScreen `MainContainer1` / `conS1Hero` / `conS1LoginCard` | ResponsiveRoot, HorizontalReflow, TouchTarget44, ContrastPairs | Split at >= 960 (hero FillPortions 1 + pane min 480); stacked < 960; card width `Min(420, Parent.Width - 32)`; card Height sum formula must include `avtS1User` row | `btnS1SignIn`, contact buttons |
| HomeScreen `conHomeBanner`, `conHomeMetrics`, KPI tiles | HorizontalReflow, LongestLabelFit, ContrastPairs | Banner heights per breakpoint (currently 250/270/340/420); KPI tiles 168 high, 2x2 / 4x1 / 1x4 branches; `conHomeContent.Height` sum must track banner height | Quick-action buttons, View buttons |
| AccessDeniedScreen `conDenyContent` / `conDenyMainCard` | HorizontalReflow, TouchTarget44 | Column `Min(1000, ...)`; main card 2/3 + support 1/3 at >= 960; card Height sums must drop removed children and include `htmDenyStatus` placement | `btnDenyRetry`, `btnDenyRequest`, `btnDenyBack` |
| NewTicketScreen `conNewTContent`, `conNewTFormCard`, `conNewTReceipt` | FieldGroups, TouchTarget44 | Form card Height sum must include 3 step headings; receipt head centred | `btnNewTSubmit`, `btnNewTClear`, receipt buttons |
| MyTicketsScreen `conMyTContent`, `galMyTList` row (174), detail head | GalleryRows, LongestLabelFit | Row TemplateSize 174 unchanged; badges 24-28 high within `conMyTRowPills` (24) | `btnMyTRowView`, `btnMyTClose`, `btnMyTReopen` |
| KnowledgeBaseScreen hero band, `conKbPane` | ScrollableRoot (inner `conKbPane` preserved), HorizontalReflow | Hero 272 (>= 760) / 288; `conKbContent.Height` references hero height; `htmKbSteps` AutoHeight inside scrolling pane | `inpKbSearch`, chips, `btnKbRaiseTicket` |
| ServiceStatusScreen `conStatContent` health hero | HorizontalReflow, TouchTarget44 | Merged title + health band; `conStatContent.Height` sum updated | `btnStatRefresh` |
| MyDevicesScreen `conDevContent`, `galDevGrid` card (360/400) | GalleryRows, LongestLabelFit | Card adds warranty badge within existing TemplateSize; head row 44 | `btnDevReport` |

## Viewport Containment Contracts

| Screen | Root control | Layout variant | Width binding | Height binding | Overflow policy |
| ------ | ------------ | -------------- | ------------- | -------------- | --------------- |
| LoginScreen | `ScreenContainer1` | AutoLayout | `ScreenContainer1.Width: =Parent.Width` | `ScreenContainer1.Height: =Parent.Height` | vertical scroll (preserved) |
| HomeScreen | `conHomeRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |
| AccessDeniedScreen | `conDenyRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |
| NewTicketScreen | `conNewTRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |
| MyTicketsScreen | `conMyTRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |
| KnowledgeBaseScreen | `conKbRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) + inner `conKbPane` scroll (preserved) |
| ServiceStatusScreen | `conStatRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |
| MyDevicesScreen | `conDevRoot` | AutoLayout | `=Parent.Width` | `=Parent.Height` | vertical scroll (preserved) |

## Working Directory

/home/user/it-dept-app

## Discovery Summary

- Existing screens: LoginScreen, HomeScreen, AccessDeniedScreen, NewTicketScreen, MyTicketsScreen, KnowledgeBaseScreen, ServiceStatusScreen, MyDevicesScreen
- Layout: AutoLayout responsive roots with root scroll; ManualLayout only inside `conS1Hero` and `conHomeBanner`
- Data sources: 'IT Portal Users', 'Sign-in Logs', 'IT Tickets', 'IT Services', 'IT Announcements', 'Knowledge Articles', 'IT Hardware Assets', 'Support Contacts' (all unchanged)
- Controls: existing ModernText/Button/Icon/TextInput, Gallery, GroupContainer, Image; to add HtmlViewer, ModernBadge, ModernAvatar (verified available via list_controls; builders describe each)

## Dispatch

| Action | Screen | Target File | YAML Key | Name Prefix | Screen Brief |
| ------ | ------ | ----------- | -------- | ----------- | ------------ |
| Modify | LoginScreen | `/home/user/it-dept-app/LoginScreen.pa.yaml` | LoginScreen | S1 | `/home/user/it-dept-app/LoginScreen.screen-plan.md` |
| Modify | HomeScreen | `/home/user/it-dept-app/HomeScreen.pa.yaml` | HomeScreen | Home | `/home/user/it-dept-app/HomeScreen.screen-plan.md` |
| Modify | AccessDeniedScreen | `/home/user/it-dept-app/AccessDeniedScreen.pa.yaml` | AccessDeniedScreen | Deny | `/home/user/it-dept-app/AccessDeniedScreen.screen-plan.md` |
| Modify | NewTicketScreen | `/home/user/it-dept-app/NewTicketScreen.pa.yaml` | NewTicketScreen | NewT | `/home/user/it-dept-app/NewTicketScreen.screen-plan.md` |
| Modify | MyTicketsScreen | `/home/user/it-dept-app/MyTicketsScreen.pa.yaml` | MyTicketsScreen | MyT | `/home/user/it-dept-app/MyTicketsScreen.screen-plan.md` |
| Modify | KnowledgeBaseScreen | `/home/user/it-dept-app/KnowledgeBaseScreen.pa.yaml` | KnowledgeBaseScreen | Kb | `/home/user/it-dept-app/KnowledgeBaseScreen.screen-plan.md` |
| Modify | ServiceStatusScreen | `/home/user/it-dept-app/ServiceStatusScreen.pa.yaml` | ServiceStatusScreen | Stat | `/home/user/it-dept-app/ServiceStatusScreen.screen-plan.md` |
| Modify | MyDevicesScreen | `/home/user/it-dept-app/MyDevicesScreen.pa.yaml` | MyDevicesScreen | Dev | `/home/user/it-dept-app/MyDevicesScreen.screen-plan.md` |

## App Changes

### Before builders

Replace the entire `App.Properties.Formulas` value in `/home/user/it-dept-app/App.pa.yaml` with the block below, then compile. Changes: refined values for `nfColorNavy`, `nfColorNavy2`, `nfColorSky`, `nfColorSkyLight`, `nfColorPage`, `nfColorBorder`, `nfColorNavText`, `nfColorFooterText`; every other existing formula is byte-identical; new tokens appended after `nfMyAssets`. `StartScreen` and `Theme` unchanged.

```yaml
    Formulas: |-
      =nfColorNavy = RGBA(30, 27, 75, 1);
      nfColorNavy2 = RGBA(49, 46, 129, 1);
      nfColorSky = RGBA(37, 99, 235, 1);
      nfColorSkyLight = RGBA(103, 232, 249, 1);
      nfColorPage = RGBA(243, 245, 250, 1);
      nfColorSurface = RGBA(255, 255, 255, 1);
      nfColorBorder = RGBA(226, 230, 241, 1);
      nfColorText = RGBA(15, 23, 42, 1);
      nfColorMuted = RGBA(71, 85, 105, 1);
      nfColorNavText = RGBA(224, 231, 255, 1);
      nfColorFooterText = RGBA(165, 180, 252, 1);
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
      nfActiveAnnouncements = SortByColumns(
          Filter('IT Announcements', PublishOn <= Today() && (ExpiresOn >= Today() || ExpiresOn = Blank())),
          "IsPinned", SortOrder.Descending,
          "PublishOn", SortOrder.Descending
      );
      nfServicesWithIssues = Filter('IT Services', 'Service State' <> 'Service State (IT Services)'.Operational);
      nfMyAssets = Filter('IT Hardware Assets', AssignedToEmail = nfMyEmail);
      nfColorBrand = RGBA(37, 99, 235, 1);
      nfColorAccent = RGBA(6, 182, 212, 1);
      nfColorAccentText = RGBA(14, 116, 144, 1);
      nfColorIndigo = RGBA(30, 27, 75, 1);
      nfColorHeroText = RGBA(255, 255, 255, 1);
      nfRadiusCard = 16;
      nfRadiusInner = 12;
      nfRadiusControl = 10;
      nfContentMaxWidth = 1200;
      nfSizeHeadline = 32;
      nfSizeSection = 20;
      nfSizeBody = 15;
      nfSizeCaption = 12;
      nfCssFont = "font-family:'Segoe UI','Segoe UI Web (West European)',-apple-system,BlinkMacSystemFont,Roboto,'Helvetica Neue',Arial,sans-serif;";
      nfCssHeroBg = "background-color:#1E1B4B;background-image:radial-gradient(circle at 88% 12%,rgba(6,182,212,0.40) 0%,rgba(6,182,212,0) 42%),radial-gradient(circle at 8% 100%,rgba(37,99,235,0.50) 0%,rgba(37,99,235,0) 48%),linear-gradient(135deg,#1E1B4B 0%,#312E81 40%,#1D4ED8 78%,#0E7490 100%);";
      nfCssHealthyBg = "background-color:#065F46;background-image:radial-gradient(circle at 88% 12%,rgba(110,231,183,0.35) 0%,rgba(110,231,183,0) 45%),linear-gradient(135deg,#022C22 0%,#065F46 55%,#047857 100%);";
      nfCssWarningBg = "background-color:#92400E;background-image:radial-gradient(circle at 88% 12%,rgba(253,230,138,0.35) 0%,rgba(253,230,138,0) 45%),linear-gradient(135deg,#451A03 0%,#92400E 55%,#B45309 100%);";
      nfCssDangerBg = "background-color:#991B1B;background-image:radial-gradient(circle at 88% 12%,rgba(252,165,165,0.35) 0%,rgba(252,165,165,0) 45%),linear-gradient(135deg,#450A0A 0%,#991B1B 55%,#B91C1C 100%);";
      nfCssAccentBg = "background-color:#2563EB;background-image:linear-gradient(90deg,#2563EB 0%,#06B6D4 100%);";
      nfCssPanel = "border-radius:16px;box-shadow:0 12px 32px rgba(30,27,75,0.22);overflow:hidden;";
      nfCssEyebrow = "font-size:12px;font-weight:600;letter-spacing:0.12em;text-transform:uppercase;color:#67E8F9;margin:0;";
      nfCssHeadline = "font-size:32px;line-height:40px;font-weight:700;color:#FFFFFF;margin:0;";
      nfCssHeroBody = "font-size:15px;line-height:22px;color:#E0E7FF;margin:0;";
      nfCssGlassChip = "display:inline-block;padding:8px 14px;margin:4px;border-radius:12px;background-color:rgba(255,255,255,0.14);border:1px solid rgba(255,255,255,0.24);color:#FFFFFF;font-size:13px;line-height:18px;";
```

### After builders

None

## Editor State Changes

None
