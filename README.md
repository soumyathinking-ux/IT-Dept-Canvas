# IT Service Desk Portal (Power Platform solution)

A complete IT service desk built on Microsoft Power Platform, packaged as one Dataverse solution (`ITServiceDeskPortal`, publisher prefix `itd`). Employees use a responsive **canvas app** to raise tickets, read the knowledge base, check service health and see their devices. Agents and administrators work from a **model-driven console** (or the same console as screens inside the canvas app), an **admin agent** in Copilot Studio, and a **Power BI** report, while **Power Automate flows** enforce SLAs, keep data clean and notify the right people.

## What's in the solution

| Part | Folder | What it does |
| --- | --- | --- |
| Canvas app (employees) | [`canvas-app/`](canvas-app) | 12-screen all-in-one portal on Dataverse and SharePoint, with Entra ID sign-in checked against a Dataverse access list. Employees get self-service; service desk staff get the console's queue, ticket stages, rules, notes and administration as canvas screens; IT administrators also get an in-app chat with the admin agent. |
| Model-driven app (staff) | [`model-driven-app/`](model-driven-app) | IT Service Desk Console, built and published: three-area sitemap, 7 forms, a ticket lifecycle business process flow, 7 business rules, 18 views, 8 charts, a 6-tile operations dashboard, and agent and admin security roles. |
| Power Automate flows | [`flows/`](flows) | 12 solution-aware flows across Dataverse and SharePoint: ticket triage and SLA timers, breach escalation, status notices, auto-close of resolved tickets, outage announcement sync, warranty expiry alerts, sign-in lockout guard, a settings guard with audit, the three flows the admin agent calls, and the chat flow behind the in-app Admin Assistant. |
| Copilot Studio admin agent | [`copilot-agent/`](copilot-agent) | Classic, topic-based agent for IT admins. 17 hand-built topics for tickets, service status, knowledge base, devices, settings and summaries. Every change checks the admin role, asks for a yes and writes an audit record. It never deletes anything. |
| Power BI | [`powerbi/`](powerbi) | PBIP project: a star-schema semantic model (TMDL, 39 measures) and a 5-page report covering SLA, workload, assets, services and security. |
| Solution packages | [`solution/`](solution) | Importable solution zips: tables and environment variables, flows, and the agent. |
| Provisioning scripts | [`dataverse/`](dataverse), [`sharepoint/`](sharepoint) | Recreate every table, choice, role and SharePoint list from scratch, and export the solution. |

## How the parts fit together

```mermaid
flowchart LR
  E[Employees] -->|canvas app| DV[(Dataverse tables)]
  E -->|devices, announcements| SP[(SharePoint lists)]
  A[Agents & admins] -->|model-driven console| DV
  A -->|Teams chat| BOT[IT Admin Agent]
  A -->|Admin Assistant screen| CF[Agent chat flow]
  CF --> BOT
  BOT -->|Verify / Apply change / Summary| FL[Power Automate flows]
  FL --> DV
  FL --> SP
  FL -->|alerts| MAIL[Outlook]
  DV --> PBI[Power BI report]
  SP --> PBI
  FL -->|every admin change| AUD[(Audit Log)]
```

- **One source of truth.** Both apps, the agent, the flows and the report read the same Dataverse tables and SharePoint lists, so nothing is copied or synced between them.
- **Ready for other tenants.** Everything that changes per customer is an environment variable: SharePoint site and list IDs, portal URL, notification email domain and escalation contact. Connections go through connection references. Import the managed solution, set the variables and the connections, and it runs.
- **Governed changes.** Settings live in a Portal Settings table guarded by a flow, and every administrative change (from the console, the agent or a flow) lands in an append-only Audit Log. No role or agent topic can hard-delete tickets, articles, services or users.

## Screenshots

All data shown is sample data from a development environment.

| My tickets | Knowledge base |
|---|---|
| ![My tickets: open, resolved and all tabs with search and a ticket list](docs/screenshots/my-tickets.png) | ![Knowledge base: search, category filters and article list](docs/screenshots/knowledge-base.png) |
| **Service status** | **My devices** |
| ![Service status: overall health banner, per-service status and announcements](docs/screenshots/service-status.png) | ![My devices: device cards with status and warranty bars](docs/screenshots/my-devices.png) |
| **Admin assistant (IT administrators only)** | **Admin assistant on a phone** |
| ![Admin assistant: an IT administrator asks the IT Admin Agent for open tickets and SLA breaches inside the portal](docs/screenshots/admin-assistant.png) | ![Admin assistant at phone width: icon menu, wrapped suggestion chips and an icon-only Send and New chat](docs/screenshots/admin-assistant-phone.png) |
| **Service desk overview (staff)** | **Ticket queue (staff)** |
| ![Service desk overview: six KPI tiles with View links, plus open tickets by priority and category](docs/screenshots/service-desk-overview.jpg) | ![Ticket queue: eight saved filters with counts, search, and a ticket row with status, priority and SLA badges](docs/screenshots/service-desk-queue.jpg) |
| **Ticket with lifecycle stages (staff)** | **Administration (IT administrators)** |
| ![Ticket screen: header with badges, and the four lifecycle stages Triage, Investigate, Resolve and Close. Requester email blurred](docs/screenshots/service-desk-ticket.jpg) | ![Administration: users and access, service status, knowledge, portal settings, audit log and sign-in log tabs. Email blurred](docs/screenshots/service-desk-admin.jpg) |
| **Ticket queue on a phone** | **Dashboard on a phone** |
| ![Ticket queue at phone width: filters stacked, badges wrap onto a second line](docs/screenshots/service-desk-phone.jpg) | ![Dashboard at phone width: icon menu with every page in reach, KPI tiles two to a row and the ticket volume chart](docs/screenshots/dashboard-phone.jpg) |
| **Dashboard (everyone)** | **Ticket volume and status** |
| ![Dashboard: hero, period buttons for 7, 30 and 90 days and 12 months, and six KPI tiles](docs/screenshots/dashboard-overview.jpg) | ![Ticket volume combo chart (opened columns, resolved line, axes and gridlines) and a status donut with legend](docs/screenshots/dashboard-trend-status.jpg) |
| **Priority and SLA** | **Categories, services, devices and knowledge** |
| ![Clustered columns by priority, an SLA gauge and a met or breached stacked bar](docs/screenshots/dashboard-priority-sla.jpg) | ![Category bars, service health list, device fleet donut and knowledge article bars](docs/screenshots/dashboard-devices-kb.jpg) |
| **Twelve months by calendar month** | |
| ![Ticket volume over the last 12 calendar months, January to December](docs/screenshots/dashboard-12-months.jpg) | |

## Canvas app (employees)

### Screens

| Screen | What it does |
|--------|--------------|
| **LoginScreen** | Website-style landing page: hero, signed-in identity card, "Continue to portal". Checks the user against **IT Portal Users** and writes every attempt to **Sign-in Logs**. |
| **HomeScreen** | Personal dashboard: greeting, KPI tiles (open/resolved tickets, devices, services), pinned announcements, recent tickets, live service health and quick actions. |
| **AccessDeniedScreen** | Explains why access failed (not registered, disabled, locked). Lets the user submit an access request ticket and shows support contact details. |
| **NewTicketScreen** | Guided ticket form: category and priority pickers, affected device from the user's assets, inline validation, suggested knowledge articles that match the title, and a receipt with the generated ticket number. |
| **MyTicketsScreen** | Master–detail ticket tracker with Open / Resolved & Closed / All tabs, search by title or number, status and priority badges, and close or reopen actions for resolved tickets. |
| **KnowledgeBaseScreen** | Searchable, category-filtered article library with a reading pane, numbered steps and a "still need help?" link that prefills a ticket. |
| **ServiceStatusScreen** | Overall health banner, per-service status with messages, and active announcements. Refreshable. |
| **MyDevicesScreen** | Card grid of hardware assigned to the user, with in-repair and warranty-expired filters and "report a problem" on each device. |
| **AdminAssistantScreen** | IT administrators only. A chat with the IT Admin Agent inside the portal: suggestion chips, message history, Send and New chat. It calls the *ITSD Admin - Agent chat* flow, which checks the caller's admin role again before every message. The *Admin Assistant* link appears in every page's menu only for IT Administrators; anyone else who opens the screen sees an "administrators only" notice. |
| **DeskScreen** | Service desk staff (Service Desk Agent or IT Administrator) only. The console's home inside the canvas app: an **Overview** with six KPI tiles (open, waiting for triage, on hold, SLA breached, high and critical, resolved today) and open tickets by priority and category, plus a **Queue** with eight saved filters that mirror the console's views, search, and a row per ticket with status, priority and SLA badges. |
| **DeskTicketScreen** | Works one ticket through the same four stages as the console's business process flow (Triage, Investigate, Resolve, Close). Applies the console's 7 business rules in the screen (for example, Critical priority makes the description required; On Hold shows and requires a hold reason), shows the work notes, and writes every saved change to the **Audit Logs** table. |
| **DeskAdminScreen** | IT administrators only. Users and access (portal role and access status), service status, knowledge articles, portal settings, and read-only audit and sign-in logs, as in the console's Administration area. Every save writes an audit record. |
| **DashboardScreen** | Everyone who is signed in. A report-style dashboard with totals only: KPI tiles, ticket volume (columns and a resolved line), tickets by status, priority, SLA, category, service health, device fleet and knowledge. Period buttons for 7, 30 and 90 days and 12 calendar months. Data comes from the *ITSD - Dashboard summary* flow. |

#### Design ("Midnight Aurora" theme)

- Every screen opens with an HTML gradient hero (deep indigo to azure, built with `HtmlViewer`), with live data in it. Examples: the "Good morning, {name}" banner with ticket, service and device counts; ticket counts on My Tickets; device and warranty counts on My Devices.
- The Service Status banner changes gradient with overall health: green when everything is operational, amber when there are issues, red when there is a major outage.
- Knowledge articles render their steps as numbered circles in HTML.
- Status, priority, severity, category and role use `ModernBadge`; user photos use `ModernAvatar`.
- White elevated cards (16 px radius), a centred content column up to 1200 px, and centred headlines, KPIs, empty states and receipts.
- Theme tokens are named formulas in `App.Formulas`: palette, CSS gradient strings, radii, type scale and content width.

#### Design and quality

- One shared colour system as named formulas in `App.Formulas`.
- Modern (Fluent) controls and responsive auto-layout containers, at breakpoints 480, 760, 960 and 1200 px.
- Empty, loading and error states on every data surface.
- Accessible labels on every element, keyboard tab stops and readable screen names.
- Compiles with **zero errors and zero warnings**, and passes the App Checker and accessibility checker with no issues.
- No delegation warnings: per-user data is queried with delegable filters, and the small SharePoint lists are cached per screen.

### Service desk console inside the canvas app

The model-driven **IT Service Desk Console** stays as it is. The canvas app now carries the same staff work as canvas screens, so the solution also runs as one all-in-one canvas app:

| Console feature | In the canvas app |
| --- | --- |
| Operations dashboard | DeskScreen > Overview: KPI tiles and priority and category bars |
| Ticket views | DeskScreen > Queue: eight filters with live counts and search |
| Ticket form and lifecycle flow | DeskTicketScreen: Triage, Investigate, Resolve and Close stages, each complete when its fields are filled |
| 7 business rules | Applied in the screen's own formulas (required fields, shown and hidden fields, locks) |
| Areas and work notes | Notes list and add-note box on the ticket |
| Administration area and audit log | DeskAdminScreen: six tabs; every save writes to Audit Logs |

The *Service Desk* link appears in every page's menu only for Service Desk Agents and IT Administrators (`nfIsDeskStaff` in `App.Formulas`); the Administration tab needs an IT Administrator (`nfIsItAdmin`). Dataverse security roles still apply underneath. Ticket lists load up to the app's data row limit (500 by default) and the audit tab shows the latest 200 entries, which suits a desk of this size; a larger desk should move the queue filters to delegable server-side queries.

### Dashboard

A Power BI-style dashboard that every signed-in user can open from the *Dashboard* link in the menu.

- **Totals only.** No names, emails or ticket text appear. The *ITSD - Dashboard summary* flow (flow 13) checks that the caller is an active portal user and returns only each ticket's status, priority, category and dates, so the screen can't show anyone's tickets.
- **Real charts, no native chart controls.** Every chart is an SVG drawn by formulas and shown in an Image control, with axes, gridlines, data labels and legends: a combo chart (opened columns with a resolved line), donuts for status and device fleet, clustered columns for priority, a gauge plus a met or breached bar for SLA, and horizontal bars for categories and knowledge. KPI tiles, the hero and the service health list are HTML cards.
- **Periods.** 7, 30 and 90 days by day or week, and 12 months by calendar month. Each KPI shows the change against the previous period of the same length.
- **Phones.** The charts stack in one column and the KPI tiles go two to a row. The page menu turns into icons that size themselves to the screen width, so every page stays in reach on a phone.
- **Sample tickets.** The development environment holds 220 sample tickets spread over the last 12 months, all eight categories, four priorities and five statuses, with fictional requesters at `example.com`. They come from [`dataverse/sample-data/sample-tickets.js`](dataverse/sample-data/sample-tickets.js), which explains how to load them (with the triage flow turned off so no mail goes out) and how to find or remove them.

## Data model

### Dataverse

Solution `ITServiceDeskPortal`, publisher prefix `itd`.

| Table | Purpose | Key columns |
|-------|---------|-------------|
| IT Portal Users | Access list | Full Name, Email (alternate key), Portal Role, Access Status (Active/Disabled/Locked), Department, Job Title |
| Sign-in Logs | Audit trail of portal sign-ins | Email, Outcome (Granted/Denied), Reason, Attempted On |
| IT Tickets | Service requests and incidents | Ticket Number (autonumber `INC-000001`), Title, Description, Category, Priority, Ticket Status, Requester Email/Name, Resolution |
| Knowledge Articles | Self-help content | Title, Category, Summary, Content, Is Published |
| IT Services | Service health catalogue | Service Name, Service State, Status Message, Sort Order |
| Support Contacts | Service desk channels | Channel Name, Phone, Email, Support Hours, Is Primary |

Global choice **IT Category**: Hardware, Software, Network & Wi-Fi, Accounts & Access, Email & Calendar, Printing, Security, Other.

Security roles:

- **IT Portal User**: read the catalogue, KB and contacts; create and update their own tickets; write sign-in logs.
- **IT Portal Administrator**: full access to all portal tables.

### SharePoint (site root by default)

| List | Columns |
|------|---------|
| IT Announcements | Title, Body, Severity, PublishOn, ExpiresOn, IsPinned |
| IT Hardware Assets | Title (asset tag), DeviceType, Model, SerialNumber, AssignedToEmail, AssetStatus, PurchaseDate, WarrantyExpires |

### Added for the staff console and governance

Added by the model-driven app (additive, no existing column changes):

- **Ticket Notes** (`itd_ticketnote`): work-note timeline on a ticket (note type, body, time spent).
- On **IT Tickets**: Affected Service and Resolution Article lookups, SLA Due On, Hold Reason, Triage Complete, First Response On, Resolved On, Requester Confirmed Fix.
- On **Knowledge Articles**: Review Due On.

Governance tables: **Portal Settings** (key, value, type, description) and **Audit Log** (actor, action, target, old and new value, outcome, source).

Environment variables: `itd_SharePointSiteUrl`, `itd_AnnouncementsListId`, `itd_HardwareAssetsListId`, `itd_PortalAppUrl`, `itd_NotificationEmailDomain`, `itd_EscalationContactEmail`.

## Repository layout

```
canvas-app/        Power Apps YAML source for every screen, App.pa.yaml and editor state
model-driven-app/  App Spec (app-spec.json), generated design doc and form wireframes
flows/             Flow definitions (JSON), the generator that builds them and the solution, README
copilot-agent/     Topic YAML for the IT Admin Agent, its generator and import package
powerbi/           PBIP project: semantic model (TMDL) and report (PBIR), with generators
solution/          Importable solution zips
dataverse/         dv_auth.py (MSAL device-code auth), provision.py, export_solution.py
sharepoint/        provision_sp.py (Microsoft Graph)
docs/              Plan, per-screen specs and screenshots
```

## Deploying to a new environment

Prerequisites: Python 3.10+, `pip install msal requests`, and a Power Platform environment with Dataverse where you are a System Administrator or System Customizer.

1. **Create the Dataverse schema, roles and starter data.** This step is idempotent and safe to re-run.
   ```bash
   python dataverse/provision.py --url https://<org>.crm.dynamics.com --admin-email <you@company.com>
   ```
   Sign in with the device code it prints. `--admin-email` becomes the first IT Administrator in the access list. Add `--no-seed` to skip the starter services, articles and support contact.

2. **Create the SharePoint lists.**
   ```bash
   python sharepoint/provision_sp.py --site <tenant>.sharepoint.com:/sites/<site>
   ```
   Omit `--site` to use the tenant root site. Sample devices are assigned to `--owner-email`, or to the signed-in user if that is omitted.

3. **Create the canvas app.** Open a blank canvas app inside the `ITServiceDeskPortal` solution. Add these data sources:
   - Dataverse: IT Portal Users, Sign-in Logs, IT Tickets, Knowledge Articles, IT Services, Support Contacts.
   - SharePoint: IT Announcements, IT Hardware Assets.

   Then load the YAML from `canvas-app/` through a Canvas Authoring session. Or paste each screen's YAML into Studio (Tree view → right-click → *Paste code*). Paste `App.pa.yaml` formulas into `App.Formulas`.

4. **Grant access.**
   - Give employees the **IT Portal User** and **Basic User** security roles, plus read access to both SharePoint lists.
   - Give service desk staff **IT Portal Administrator**, and the model-driven console's **ITSD Service Desk Agent** or **ITSD IT Administrator** role.
   - Add each employee to **IT Portal Users** with Access Status = Active.

5. **Save, publish and share** the app.

6. **Import the rest of the solution** from [`solution/`](solution): the tables package, then the flows package, then the agent package. Set the environment variables and connection references when asked. Build the model-driven app from its spec, or import [`solution/ITServiceDeskPortal.zip`](solution/ITServiceDeskPortal.zip), which already holds it with its 7 business rules (see [`model-driven-app/README.md`](model-driven-app/README.md)), and open the Power BI project in Desktop to publish the report (see [`powerbi/README.md`](powerbi/README.md)).

### Moving between environments and selling the solution

After everything is imported and published, export the solution:

```bash
python dataverse/export_solution.py --url https://<org>.crm.dynamics.com            # unmanaged, for dev
python dataverse/export_solution.py --url https://<org>.crm.dynamics.com --managed  # managed, for customers
```

Give customers the **managed** zip only. It locks the components so they can't be edited, and every per-customer value is an environment variable they set on import. Then run step 2 in their tenant and point the connection references at their own connections.

## Notes

- **Passwords:** the portal never stores them. Identity comes from Microsoft Entra ID (`User().Email`). The Dataverse access list controls who gets in.
- **Starter data:** the support contact's phone number and hours, the knowledge articles and the sample devices (serials prefixed `SAMPLE-`) are starter content. Replace them with your organisation's real details before go-live.

## Author

Built by **Soumyadeep Sarkar**. Connect on [LinkedIn](https://www.linkedin.com/in/soumyadeep-sarkar-b6a784b6) or [GitHub](https://github.com/soumyathinking-ux).

## License

All rights reserved. See [LICENSE](LICENSE) for terms.
