# IT Service Desk Portal (Power Apps canvas app)

A responsive self-service IT portal for employees, built as a Power Apps canvas app on **Dataverse** and **SharePoint lists**. Users sign in with their Microsoft work account, are checked against a Dataverse access list, and can raise and track tickets, read knowledge articles, check service health and see the hardware assigned to them.

The app source is kept as Power Apps YAML (`.pa.yaml`). Provisioning scripts recreate every table, choice, security role and SharePoint list it uses.

## Screenshots

All data shown is sample data from a development environment.

| My tickets | Knowledge base |
|---|---|
| ![My tickets: open, resolved and all tabs with search and a ticket list](docs/screenshots/my-tickets.png) | ![Knowledge base: search, category filters and article list](docs/screenshots/knowledge-base.png) |
| **Service status** | **My devices** |
| ![Service status: overall health banner, per-service status and announcements](docs/screenshots/service-status.png) | ![My devices: device cards with status and warranty bars](docs/screenshots/my-devices.png) |

## Screens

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

Design ("Midnight Aurora" theme):

- Every screen opens with an HTML gradient hero (deep indigo to azure, built with `HtmlViewer`), with live data in it. Examples: the "Good morning, {name}" banner with ticket, service and device counts; ticket counts on My Tickets; device and warranty counts on My Devices.
- The Service Status banner changes gradient with overall health: green when everything is operational, amber when there are issues, red when there is a major outage.
- Knowledge articles render their steps as numbered circles in HTML.
- Status, priority, severity, category and role use `ModernBadge`; user photos use `ModernAvatar`.
- White elevated cards (16 px radius), a centred content column up to 1200 px, and centred headlines, KPIs, empty states and receipts.
- Theme tokens are named formulas in `App.Formulas`: palette, CSS gradient strings, radii, type scale and content width.

Design and quality:

- One shared colour system as named formulas in `App.Formulas`.
- Modern (Fluent) controls and responsive auto-layout containers, at breakpoints 480, 760, 960 and 1200 px.
- Empty, loading and error states on every data surface.
- Accessible labels on every element, keyboard tab stops and readable screen names.
- Compiles with **zero errors and zero warnings**, and passes the App Checker and accessibility checker with no issues.
- No delegation warnings: per-user data is queried with delegable filters, and the small SharePoint lists are cached per screen.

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

## Repository layout

```
canvas-app/       Power Apps YAML source for every screen, App.pa.yaml and editor state
dataverse/        dv_auth.py (MSAL device-code auth), provision.py, export_solution.py
sharepoint/       provision_sp.py (Microsoft Graph)
docs/plan/        Requirements, implementation plan and per-screen specs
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
   - Give service desk staff **IT Portal Administrator**.
   - Add each employee to **IT Portal Users** with Access Status = Active.

5. **Save, publish and share** the app.

### Moving between environments

After saving and publishing the app, export the solution:

```bash
python dataverse/export_solution.py --url https://<org>.crm.dynamics.com            # unmanaged, for dev
python dataverse/export_solution.py --url https://<org>.crm.dynamics.com --managed  # managed, for test/prod
```

The zip is written to `solution/`. Import it in the target environment, then run step 2 there and re-point the SharePoint connections to that site.

## Notes

- **Passwords:** the portal never stores them. Identity comes from Microsoft Entra ID (`User().Email`). The Dataverse access list controls who gets in.
- **Starter data:** the support contact's phone number and hours, the knowledge articles and the sample devices (serials prefixed `SAMPLE-`) are starter content. Replace them with your organisation's real details before go-live.

## Author

Built by **Soumyadeep Sarkar**. Connect on [LinkedIn](https://www.linkedin.com/in/soumyadeep-sarkar-b6a784b6) or [GitHub](https://github.com/soumyathinking-ux).

## License

All rights reserved. See [LICENSE](LICENSE) for terms.
