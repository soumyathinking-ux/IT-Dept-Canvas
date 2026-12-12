# IT Service Desk Console (model-driven app)

The staff-facing half of the IT Service Desk solution. Employees use the **IT Dept canvas app** to raise and follow their own tickets; service desk agents and IT administrators use this **model-driven app** to work the queue, run the service status page, keep the knowledge base current and administer the portal. Both apps sit on the same Dataverse tables in the `ITServiceDeskPortal` solution, so nothing is copied or synced between them.

The whole app is defined in [`app-spec.json`](app-spec.json) and built by Microsoft's model-apps builder, so it can be rebuilt identically in any environment. [`model-app-plan.md`](model-app-plan.md) is the generated design document (jobs, surfaces, data model, access model) and [`preview.txt`](preview.txt) shows every form as a wireframe.

## Status

Built and published in the development environment on 13 December 2026. The builder reported 0 errors and verified 246 of 246 items; the 7 business rules were then created with [`create-business-rules.js`](create-business-rules.js) and are all active. The full solution, console included, is exported to [`../solution/ITServiceDeskPortal.zip`](../solution/ITServiceDeskPortal.zip). The new forms are the default main form on six tables, and new knowledge articles default to Published = Yes in this environment.

| | |
| --- | --- |
| ![Operations dashboard](../docs/console/mdc-01-dashboard.jpg) | ![Ticket queues](../docs/console/mdc-02-views.jpg) |
| Service Desk Operations dashboard | The ticket queues (views) |
| ![Ticket form](../docs/console/mdc-03-ticket-form.jpg) | ![Lifecycle bar](../docs/console/mdc-04-process-bar.jpg) |
| Ticket (Service Desk) form | IT Ticket Lifecycle stage bar |
| ![Triage stage](../docs/console/mdc-05-triage-stage.jpg) | ![Business rule](../docs/console/mdc-06-rule-critical.jpg) |
| Triage stage with its required steps | Critical priority makes Description required |
| ![Administration](../docs/console/mdc-08-administration.jpg) | ![Audit log](../docs/console/mdc-09-audit-log.jpg) |
| Administration area | Read-only audit log |

## The business problem

A service desk lives or dies on three things: nothing breaches its SLA unnoticed, every ticket is handled the same way, and every admin change can be traced. The canvas app is built for employees on a phone; agents need dense queues, a guided process, enforced data quality and a proper audit trail. That is what this app adds.

## What is in it

### Navigation (sitemap)

| Area | Group | Pages |
| --- | --- | --- |
| Service Desk | Overview | Operations Dashboard |
| | Work | Tickets, Ticket Notes |
| Knowledge & Services | Knowledge | Knowledge Articles |
| | Services | IT Services, Support Contacts |
| Administration | Access | Portal Users, Sign-in Logs |
| | Governance | Portal Settings, Audit Log |

### Data model changes (additive only)

The app reuses the eight existing tables and adds:

- **Ticket Note** (`itd_ticketnote`), a new table for the ticket's work-note timeline: note type (Internal note, Requester update, Escalation, Vendor contact), body and time spent.
- On **Ticket**: Affected Service (lookup to IT Service), Resolution Article (lookup to Knowledge Article), Hold Reason, Triage Complete, First Response On, Resolved On and Requester Confirmed Fix.
- On **Knowledge Article**: Review Due On (date only).

### Ticket lifecycle business process flow

`IT Ticket Lifecycle` puts a stage bar across every ticket:

| Stage | Steps |
| --- | --- |
| Triage | Category*, Priority*, Affected service, Triage complete* |
| Investigate | First response sent*, Status, Hold reason |
| Resolve | Resolution*, Knowledge article used, Resolved on* |
| Close | Requester confirmed fix* |

`*` required to move on. Linking the knowledge article that fixed a ticket shows which articles actually resolve problems (see the article form's "Used to Resolve" tab).

### Business rules (no code)

| Table | Rule |
| --- | --- |
| Ticket | Critical tickets need a description |
| Ticket | Resolved tickets need a resolution and a resolved-on date |
| Ticket | Closed tickets are locked: priority, category and affected service can't change |
| Ticket | Show hold reason when on hold: Hold Reason shows and is required while the ticket is On Hold |
| Ticket | Hide hold reason when not on hold: Hold Reason is hidden and optional otherwise |
| IT Service | Any state other than Operational needs a status message (it is the outage banner) |
| Knowledge Article | Published articles need a summary and a review date |

### Forms

- **Ticket (Service Desk)**: Summary tab (60/40: ticket and requester on the left, triage and SLA on the right), Resolution tab, Work Notes tab with the notes timeline, collapsed Audit tab.
- **Knowledge Article (Editor)**: content beside publishing controls, plus the tickets the article resolved.
- **IT Service (Status)**: state and banner text, plus open tickets against the service.
- **Portal User (Admin)**, **Portal Setting**, **Ticket Note**.
- **Audit Entry (Read-only)**: every field locked, because the audit log is append-only and written by flows.

### Views and charts

18 views, including Open Tickets (soonest SLA first), My Open Tickets, SLA Breached Tickets, High and Critical Open Tickets, Tickets On Hold, Resolved This Week, Services With Issues, Disabled or Locked Users, Denied Sign-ins (Last 7 Days) and Audit Trail. 8 charts: tickets by priority, status, category and hold reason; services by state; articles by category; sign-ins by outcome; users by portal role.

### Operations dashboard

A classic dashboard for the shift lead: open tickets by priority and by category, the SLA-breached list, service health, why tickets are on hold, and my open tickets.

### Security roles

| Role | Can | Can't |
| --- | --- | --- |
| ITSD Service Desk Agent | Create and work tickets (org-wide), assign them, keep work notes, draft articles, read services, contacts, users and settings | Change users or settings, read audit or sign-in logs, delete anything |
| ITSD IT Administrator | Everything an agent can, plus run service status, publish and retire articles, manage portal users, change settings, read the audit trail and sign-in logs, delete work notes | Edit or delete audit entries, hard-delete tickets, articles, services or users, change Dataverse roles or the solution |

Both roles get the app and the business process flow. No role can delete a ticket, an article, a service or a user: tickets are closed, articles retired and users disabled, which keeps reporting honest. This matches the rules the admin agent follows.

## Building it

To rebuild it in another environment (or import `solution/ITServiceDeskPortal.zip` instead), sign in with the Power Platform CLI and run the builder:

```bash
pac auth create --environment https://orgfc716184.crm.dynamics.com
PLUGIN=<path to the model-apps plugin>
node "$PLUGIN/scripts/build-model-app.js" --env https://orgfc716184.crm.dynamics.com --spec @app-spec.json            # dry run, read the plan
node "$PLUGIN/scripts/build-model-app.js" --env https://orgfc716184.crm.dynamics.com --spec @app-spec.json --apply --verify --publish
```

The build is idempotent: existing tables and columns are reused, and the new table, columns, forms, views, charts, rules, process flow, dashboard, roles and app are added to the `ITServiceDeskPortal` solution, so the next managed export carries the app with everything else.

### Business rules where the builder can't create them

The builder writes business rules only through the `CreateProcessWithWfomJson` Web API action. Some environments don't declare that action in their `$metadata`; there the call fails with HTTP 400 `0x80040216` ("An unexpected error occurred"), and the builder skips all 7 rules with a warning and builds everything else. `orgfc716184` is one of them.

[`create-business-rules.js`](create-business-rules.js) creates the same 7 rules from `app-spec.json` another way: as classic business-rule workflows (category 2) written in workflow XAML, the format the environment's own working rules are stored in. Each rule is added to the `ITServiceDeskPortal` solution and activated, and Dataverse compiles the form script on activation. Rules that already exist are skipped, so it is safe to re-run. It handles what this spec uses: one condition per rule (`Equals` or `DoesNotEqual`), and set-required, lock and show/hide actions.

[`test-rules.js`](test-rules.js) runs each activated rule's compiled script against a mock form, with the condition met and not met (13 checks).

```powershell
$env:DV_ORG = "https://orgfc716184.crm.dynamics.com"
$env:DV_TOKEN = az account get-access-token --resource $env:DV_ORG --query accessToken -o tsv
node create-business-rules.js app-spec.json        # add --dry to preview
node test-rules.js
```

The rules were also checked on the live forms (Ticket (Service Desk), IT Service (Status), Knowledge Article (Editor)), without saving records. As in the spec, a rule has no "otherwise" branch: an action stays applied until the form reloads, except the hold-reason pair, which undo each other. A rule only runs on forms that hold all of its fields; the tables' default "Information" forms hold none of them.

## Design notes

- The dashboard is a classic dashboard on purpose, because a classic one was asked for. The builder would otherwise suggest a generative page for it.
- "SLA Breached" is unresolved tickets whose SLA due time is already in the past.
- Ticket assignment uses the standard Owner field, the same field the admin agent's "Reassign ticket" topic and the flows change.
