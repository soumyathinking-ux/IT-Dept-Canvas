# Screen Plan: Screen1 (IT login)

## Assignment

- Action: Modify
- Target file: `/home/user/it-dept-app/Screen1.pa.yaml`
- YAML key: Screen1
- Control name prefix: S1 (existing infix; new names `<abbr>S1<Role>`)

Shared contracts: `/home/user/it-dept-app/canvas-app-shared.md` (Named State, Shared sign-in routine, Visual Contract, Control Naming). Index: `/home/user/it-dept-app/canvas-app-plan.md`.

## Current State

`ScreenContainer1` (sole AutoLayout root, vertical, scroll) > `HeaderContainer1` (navy 72px; `conS1Nav` with btnS1NavKb / btnS1NavStatus / btnS1NavContact whose OnSelect only Notify; `conS1Brand`), `MainContainer1` (horizontal >= 960 else vertical; `conS1LoginPane` > `conS1LoginCard`; ManualLayout `conS1Hero`), `FooterContainer1`. conS1LoginCard (vertical, gap 10, padding 32, `Height: =If(IsBlank(locError), 564, 610)`, LayoutMinHeight 564, Width `Min(420, Parent.Width - 32)`) holds txtS1LoginTitle, txtS1LoginSub, txtS1UserLabel, inpS1Username, txtS1PassLabel, inpS1Password, conS1Options[chkS1Remember, btnS1Forgot], txtS1Error, btnS1SignIn, txtS1Or, btnS1Sso, txtS1HelpNote. Context vars `locError`, `locSubmitted`.

## Change and Preservation Contract

- Requested delta: Sign-in card shows the signed-in Microsoft identity and a "Continue to portal" action implementing the shared sign-in routine (IT Portal Users check + one Sign-in Logs row + routing). Header links become real (KB, Status navigation; Contact IT in-page panel).
- Allowed changes: conS1LoginCard children, its Height/LayoutMinHeight; OnSelect of btnS1NavKb, btnS1NavStatus, btnS1NavContact; removal of listed controls and `locError`/`locSubmitted`.
- Preserve exactly: every other control and property — ScreenContainer1, HeaderContainer1, conS1Brand (+icoS1Logo, txtS1Brand), conS1Nav properties (Width 416, Visible `=Screen1.Width >= 760`, gap, min sizes) and the three nav buttons' non-OnSelect properties (text "Knowledge Base"/"System Status"/"Contact IT", appearance, colors, widths), MainContainer1 (all), conS1LoginPane (all, incl. LayoutMinHeight 680, padding 32/16), conS1Hero and every child, FooterContainer1 + txtS1FooterLinks + txtS1Copyright, Screen1 Fill/LoadingSpinnerColor, conS1LoginCard styling (border, shadow, radius 14, padding 32, gap 10, Width formula), txtS1LoginTitle (unchanged), btnS1SignIn styling (BasePaletteColor, FontWeight, Height 44, Icon "ArrowRight", Layout IconAfter, Size 15). Keep unversioned creation keywords exactly as they are (`ModernText`, `ModernButton`, `ModernIcon`, `Image`, `GroupContainer` + Variant).
- Affected dependencies: produces `gblPortalUser`, `gblDenyReason`, `gblLastSignIn` (shared); navigates to HomeScreen, AccessDeniedScreen, KnowledgeBaseScreen, ServiceStatusScreen (created by other builders — compile pending coordinator). Reads `nfPrimaryContact` (App.Formulas, applied before builders).
- Assumptions: IT Portal Users Email unique; Support Contacts <= 10.
- Evidence: final YAML traces for ACT-LOGIN-CONTINUE / ACT-CONTACT-PANEL / ACT-NAV-KB / ACT-NAV-STATUS; preservation diff list; card height budget per state.

## Changes

1. Replace credential entry with an identity block "Signed in as" photo/name/email (S1-ID-*). Example: shows the user's photo, "Soumya …", "Soumyaoffice@0p1k4.onmicrosoft.com".
2. Repurpose `btnS1SignIn` as "Continue to portal" implementing the shared sign-in routine exactly (shared plan "Shared sign-in routine"), with Screen1 routing tail: Granted -> `Navigate(HomeScreen, ScreenTransition.Fade)`, Denied -> `Navigate(AccessDeniedScreen, ScreenTransition.Fade)`. Clear the local error at attempt start; disable the button and show "Checking access…" while busy; on lookup/log error show the error text and stay.
3. `txtS1LoginSub` text -> `"You're signed in with your Microsoft work account. Continue to verify your access to the IT portal."` (height may need 2–3 lines; budget it).
4. `txtS1HelpNote` text -> bound to `nfPrimaryContact`: `"Need access? Contact " & nfPrimaryContact.'Channel Name'` plus `" · " & Phone` only when Phone is non-blank; when `nfPrimaryContact` is blank: `"Need access? Contact the IT Service Desk."`.
5. Add in-card "Contact IT support" subtle button and conS1ContactPanel (Contact IT panel). btnS1NavContact.OnSelect and the in-card button toggle the same local Boolean. While the panel is visible, the help note and in-card contact button are hidden (keeps card <= 616).
6. btnS1NavKb.OnSelect -> `Navigate(KnowledgeBaseScreen, ScreenTransition.None)`; btnS1NavStatus.OnSelect -> `Navigate(ServiceStatusScreen, ScreenTransition.None)`; btnS1NavContact.OnSelect -> toggle contact panel.
7. Recompute conS1LoginCard Height / LayoutMinHeight from visible children for every state (base, +error, +panel, +error+panel); must not exceed 616 so preserved pane/MainContainer1 minimums need no change. If impossible, report to coordinator instead of changing preserved containers.

## Layout and Visual Impact

- Applied policies: LongestLabelFit, TouchTarget44, ContrastPairs, FieldGroups (N/A — no inputs remain).
- Breakpoint source: preserved `Screen1.Width` bindings; card width preserved `Min(420, Parent.Width - 32)` (inner content width 356 at desktop, 192 at 320-wide viewport).
- Instance-specific measurements: card budget <= 616 incl. padding 64 and gap 10; identity block photo 48–56px + text column; email up to ~40 chars wraps to 2–3 lines at 320; contact panel <= ~220 tall.
- Text fit: "Continue to portal" button full card width; error text may wrap 2 lines.
- Visual contract: identity block uses `nfColorPage` fill, radius 10, padding 12; name 15 Semibold navy; email 13 muted; caption "Signed in as" 12 muted. Error text keeps the removed txtS1Error look (Danger Fg on Danger Bg, radius 6, padding 12). Contact panel: `nfColorInfoBg` or page fill, radius 10, border `nfColorBorder`, heading "Contact IT" 15 Semibold, close button 44px.
- Record presentation: identity = full name + full email, not initials.

## Required Record Fields

| Field key | Record surface | Required field | Source field | Bound control | Exact formula | Placement and visibility |
|---|---|---|---|---|---|---|
| S1-ID-PHOTO | Identity block | Photo | `User().Image` | new Image (e.g. imgS1UserPhoto) | `Image: =User().Image`; AccessibleLabel `"Profile photo of " & User().FullName` | Left of name; Fill `nfColorSky` behind (empty-photo fallback) |
| S1-ID-NAME | Identity block | Name | `User().FullName` | new ModernText | `=User().FullName` | Always visible, wraps |
| S1-ID-EMAIL | Identity block | Email | `User().Email` | new ModernText | `=User().Email` | Always visible, wraps |
| S1-CONTACT | Contact panel | Channel, hours, phone, email | `nfPrimaryContact`.'Channel Name', 'Support Hours', Phone, Email | new texts + ModernLink(s) | phone link `"tel:" & Phone` Visible `!IsBlank(nfPrimaryContact.Phone)`; email link `"mailto:" & Email` | Panel only; when `IsBlank(nfPrimaryContact)` show "Support contact details are unavailable." |

## Controls to Add

- Identity block (`conS1Identity`, horizontal AutoLayout) with Image + vertical text column ("Signed in as" caption, name, email). Place after txtS1LoginSub.
- Sign-in error text (e.g. `txtS1SignInError`) bound to a new local text var; Visible when non-blank. Place above btnS1SignIn.
- In-card contact toggle (e.g. `btnS1ContactInline`, Subtle, Color `nfColorSky`, Width `=Parent.Width`, text "Contact IT support", Icon "Headset" or valid equivalent), Visible when panel hidden.
- Contact panel (`conS1ContactPanel`, vertical AutoLayout) with heading row (title + Close 44px button), channel name, support hours, phone ModernLink (hidden when blank), email ModernLink. Visible when local toggle true. Place at the bottom of the card.

## Controls to Remove

txtS1UserLabel, inpS1Username, txtS1PassLabel, inpS1Password, conS1Options (with chkS1Remember, btnS1Forgot), txtS1Error, txtS1Or, btnS1Sso. Remove every `locError` / `locSubmitted` reference (txtS1Error, inputs, card Height, btnS1SignIn). Rationale for txtS1Or/btnS1Sso: the approved identity model has a single "Continue to portal" action; an SSO button would duplicate it.

## Properties to Update

- btnS1SignIn: `Text: ="Continue to portal"` (or `If(<busy>, "Checking access…", "Continue to portal")`), `AccessibleLabel: ="Continue to the IT portal"`, `OnSelect` = shared sign-in routine (Screen1 tail), `DisplayMode` disabled while busy. Keep all other properties.
- txtS1LoginSub: `Text` per Change 3; height re-budgeted.
- txtS1HelpNote: `Text` per Change 4; `Visible` = panel hidden.
- conS1LoginCard: `Height` / `LayoutMinHeight` per Change 7.
- btnS1NavKb / btnS1NavStatus / btnS1NavContact: `OnSelect` per Change 6 only.

## State-Driven Surface Visibility

| Surface key | Surface control | State predicate | Visible and hidden states |
|---|---|---|---|
| SURF-S1-CONTACT | conS1ContactPanel | local contact toggle = true | visible after Contact IT; hidden initially and after Close/second toggle |
| SURF-S1-ERROR | sign-in error text | local error text non-blank | visible after failed lookup/log write; hidden at next attempt start |

## Required Actions

| Action | Preconditions | Entry point and event | Source and stable ID | Transition and postcondition | Mutation write set | Receipt proof set | Observer and evidence |
|---|---|---|---|---|---|---|---|
| ACT-LOGIN-CONTINUE | not busy | btnS1SignIn.OnSelect | IT Portal Users LookUp by Email; Sign-in Logs new row | Shared routine; Granted -> HomeScreen; Denied -> AccessDeniedScreen; error -> stay | Sign-in Logs Summary, Email, Outcome, Reason, 'Attempted On'; gblLastSignIn, gblPortalUser, gblDenyReason | Feedback: Receipt - `gblLastSignIn` rendered by HomeScreen / AccessDeniedScreen (cross-file) | Screen1 static trace of exact writes; destination briefs render |
| ACT-NAV-KB | none | btnS1NavKb.OnSelect | N/A | Navigate(KnowledgeBaseScreen, ScreenTransition.None) | N/A | N/A | KB screen |
| ACT-NAV-STATUS | none | btnS1NavStatus.OnSelect | N/A | Navigate(ServiceStatusScreen, ScreenTransition.None) | N/A | N/A | Status screen |
| ACT-CONTACT-PANEL | none | btnS1NavContact.OnSelect; in-card contact button OnSelect; panel Close | `nfPrimaryContact` | toggle / close panel | N/A | N/A | panel fields |

## Data Entry Label Contracts

None (no data-entry inputs remain on Screen1).

## Mutation Lifecycle Evidence

ACT-LOGIN-CONTINUE: Feedback: Receipt. Capture the Sign-in Logs Patch result into `gblLastSignIn` before navigating; canonical source Sign-in Logs; destination HomeScreen (access line) / AccessDeniedScreen (attempt reference) read `gblLastSignIn`; stable ID `'Sign-in Log'`; no sync step; no focus. Failure path: no navigation, no gbl writes.

## Mutation Field Ledger

| Field | Classification | Input | Write | Proof |
|---|---|---|---|---|
| Summary | Changed | `<"Granted sign-in · " / "Denied sign-in · "> & User().Email` | create | derived |
| Email | Changed | `User().Email` | create | destination receipt |
| Outcome | Changed | `'Outcome (Sign-in Logs)'.Granted` / `.Denied` | create | destination receipt |
| Reason | Changed | exact reason texts from shared routine | create | destination receipt |
| Attempted On | Changed | `Now()` | create | destination receipt |

## Functional Test Scenarios

| Scenario | Given | When | Then | Evidence surface | Boundary or negative case |
|---|---|---|---|---|---|
| SCN-LOGIN-GRANTED | Active user row | Continue to portal | Granted log; gblPortalUser set; HomeScreen | btnS1SignIn trace | busy disables button |
| SCN-LOGIN-NOTREG | no row | Continue | Denied log "No IT Portal Users record"; gblDenyReason "NotRegistered"; AccessDeniedScreen | trace | — |
| SCN-LOGIN-DISABLED | Disabled row | Continue | Denied "Access status Disabled"; "Disabled" | trace | blank status -> "Disabled" / "Access status not active" |
| SCN-LOGIN-LOCKED | Locked row | Continue | Denied "Access status Locked"; "Locked" | trace | — |
| SCN-LOGIN-LOGFAIL | log write fails | Continue | stays, error visible, gbl unchanged | error text | cleared at next attempt |
| SCN-CONTACT-PANEL | primary contact Phone blank | Contact IT | panel with channel, hours, email; phone hidden; Close hides | panel | no contacts -> unavailable message |
| SCN-NAV-PUBLIC | not verified | Knowledge Base / System Status | navigates | nav OnSelect | nav hidden < 760 (preserved); contact still reachable in card |
| SCN-S1-PRESERVE | — | diff | preserved controls/properties unchanged | YAML diff | — |
| SCN-RESPONSIVE | 1366 / 959 / 320 | view | card fits <= 616 in all states; Continue reachable | budgets | — |

## Imagery Assignments

None (imgS1Hero unchanged; identity photo is `User().Image`, not an asset).

## Relevant Data Source Schemas

- IT Portal Users: `Email` (text, unique), `Full Name`, `Access Status` (`'Access Status (IT Portal Users)'`: Active, Disabled, Locked).
- Sign-in Logs: `Summary` (primary name, required text), `Email` (text), `Outcome` (`'Outcome (Sign-in Logs)'`: Granted, Denied), `Reason` (text), `Attempted On` (DateTime), key `'Sign-in Log'` (Guid). Users create/read own rows.
- Support Contacts via `nfPrimaryContact`: `Channel Name`, `Phone` (may be blank), `Email`, `Support Hours`.

## Required Variants

GroupContainer -> AutoLayout for new containers (existing variants preserved).

## Control Decisions

| Query identity | Target instances | Existing keywords to preserve | Constraints |
|---|---|---|---|
| ModernButton | btnS1SignIn (existing), btnS1NavKb/Status/Contact (existing), new contact toggle + panel Close | `Control: ModernButton` unversioned | Use returned `ButtonAppearance` / `ButtonLayout` enums; 44px |
| ModernText | existing texts, new identity/error/panel texts | `Control: ModernText` | Color set on every text over a fill |
| Image | new identity photo | `Control: Image` (as imgS1Hero) | `Image: =User().Image`; rounded corners only if returned |
| GroupContainer | new conS1Identity, conS1ContactPanel | `Control: GroupContainer` + `Variant: AutoLayout` | children FillPortions 0 with fixed heights |
| ModernLink | contact phone/email links | new | confirm URL property name and that `tel:`/`mailto:` open; height 44 target |
| ModernIcon (optional) | panel heading icon | `Control: ModernIcon` | valid Icon value from metadata |

Describe each selected type directly before writing; do not change existing versions.
