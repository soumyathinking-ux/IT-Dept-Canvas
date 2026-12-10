# Canvas App Original Request Contract

Contract version: 1
Target device: Responsive

## Original Request

"Works good, looks clunky. Please create proper HTML based screens, themes and modern controls and centered texts as much as required to polish the app."

Approved plan (maker said "Yes, go ahead with the redesign"): visual polish of all 8 existing screens under one design direction, "Midnight Aurora":
- Deep indigo -> azure gradient hero bands rendered with `HtmlViewer` (CSS linear/radial gradients, rounded corners, box-shadow, inline styles) on a soft slate page.
- White elevated cards: radius 16, `DropShadow.Semilight`/`Regular`, generous padding.
- One strong accent: electric blue (#2563EB) -> cyan (#06B6D4) gradient; existing semantic success/warning/danger/info colours retained.
- Type scale: page headline 32 (Bold), section 20 (Semibold), body 15, captions 12-13.
- Content centred in a column with max width 1200 on wide screens (content container `LayoutMaxWidth`/centred alignment), full width on narrow screens.
- Centred text where it reads better: hero headlines, KPI values/captions, empty states, success/receipt panels, login card heading, access-denied status panel. Body/list/form text stays left-aligned.
- Modern controls: status/priority/state/category pills -> `ModernBadge`; user photo + initials -> `ModernAvatar`. All other existing modern controls stay.

Per screen:
| Screen | Approved change |
|---|---|
| App | Refine palette values (keep every existing `nfColor*` name), add theme tokens as named formulas (CSS gradient strings, radius, brand/accent colours, HTML font stack). No data/formula changes. |
| LoginScreen | Hero becomes one HtmlViewer panel: gradient, glow, large centred headline, eyebrow, body and check-mark feature list. Sign-in card: centred heading/subtitle, ModernAvatar for the signed-in user, stronger primary button. |
| HomeScreen | Gradient welcome banner (HTML) with greeting "Good morning/afternoon/evening, {first name}" and live counts; KPI tiles with centred values and accent icons; status pills -> ModernBadge; avatar -> ModernAvatar; content centred. |
| AccessDeniedScreen | Centred illustrated HTML status panel (reason-aware); reason/help/contact sections restyled as consistent cards. |
| NewTicketScreen | Gradient page banner; form as a centred card with clear numbered step headings (1 Category, 2 Details, 3 Device); centred success receipt panel. |
| MyTicketsScreen | Gradient banner with ticket counts; status/priority -> ModernBadge; cleaner master/detail cards. |
| KnowledgeBaseScreen | Search-first gradient banner; article reader content in HTML with numbered step circles; category -> ModernBadge. |
| ServiceStatusScreen | Large HTML health banner whose gradient follows overall state (green / amber / red); service state -> ModernBadge. |
| MyDevicesScreen | Gradient banner; polished device cards; warranty/repair state -> ModernBadge. |

## Change and Preservation Contract

| Field | Content |
|---|---|
| Requested delta | Plain, flat, left-heavy screens -> polished themed screens with HTML gradient hero bands, elevated cards, badges/avatars and centred emphasis text. Acceptance: on HomeScreen at 1366 px the content column is centred (<=1200 px), a gradient banner greets the signed-in user by first name with live open-ticket count, and ticket status shows as a coloured ModernBadge. |
| Allowed changes | Visual properties (Fill, Color, Size, FontWeight, Align, VerticalAlign, radius, DropShadow, padding, gaps, LayoutMaxWidth, AlignInContainer, LayoutJustifyContent); App.Formulas palette values and new theme-token named formulas; adding HtmlViewer, ModernBadge, ModernAvatar controls; removing only the existing display-only controls they directly replace (plain hero/title ModernText, hand-built pill containers/texts, Image avatars) after moving any needed AccessibleLabel; wrapping existing content in a centred max-width container (reparenting within the same screen). |
| Preserve | Every behaviour formula (OnSelect, OnVisible, OnChange, Items, data filters, Patch/IfError flows, Navigate targets, Set/UpdateContext/ClearCollect), every data binding and named formula (`nfMyEmail`, `nfPrimaryContact`, `nfActiveAnnouncements`, `nfServicesWithIssues`, `nfMyAssets`), globals (`gblPortalUser`, `gblDenyReason`, `gblLastSignIn`, `gblTicketPrefill`, `gblFocusTicketNumber`, `gblKbFocusArticle`, `gblAccessRequestTicket`), collections/context vars (`colMyTickets`, `colMyAssets`, `colAnnouncements`, `locKbPublished`, all `loc*`), names of all interactive and data-bearing controls (inputs, buttons, galleries, links), gallery `Width: =<gallery>.TemplateWidth` bindings on template rows, existing breakpoints (480/760/960/1200), root scroll strategy, `_EditorState` order, `App.StartScreen`, `Theme`, accessibility labels/TabIndex on all retained and new controls (app currently passes accessibility checker and App Checker with zero issues and compiles with zero warnings - must stay so; no delegation warnings may be introduced, so HTML/badge formulas must reuse the existing delegable/cached sources). |
| Affected dependencies | Controls referenced by name from other controls (e.g. `txtS1HeroEyebrow.X`, gallery `.Selected`, `inpMyTSearch.Text`, `galKbArticles.TemplateWidth`) - any removed control must have no remaining references. Cross-screen: none beyond shared App.Formulas tokens (coordinator-owned). |
| Assumptions | HtmlViewer (Classic family, query identity `HtmlViewer`) supports inline CSS incl. linear-gradient, border-radius, box-shadow; no external fonts/scripts. ModernBadge, ModernAvatar available in this environment (from list_controls). Builders must describe them before use. |
| Evidence | Compile with zero errors/warnings; accessibility checker and App Checker zero issues; Studio sync matches local; all existing journeys (sign-in grant/deny, raise ticket, close/reopen ticket, KB read -> prefill ticket, status refresh, device -> report problem) unchanged in formulas. |

## Capability Inventory

| Requirement key | Original request clause | Capability family | Required outcome / scope | Required action(s) | Scenario(s) | Specialized contract mappings |
| --------------- | ----------------------- | ----------------- | ------------------------ | ------------------ | ----------- | ----------------------------- |
| R-HTML | "proper HTML based screens" | Static presentation | Every screen has an HtmlViewer gradient hero/banner with dynamic text bound to existing data; LoginScreen hero, AccessDenied status panel, ServiceStatus health banner and KB reader body are HTML. | N/A (presentation) | S-VIS-HERO | N/A |
| R-THEME | "themes" | Static presentation | Shared Midnight Aurora tokens in App.Formulas used by all screens; consistent card radius/shadow/page fill. | N/A | S-VIS-THEME | N/A |
| R-MODERN | "modern controls" | Static presentation | Status/priority/state/category pills are ModernBadge; user avatars are ModernAvatar; no classic controls added except HtmlViewer and existing Gallery/Image where no modern equivalent fits. | N/A | S-VIS-BADGE | N/A |
| R-CENTER | "centered texts as much as required" | Static presentation | Hero headlines, KPI values, empty states, receipts, login heading, access-denied panel centred; content column centred max 1200. | N/A | S-VIS-CENTER | N/A |
| R-POLISH | "polish the app" / "works good" | Preservation | All existing behaviour, bindings, accessibility and zero-diagnostic state preserved. | All existing actions unchanged | S-PRESERVE | N/A |
