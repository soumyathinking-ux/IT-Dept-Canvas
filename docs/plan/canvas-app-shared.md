# Canvas App Shared Plan

Mode: EDIT. Requirements contract: `/home/user/it-dept-app/canvas-app-requirements.md`. Index: `/home/user/it-dept-app/canvas-app-plan.md`.
This file holds only cross-screen contracts. Screen briefs own local composition, formulas and geometry.

## Aesthetic Direction

- Palette: preserved Screen1 corporate palette (navy header/footer, sky accent, slate page) extended with semantic status tones. All values are exposed as App.Formulas named colors (see Named State); new screens bind colors to these names, never to new literals. Screen1's existing literal RGBA values are preserved as-is.
- Primary background: `nfColorPage` = RGBA(241, 245, 249, 1)
- Accent: `nfColorSky` = RGBA(2, 132, 199, 1); highlight `nfColorSkyLight` = RGBA(56, 189, 248, 1)
- Text primary: `nfColorText` = RGBA(15, 23, 42, 1)
- Text secondary: `nfColorMuted` = RGBA(71, 85, 105, 1)
- Typography: ModernText / ModernButton default font; weights Bold (page titles, metric values), Semibold (section/card titles, pills, buttons), Normal (body).

## Visual Contract

- Type roles (Size / FontWeight / Color):
  - Page title: 28 Bold `nfColorText` (24 below 760 wide); page subtitle: 15 Normal `nfColorMuted`.
  - Section heading: 20 Semibold `nfColorText`.
  - Card title: 16 Semibold `nfColorText`.
  - Body: 14 Normal `nfColorText`; secondary body 14 Normal `nfColorMuted`.
  - Caption / meta: 12 Normal `nfColorMuted`.
  - Metric value: 32 Bold `nfColorText`; metric label 13 Semibold `nfColorMuted`.
  - Status pill: 12 Semibold, tone Fg on tone Bg (table below), `Wrap: =false`.
- Spacing scale: 4, 8, 12, 16, 24, 32, 40. Page horizontal padding `If(<Screen>.Width >= 960, 40, 16)`; section gap 24; card padding 20 (16 below 760); in-card gap 8–12.
- Surfaces:
  - Page: `nfColorPage`.
  - Card / panel: GroupContainer Fill `nfColorSurface`, BorderColor `nfColorBorder`, BorderThickness 1, all four Radius* = 12, `DropShadow: =DropShadow.Semilight`. Emphasis panels (login-style cards, receipts) may use `DropShadow.Regular` with radius 14 (matches conS1LoginCard).
  - Accent strip on record cards (severity/state): 4px-wide GroupContainer filled with the tone Fg on the card's left edge (optional per screen, consistent where used).
  - Header/footer: navy (`nfColorNavy`), nav bar `nfColorNavy2`.
- Status pills: ModernText with `Fill` = tone Bg, `Color` = tone Fg, Radius* 12, Height 24, PaddingLeft/Right 10, `Align: =Align.Center`, `Wrap: =false`, `FillPortions: =0`, Width sized for the longest label in its domain (LongestLabelFit).
- Actions (all ModernButton, Height >= 44):
  - Primary: default (Primary) appearance, `BasePaletteColor: =nfColorSky`, `FontWeight: =FontWeight.Semibold`.
  - Secondary: `Appearance: =ButtonAppearance.Outline`, `BasePaletteColor: =nfColorSky`, `Color: =nfColorSky` on light surfaces.
  - Tertiary/link-like: `Appearance: =ButtonAppearance.Subtle`, `Color: =nfColorSky`.
  - Destructive-tone (none required by this edit): reserve `BasePaletteColor: =nfColorDangerFg`.
  - Disabled: `DisplayMode: =DisplayMode.Disabled` plus a visible caption explaining why when the reason is not obvious.
  - Header buttons on navy: see Cross-Screen Contracts > Shared header.
- Density: >= 960 wide multi-column (two-pane list/detail, 4-up metric tiles); 760–959 two-up tiles, stacked panes; < 760 single column, icon-only nav, list -> detail replace pattern. Narrowest supported rendered width: 320.

### Tone table (Fg / Bg) and domain mappings

| Tone | Fg named formula | Bg named formula |
|---|---|---|
| Success | `nfColorSuccessFg` RGBA(21, 128, 61, 1) | `nfColorSuccessBg` RGBA(220, 252, 231, 1) |
| Warning | `nfColorWarningFg` RGBA(180, 83, 9, 1) | `nfColorWarningBg` RGBA(254, 243, 199, 1) |
| Danger | `nfColorDangerFg` RGBA(185, 28, 28, 1) | `nfColorDangerBg` RGBA(254, 226, 226, 1) |
| Info | `nfColorInfoFg` RGBA(3, 105, 161, 1) | `nfColorInfoBg` RGBA(224, 242, 254, 1) |
| Neutral | `nfColorNeutralFg` RGBA(71, 85, 105, 1) | `nfColorNeutralBg` RGBA(241, 245, 249, 1) |
| Purple | `nfColorPurpleFg` RGBA(109, 40, 217, 1) | `nfColorPurpleBg` RGBA(237, 233, 254, 1) |

Every screen showing these values MUST use this mapping (consistency contract):

| Domain (source field) | Value -> Tone |
|---|---|
| Ticket Status (`'Ticket Status (IT Tickets)'`) | New -> Info; In Progress -> Purple; On Hold -> Warning; Resolved -> Success; Closed -> Neutral |
| Priority (`'Priority (IT Tickets)'`) | Low -> Neutral; Medium -> Info; High -> Warning; Critical -> Danger |
| Service State (`'Service State (IT Services)'`) | Operational -> Success; Degraded Performance -> Warning; Partial Outage -> Warning; Major Outage -> Danger; Under Maintenance -> Purple; blank -> Neutral ("Unknown") |
| Announcement Severity (`Severity.Value`) | Info -> Info; Advisory -> Warning; Critical -> Danger |
| AssetStatus (`AssetStatus.Value`) | In Use -> Success; In Stock -> Info; In Repair -> Warning; Retired -> Neutral |
| Portal Role (`'Portal Role (IT Portal Users)'`) | Employee -> Neutral; Service Desk Agent -> Info; IT Administrator -> Purple |
| Sign-in Outcome (`'Outcome (Sign-in Logs)'`) | Granted -> Success; Denied -> Danger |

Longest labels to budget: Ticket Status "In Progress"; Priority "Critical"; Service State "Degraded Performance"; Severity "Advisory"; AssetStatus "In Repair"; Portal Role "Service Desk Agent".

Display formats (shared): date `"mmm d, yyyy"` (e.g. "Dec 9, 2026"); date-time `"mmm d, yyyy h:mm AM/PM"`. Option-set values are shown by their display label (builder chooses `Text(...)` or an equivalent Switch).

## Layout Strategy

- Target: Responsive (requirements). Policies: ResponsiveRoot, NestedVisibleChildren, ScrollableRoot, TouchTarget44, HorizontalReflow, FieldGroups, GalleryRows, LongestLabelFit, ContrastPairs.
- Every new screen: one sole root `con<Prefix>Root` (GroupContainer AutoLayout, Width `=Parent.Width`, Height `=Parent.Height`, LayoutMinWidth/LayoutMinHeight `=0`, Vertical, AlignItems Stretch, `LayoutOverflowY: =LayoutOverflow.Scroll`, Fill `nfColorPage`). Root children in order: shared header, page content, shared footer, each `FillPortions: =0` with explicit heights computed by the builder for every reachable branch.
- Breakpoint source (shared, matches preserved Screen1 pattern): the owning screen's own `Width` (e.g. `HomeScreen.Width`), never a variable. Breakpoints: 960 (two-column vs stacked; nav labels vs icon-only), 760 (header user name, footer right text, density), 480 (brand text). Screen1 keeps its existing 960/760 bindings.
- Content width: page content is centered with a maximum readable width of 1200 (`Min(1200, available width)`); builder chooses the centering mechanism.
- Galleries: Classic `Gallery` with exactly one AutoLayout GroupContainer child per template filling `Parent.TemplateWidth`/`Parent.TemplateHeight`; viewport-bounded numeric Height, explicit TemplateSize/TemplatePadding; empty states driven by the source/filter count, never `Self.AllItems*`.
- Clickable surfaces: GroupContainer has no OnSelect; every selectable row/card exposes a visible ModernButton (e.g. "View", "Read", "Report a problem") as the entry point.
- Preserved: Screen1 root `ScreenContainer1` (only root, scroll), 960 MainContainer1 breakpoint, 760 nav breakpoint, conS1LoginPane LayoutMinHeight 680 with padding 32/32 (login card must stay <= 616 tall in every state).
- Assumption: screen `Width` tracks the rendered window (responsive app, Scale to fit off), the same assumption Screen1 already relies on.

## Imagery

### Asset Pool

| Asset ID | Title | Concrete URL or media asset name | Intended use |
|---|---|---|---|
| img-01 | Existing Screen1 hero (server room) | https://cdn.hubblecontent.osi.office.net/m365content/publish/25474d7b-2fd0-4f14-b751-5d4e3c787e97/thumbnails/xlarge.jpg | Reused as HomeScreen welcome-banner background for brand continuity |

Screen1 `imgS1Hero` keeps its existing assignment (unchanged). No other imagery is added; icons use ModernIcon.

### Screen Assignments

| Screen | Target control or purpose | Asset ID | Fit/crop intent | Accessible label |
|---|---|---|---|---|
| HomeScreen | Welcome banner background image under a navy shade overlay (`RGBA(15, 23, 42, 0.78)`, same as conS1HeroShade) | img-01 | `ImagePosition.Fill`, full banner width/height; text sits on the shade | Decorative: `AccessibleLabel: =""` |

## Named State

### App.Formulas (coordinator applies before builders; exact names)

Colors: `nfColorNavy`, `nfColorNavy2`, `nfColorSky`, `nfColorSkyLight`, `nfColorPage`, `nfColorSurface`, `nfColorBorder`, `nfColorText`, `nfColorMuted`, `nfColorNavText`, `nfColorFooterText`, and the 12 tone colors above (exact values in the index App Changes).

| Name | Type | Meaning | Consumers |
|---|---|---|---|
| `nfMyEmail` | Text | `User().Email` of the Entra-authenticated user | All screens; every per-user filter and write |
| `nfPrimaryContact` | 'Support Contacts' record (blank when table empty) | First contact with `'Is Primary' = 'Is Primary (Support Contacts)'.Yes`, else `First('Support Contacts')` | Screen1 help note/contact panel, AccessDenied contact card, footers, gated empty states |
| `nfActiveAnnouncements` | 'IT Announcements' table | `PublishOn <= Today()` and (`ExpiresOn` blank or `>= Today()`), ordered pinned first then `PublishOn` newest first | HomeScreen announcements, ServiceStatusScreen announcements |
| `nfServicesWithIssues` | 'IT Services' table | Services whose `'Service State'` is not Operational | HomeScreen tile + health summary, ServiceStatusScreen banner |
| `nfMyAssets` | 'IT Hardware Assets' table | Assets with `AssignedToEmail = nfMyEmail` | HomeScreen tile, MyDevicesScreen, NewTicketScreen device picker |

Do not reseed or duplicate these in screens; bind directly.

### Global variables (created with `Set`; every Set of one variable uses the same type)

| Variable | Type | Producers | Consumers | Init / reset |
|---|---|---|---|---|
| `gblPortalUser` | 'IT Portal Users' record or Blank. Non-blank **iff** the latest check granted access | Sign-in routine (Screen1 Continue, AccessDenied Try again) on Granted; set Blank on any denial | Every new screen header (name, nav visibility), gated content surfaces, HomeScreen welcome/role, NewTicket requester name | Blank at app start; cleared by Sign out and Back to login |
| `gblDenyReason` | Text: `"NotRegistered"` / `"Disabled"` / `"Locked"` or Blank | Sign-in routine on denial (Blank on Granted) | AccessDeniedScreen reason copy and Request access eligibility | Cleared by Sign out, Back to login, Granted |
| `gblLastSignIn` | 'Sign-in Logs' record (the Patch result of the latest attempt) | Sign-in routine after a successful log write | HomeScreen access receipt line + previous-sign-in exclusion; AccessDeniedScreen attempt reference | Cleared by Sign out / Back to login |
| `gblAccessRequestTicket` | 'IT Tickets' record or Blank | AccessDeniedScreen Request access (Patch result) | AccessDeniedScreen confirmation card + one-request-per-session gate | Never cleared during the app session |
| `gblTicketPrefill` | Record `{Category: 'IT Category' value, AssetTag: Text, Source: Text}` or Blank | Header "New ticket" CTA and Home quick action (Blank); KnowledgeBase "Still need help?"; MyDevices "Report a problem" | NewTicketScreen OnVisible only | Cleared by Sign out; NewTicket reads it on every visit |
| `gblFocusTicketNumber` | Text (`'Ticket Number'`) or Blank | NewTicket receipt "View my tickets"; Home latest-ticket "View" | MyTicketsScreen OnVisible (select that ticket, then set Blank) | Consumer clears after applying; Sign out clears |
| `gblKbFocusArticle` | 'Knowledge Articles' record or Blank | NewTicket suggested-article "Read" | KnowledgeBaseScreen OnVisible (select it, reset filters, then set Blank) | Consumer clears; Sign out clears |

Exact prefill record shapes (all three fields always present):

- KnowledgeBase: `{Category: <article>.Category, AssetTag: "", Source: "Knowledge Base"}`
- MyDevices: `{Category: 'IT Category'.Hardware, AssetTag: ThisItem.Title, Source: "My Devices"}`
- Fresh form (header CTA, Home quick action / empty-state buttons): `Set(gblTicketPrefill, Blank())`

Screen-local state (`UpdateContext`) is builder-owned and not shared.

### Shared sign-in routine (ACT-LOGIN-CONTINUE / ACT-DENIED-RETRY)

Both Screen1 and AccessDeniedScreen implement the same decision and writes; only the routing tail and the local busy/error context variables differ. Required semantics (exact source names, values and state writes):

1. Live lookup: `LookUp('IT Portal Users', Email = User().Email)` (Email is unique). Refresh of 'IT Portal Users' before the lookup is required on AccessDeniedScreen Try again (status may have changed) and allowed on Screen1.
2. Decision (each branch an explicit literal comparison):
   - no record -> `"NotRegistered"`, Reason `"No IT Portal Users record"`
   - `'Access Status' = 'Access Status (IT Portal Users)'.Active` -> `"Granted"`, Reason `"Active access"`
   - `'Access Status' = 'Access Status (IT Portal Users)'.Locked` -> `"Locked"`, Reason `"Access status Locked"`
   - `'Access Status' = 'Access Status (IT Portal Users)'.Disabled` -> `"Disabled"`, Reason `"Access status Disabled"`
   - any other/blank status -> `"Disabled"`, Reason `"Access status not active"`
3. Exactly one log create per attempt:
   `Patch('Sign-in Logs', Defaults('Sign-in Logs'), {Summary: <"Granted sign-in · " or "Denied sign-in · "> & User().Email, Email: User().Email, Outcome: <'Outcome (Sign-in Logs)'.Granted or 'Outcome (Sign-in Logs)'.Denied>, Reason: <reason text>, 'Attempted On': Now()})`
4. If the lookup or the Patch errors: no navigation, no change to `gblPortalUser`/`gblDenyReason`/`gblLastSignIn`, a visible local error message, busy flag cleared.
5. On log success: `Set(gblLastSignIn, <Patch result>)`; then
   - Granted: `Set(gblPortalUser, <looked-up record>); Set(gblDenyReason, Blank()); Navigate(HomeScreen, ScreenTransition.Fade)`
   - Denied: `Set(gblPortalUser, Blank()); Set(gblDenyReason, <decision>)`; Screen1 then `Navigate(AccessDeniedScreen, ScreenTransition.Fade)`; AccessDeniedScreen stays and re-renders.
6. A local busy flag disables the triggering button for the duration (prevents double logs).

Reference shape (builders may restructure locally, but the writes above are exact):

```powerfx
With({portalUser: LookUp('IT Portal Users', Email = User().Email)},
  With({decision: If(IsBlank(portalUser), "NotRegistered",
        portalUser.'Access Status' = 'Access Status (IT Portal Users)'.Active, "Granted",
        portalUser.'Access Status' = 'Access Status (IT Portal Users)'.Locked, "Locked",
        "Disabled")},
    /* Patch log with IfError -> on success Set(gblLastSignIn, ...) and route */ ...))
```

### Sign out (ACT-SIGNOUT) — exact handler on every new screen's header Sign out button

```powerfx
Set(gblPortalUser, Blank());
Set(gblDenyReason, Blank());
Set(gblLastSignIn, Blank());
Set(gblTicketPrefill, Blank());
Set(gblFocusTicketNumber, Blank());
Set(gblKbFocusArticle, Blank());
Navigate(Screen1, ScreenTransition.Fade)
```

AccessDeniedScreen "Back to login" (ACT-DENIED-BACK) runs the same handler (it is a no-op for already-blank values; `gblAccessRequestTicket` is intentionally kept).

### Data source classification and bounds

| Source | Class | Bound / invariant | Query rule | Invalidation |
|---|---|---|---|---|
| IT Portal Users | live, read-only | single LookUp by unique Email | delegable equality | Email not unique |
| Sign-in Logs | live, append-only, unbounded | only "latest Granted except current" query | delegable Filter(Email, Outcome, `'Sign-in Log' <>` current) + Sort('Attempted On' desc) + First | — |
| IT Tickets | live, mutable, unbounded per user | none (unknown max) | delegable only: equality/OR on choice fields, `'Requester Email' = nfMyEmail`, `StartsWith`, `'Modified On' >=` date, Sort by 'Created On'; CountRows over delegable Filter | non-delegable predicates forbidden |
| Knowledge Articles | live, read-only | <= 500 rows (requirements) | delegable inner Filter (`'Is Published'` = Yes, Category); substring search may be local on that result | > 500 published articles in scope (search would see only the first 500) |
| IT Services | live, read-only | <= 50 | any | > 500 |
| Support Contacts | live, read-only | <= 10 | any | > 500 |
| IT Announcements (SP) | live, read-only | <= 100 total | `nfActiveAnnouncements` (local date predicate OK) | > 500 items |
| IT Hardware Assets (SP) | live, read-only | <= 20 per user (total list unbounded) | delegable `AssignedToEmail = nfMyEmail` | a user with > 500 assets |

Open ticket statuses (shared definition): New, In Progress, On Hold. "Resolved & Closed": Resolved, Closed. "Resolved in last 30 days" metric: status Resolved or Closed and `'Modified On' >= DateAdd(Today(), -30, TimeUnit.Days)` (approximation: no resolved-date column exists).

## Control Naming

- Existing Screen1 controls keep their names, creation keywords and (unversioned) `Control:` values. New Screen1 controls use the existing `S1` infix (e.g. `conS1Identity`, `btnS1ContactInline`).
- New controls: `<type abbreviation><ScreenPrefix><Role>`; abbreviations `con` GroupContainer, `txt` ModernText, `btn` ModernButton, `inp` ModernTextInput, `ico` ModernIcon, `img` Image, `gal` Gallery, `lnk` ModernLink.
- Screen prefixes (app-wide unique): Screen1 `S1`, HomeScreen `Home`, AccessDeniedScreen `Deny`, NewTicketScreen `NewT`, MyTicketsScreen `MyT`, KnowledgeBaseScreen `Kb`, ServiceStatusScreen `Stat`, MyDevicesScreen `Dev`.
- Repeated blocks (header, footer, sign-in-required panel, pills) are instantiated per screen under that screen's prefix (e.g. `conHomeHeader`, `btnKbNavHome`, `conDevFooter`). No canvas component.
- Screen root: `con<Prefix>Root`.

## Cross-Screen Contracts

### Screen keys and files

Screen1 (`Screen1.pa.yaml`, existing), HomeScreen, AccessDeniedScreen, NewTicketScreen, MyTicketsScreen, KnowledgeBaseScreen, ServiceStatusScreen, MyDevicesScreen (each `<Key>.pa.yaml`). StartScreen remains Screen1.

### Access model

- Gated screens (content only when `!IsBlank(gblPortalUser)`): HomeScreen, NewTicketScreen, MyTicketsScreen, MyDevicesScreen. When `IsBlank(gblPortalUser)` the page content is replaced by a sign-in-required card ("Sign in required" / "Verify your access on the sign-in page to use this page.") with a primary "Go to sign-in" button -> `Navigate(Screen1, ScreenTransition.Fade)`. No redirect in OnVisible.
- Public screens (reachable before verification from Screen1 header): KnowledgeBaseScreen, ServiceStatusScreen. Content always visible; personal actions ("Still need help?") require `gblPortalUser`, otherwise they route to Screen1 with label "Sign in to raise a ticket".
- AccessDeniedScreen: reachable only from the sign-in routine; content driven by `gblDenyReason` (blank -> neutral "No recent sign-in attempt" state with Back to login).

### Shared header (every new screen)

Two tiers, root child `FillPortions: =0`, total height 116:

1. Top bar (Height 64, Fill `nfColorNavy`, Horizontal, SpaceBetween, AlignItems Center, padding L/R `If(<Screen>.Width >= 960, 40, 16)`):
   - Brand (left): ModernIcon `Icon: ="Shield"`, IconStyle Filled, Fill `nfColorSky`, IconColor white, 40x40, padding 8, radius 10 (same as `icoS1Logo`) + ModernText "IT Service Desk" Size 19 Bold white, `Wrap: =false`, Visible `<Screen>.Width >= 480`.
   - User area (right) when `!IsBlank(gblPortalUser)`: Image `Image: =User().Image` 36x36 (radius 18 if the Image description supports Radius*), AccessibleLabel `"Profile photo of " & User().FullName`; name ModernText `Coalesce(gblPortalUser.'Full Name', User().FullName)` Size 14 Semibold white, Visible `<Screen>.Width >= 760`; "Sign out" ModernButton (Appearance Outline, BasePaletteColor `nfColorSkyLight`, Color white, AccessibleLabel "Sign out of the IT portal", text below 480 may switch to icon-only `"SignOut"` 44x44) running the exact Sign out handler.
   - When `IsBlank(gblPortalUser)`: a single "Sign in" primary button (BasePaletteColor `nfColorSky`) -> `Navigate(Screen1, ScreenTransition.Fade)`; avatar/name/Sign out hidden.
2. Nav bar (Height 52, Fill `nfColorNavy2`, Horizontal, AlignItems Center, gap 4, same horizontal padding): buttons in this exact order, then a flexible spacer, then the CTA:

| Order | Label | Icon (icon-only branch) | OnSelect (exact) | Visible |
|---|---|---|---|---|
| 1 | Home | "Home" | `Navigate(HomeScreen, ScreenTransition.None)` | `!IsBlank(gblPortalUser)` |
| 2 | My Tickets | "TicketDiagonal" | `Navigate(MyTicketsScreen, ScreenTransition.None)` | `!IsBlank(gblPortalUser)` |
| 3 | Knowledge Base | "BookOpen" | `Navigate(KnowledgeBaseScreen, ScreenTransition.None)` | always |
| 4 | Service Status | "Pulse" | `Navigate(ServiceStatusScreen, ScreenTransition.None)` | always |
| 5 | My Devices | "Laptop" | `Navigate(MyDevicesScreen, ScreenTransition.None)` | `!IsBlank(gblPortalUser)` |
| CTA | New ticket | "Add" | `Set(gblTicketPrefill, Blank()); Navigate(NewTicketScreen, ScreenTransition.None)` | `!IsBlank(gblPortalUser)` |

   - Icon names are intent; the builder uses valid values from its direct ModernIcon/ModernButton `Icon` metadata.
   - `>= 960`: text buttons (TextOnly or IconBefore), widths about Home 88, My Tickets 112, Knowledge Base 136, Service Status 132, My Devices 116, CTA 132 (sum with gaps and padding <= 960). `< 960`: icon-only 44x44 with AccessibleLabel = label (6 x 44 + 5 x 4 + 32 padding = 316 <= 320).
   - Inactive nav: `Appearance: =ButtonAppearance.Transparent`, `Color: =nfColorNavText` (same as btnS1NavKb). Current page: default Primary appearance, `BasePaletteColor: =nfColorSky`, `Color: =RGBA(255, 255, 255, 1)`, Semibold. CTA when not current: Appearance Outline, `BasePaletteColor: =nfColorSkyLight`, Color white (same as btnS1NavContact); on NewTicketScreen it uses the current-page style.
   - Current page per screen: HomeScreen -> Home; MyTicketsScreen -> My Tickets; KnowledgeBaseScreen -> Knowledge Base; ServiceStatusScreen -> Service Status; MyDevicesScreen -> My Devices; NewTicketScreen -> CTA; AccessDeniedScreen -> none.

### Shared footer (every new screen)

Height 56, Fill `nfColorNavy`, Horizontal, SpaceBetween, gap 16, padding as header. Left: `"© " & Year(Today()) & " IT Department · Internal use only"` (identical to `txtS1Copyright`), Color `nfColorFooterText`, Size 12, `Wrap: =false`, FillPortions 1. Right (Visible `>= 760`): `"Service desk: " & nfPrimaryContact.'Channel Name' & " · " & nfPrimaryContact.'Support Hours'` (blank-safe: hide when `IsBlank(nfPrimaryContact)`), Color `nfColorFooterText`, Size 12, Align Right, `Wrap: =false`, width fits.

### Navigation / context map

| From | Trigger | Writes | To | Consumer behavior |
|---|---|---|---|---|
| Screen1 | Continue to portal | sign-in routine | HomeScreen / AccessDeniedScreen | see routine |
| Screen1 | btnS1NavKb / btnS1NavStatus | — | KnowledgeBaseScreen / ServiceStatusScreen | public content |
| AccessDeniedScreen | Try again | sign-in routine | HomeScreen on Granted; stays otherwise | — |
| AccessDeniedScreen | Back to login | Sign out handler | Screen1 | — |
| Any header | nav / New ticket / Sign out / Sign in | per tables above | — | — |
| HomeScreen | quick-action cards (New ticket, My tickets, Knowledge base, Service status, My devices) | New ticket: `Set(gblTicketPrefill, Blank())` | respective screen | — |
| HomeScreen | latest-ticket "View" | `Set(gblFocusTicketNumber, ThisItem.'Ticket Number')` | MyTicketsScreen | selects that ticket |
| NewTicketScreen | receipt "View my tickets" | `Set(gblFocusTicketNumber, <receipt>.'Ticket Number')` | MyTicketsScreen | selects that ticket |
| NewTicketScreen | suggested article "Read" | `Set(gblKbFocusArticle, ThisItem)` | KnowledgeBaseScreen | selects that article, filters reset to All/empty search |
| KnowledgeBaseScreen | Still need help? (granted) | KB prefill record | NewTicketScreen | category prefilled |
| MyDevicesScreen | Report a problem | Devices prefill record | NewTicketScreen | Hardware + device prefilled |
| MyTicketsScreen / MyDevices / NewTicket empty states | "New ticket" | `Set(gblTicketPrefill, Blank())` | NewTicketScreen | blank form |

MyTicketsScreen focus consumer: on visible with non-blank `gblFocusTicketNumber`, select that ticket (local selected-number state), set tab to "All", clear search, show detail (phone: detail view), then `Set(gblFocusTicketNumber, Blank())`.

NewTicketScreen prefill consumer: on every visible, reset to a fresh form (clear receipt), then apply `gblTicketPrefill` (Category; AssetTag only when it matches `nfMyAssets.Title`; show "Prefilled from <Source>" note when Source non-blank).

## YAML Conventions

- Every property value starts with `=`; multi-line formulas use `|-` with `=` on the first content line.
- Quote any value containing `: ` (e.g. `'="Ticket: " & x'`) or use `|-`; quote record literals (`'={Category: ...}'`) or use `|-`.
- Option-set names/members with spaces or symbols use single quotes: `'Ticket Status (IT Tickets)'.'In Progress'`, `'IT Category'.'Network & Wi-Fi'`, `'IT Category'.'Accounts & Access'`, `'Service State (IT Services)'.'Major Outage'`.
- SharePoint choice columns compare `.Value` text: `ThisItem.Severity.Value = "Critical"`.
- Enum type names exactly as returned by each builder's `describe_control` (e.g. `ButtonAppearance`, `ButtonLayout`); never guessed.
- Colors in new screens reference the App.Formulas names; no new RGBA literals except overlay alpha `RGBA(15, 23, 42, 0.78)` and white `RGBA(255, 255, 255, 1)`.
- Use Dataverse display names in Power Fx (as listed in the requirements Data contracts).
