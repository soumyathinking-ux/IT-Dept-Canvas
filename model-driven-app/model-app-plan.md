# IT Service Desk Console — design

Back-office console for the IT service desk: work the ticket queue, keep the knowledge base and service status current, and administer the portal.

**Routing description:** For IT service desk agents and IT administrators. Covers ticket triage through closure with work notes and SLA tracking, knowledge articles, IT service status, support contacts, portal users, portal settings, sign-in history and the audit log. It is the staff-facing console over the same Dataverse tables as the employee-facing IT Dept canvas app; employees raise and follow their own tickets in the canvas app, not here. Hardware devices live in SharePoint and are not managed in this app.

Generated from `app-spec.json` by `scripts/write-app-spec-doc.js`. **Regenerate rather than
hand-edit** — `app-spec.json` is the source of truth, so a manual edit here is lost on the next
run and silently disagrees with what actually builds.

## Environment

| Setting | Value |
|---|---|
| Solution | ITServiceDeskPortal |
| Publisher prefix | itd |
| App unique name | itd_ITServiceDeskConsole |

## Jobs to be done

| Persona | Job to be done | Surfaces that satisfy it |
|---|---|---|
| ITSD Service Desk Agent | Work the ticket queue from triage to closure | Open Tickets, My Open Tickets, SLA Breached Tickets, Ticket (Service Desk), Service Desk Operations |
| ITSD Service Desk Agent | Keep work notes on tickets | Ticket Notes Timeline, Ticket Note |
| ITSD Service Desk Agent | Draft knowledge articles | Published Articles, Draft and Retired Articles, Knowledge Article (Editor) |
| ITSD Service Desk Agent | Check service status and contacts | Service Status Board, Support Contact Directory |
| ITSD IT Administrator | Oversee and reassign the queue | Service Desk Operations, High and Critical Open Tickets, Tickets On Hold, Resolved This Week, Ticket (Service Desk) |
| ITSD IT Administrator | Run the service status page | Service Status Board, Services With Issues, IT Service (Status) |
| ITSD IT Administrator | Publish and retire knowledge | Published Articles, Draft and Retired Articles, Knowledge Article (Editor) |
| ITSD IT Administrator | Manage portal access | Portal Users by Role, Disabled or Locked Users, Portal User (Admin), Denied Sign-ins (Last 7 Days) |
| ITSD IT Administrator | Change settings and review the audit trail | Portal Configuration, Portal Setting, Audit Trail, Audit Entry (Read-only) |

**Deliberately out of scope**

- ITSD Service Desk Agent — Changing portal users, roles or settings: IT Administrators only
- ITSD Service Desk Agent — Reading the audit or sign-in logs
- ITSD Service Desk Agent — Deleting any record: tickets are closed, articles retired
- ITSD IT Administrator — Editing or deleting audit entries: the log is append-only and written by flows
- ITSD IT Administrator — Hard-deleting tickets, articles, services or users: close, retire or disable instead
- ITSD IT Administrator — Changing Dataverse security roles or the solution itself

## Data model

### Ticket `itd_ticket` _(existing table — reused, not created)_

An IT support request raised by an employee, from intake through triage, investigation, resolution and closure.

| Column | Type | Notes |
|---|---|---|
| Title | Text | primary name |
| Ticket Number | Text | — |
| Category | Choice | choices: Hardware, Software, Network, Access, Email, Printing, Security, Other |
| Priority | Choice | choices: Low, Medium, High, Critical |
| Status | Choice | choices: New, In Progress, On Hold, Resolved, Closed |
| Description | Memo | — |
| Requester Name | Text | — |
| Requester Email | Text | — |
| SLA Due On | DateTime | — |
| Resolution | Memo | — |
| Hold Reason | Choice | choices: Awaiting requester, Awaiting vendor, Awaiting parts, Scheduled change |
| Triage Complete | Boolean | — |
| First Response On | DateTime | — |
| Resolved On | DateTime | — |
| Requester Confirmed Fix | Boolean | — |

### Ticket Note `itd_ticketnote`

A work note on a ticket: internal investigation steps, updates sent to the requester, and escalations, kept as a timeline.

| Column | Type | Notes |
|---|---|---|
| Subject | Text | primary name |
| Note Type | Choice | choices: Internal note, Requester update, Escalation, Vendor contact |
| Body | Memo | — |
| Time Spent (Minutes) | Integer | — |

### Knowledge Article `itd_knowledgearticle` _(existing table — reused, not created)_

A self-help or agent how-to article shown in the portal's knowledge base once published.

| Column | Type | Notes |
|---|---|---|
| Title | Text | primary name |
| Category | Choice | choices: Hardware, Software, Network, Access, Email, Printing, Security, Other |
| Summary | Text | — |
| Content | Memo | — |
| Published | Boolean | — |
| Review Due On | DateTime | — |

### IT Service `itd_itservice` _(existing table — reused, not created)_

A business service the desk supports (email, VPN, Wi-Fi...). Its state drives the portal's service status page and outage banner.

| Column | Type | Notes |
|---|---|---|
| Service | Text | primary name |
| Service State | Choice | choices: Operational, Degraded, Partial Outage, Major Outage, Under Maintenance |
| Status Message | Text | — |
| Sort Order | Integer | — |

### Support Contact `itd_supportcontact` _(existing table — reused, not created)_

How employees reach the desk: phone, email and hours, with one primary contact.

| Column | Type | Notes |
|---|---|---|
| Name | Text | primary name |
| Email | Text | — |
| Phone | Text | — |
| Hours | Text | — |
| Primary Contact | Boolean | — |

### Portal User `itd_portaluser` _(existing table — reused, not created)_

An employee allowed into the IT portal, with their portal role and whether access is active, disabled or locked.

| Column | Type | Notes |
|---|---|---|
| Full Name | Text | primary name |
| Email | Text | — |
| Department | Text | — |
| Job Title | Text | — |
| Portal Role | Choice | choices: Employee, Service Desk Agent, IT Administrator |
| Access Status | Choice | choices: Active, Disabled, Locked |

### Sign-in Log `itd_signinlog` _(existing table — reused, not created)_

Every portal sign-in attempt, granted or denied, for access reviews and lock-out investigations.

| Column | Type | Notes |
|---|---|---|
| Name | Text | primary name |
| Email | Text | — |
| Attempted On | DateTime | — |
| Outcome | Choice | choices: Granted, Denied |
| Reason | Text | — |

### Audit Log `itd_auditlog` _(existing table — reused, not created)_

Append-only record of every administrative change made through the portal, the admin agent or the flows: who, what, old and new value.

| Column | Type | Notes |
|---|---|---|
| Name | Text | primary name |
| Action | Text | — |
| Actor Email | Text | — |
| Target Table | Text | — |
| Target Record | Text | — |
| Old Value | Memo | — |
| New Value | Memo | — |
| Outcome | Text | — |
| Source | Text | — |

### Portal Setting `itd_portalsetting` _(existing table — reused, not created)_

A named configuration value (SLA hours per priority, escalation contact, notification domain) read by the app and flows.

| Column | Type | Notes |
|---|---|---|
| Key | Text | primary name |
| Value | Text | — |
| Value Type | Text | — |
| Description | Memo | — |

### Relationships

| Kind | From | To | Lookup | Label |
|---|---|---|---|---|
| 1:N | itd_ticket | itd_ticketnote | itd_TicketId | Ticket |
| 1:N | itd_itservice | itd_ticket | itd_AffectedServiceId | Affected Service |
| 1:N | itd_knowledgearticle | itd_ticket | itd_ResolutionArticleId | Resolution Article |

## Surfaces

### Generative pages

> ⚠ No generative pages. Per the genpage-first policy, any non-record surface — an overview or
> landing page, a dashboard, an analytics view, a guided/wizard flow — should be a generative
> page rather than a classic dashboard. If this app genuinely has only record CRUD, that's
> fine; otherwise a surface is missing.

### Forms

| Form | Table | Type | Layout | Sub-grids |
|---|---|---|---|---|
| Ticket (Service Desk) | itd_ticket | Main | explicit (4 tabs) | itd_ticketnote (tab tab_notes) |
| Ticket Note | itd_ticketnote | Main | explicit (1 tab) | — |
| Knowledge Article (Editor) | itd_knowledgearticle | Main | explicit (2 tabs) | itd_ticket (tab tab_usage) |
| IT Service (Status) | itd_itservice | Main | explicit (2 tabs) | itd_ticket (tab tab_impact) |
| Portal User (Admin) | itd_portaluser | Main | explicit (1 tab) | — |
| Audit Entry (Read-only) | itd_auditlog | Main | explicit (1 tab) | — |
| Portal Setting | itd_portalsetting | Main | explicit (1 tab) | — |

### Views

| View | Table | Columns | Filters | Sort |
|---|---|---|---|---|
| Open Tickets | itd_ticket | itd_ticketnumber, itd_name, itd_priority, itd_ticketstatus, itd_category, itd_affectedserviceid, ownerid, itd_sladueon | itd_ticketstatus not-in Resolved/Closed | itd_sladueon asc |
| My Open Tickets | itd_ticket | itd_ticketnumber, itd_name, itd_priority, itd_ticketstatus, itd_requestername, itd_sladueon | ownerid eq-userid; itd_ticketstatus not-in Resolved/Closed | itd_sladueon asc |
| SLA Breached Tickets | itd_ticket | itd_ticketnumber, itd_name, itd_priority, itd_ticketstatus, ownerid, itd_sladueon | itd_sladueon last-x-years 10; itd_ticketstatus not-in Resolved/Closed | itd_sladueon asc |
| High and Critical Open Tickets | itd_ticket | itd_ticketnumber, itd_name, itd_priority, itd_ticketstatus, itd_affectedserviceid, ownerid, itd_sladueon | itd_priority in High/Critical; itd_ticketstatus not-in Resolved/Closed | itd_priority desc, itd_sladueon asc |
| Tickets On Hold | itd_ticket | itd_ticketnumber, itd_name, itd_holdreason, ownerid, modifiedon | itd_ticketstatus eq On Hold | modifiedon asc |
| Resolved This Week | itd_ticket | itd_ticketnumber, itd_name, itd_requesterconfirmed, itd_resolvedon, ownerid | itd_ticketstatus eq Resolved; itd_resolvedon this-week | itd_resolvedon desc |
| Ticket Notes Timeline | itd_ticketnote | itd_name, itd_notetype, itd_timespentminutes, createdby, createdon | — | createdon desc |
| Published Articles | itd_knowledgearticle | itd_name, itd_category, itd_summary, itd_reviewdueon, modifiedon | itd_ispublished eq 1 | itd_name asc |
| Draft and Retired Articles | itd_knowledgearticle | itd_name, itd_category, itd_summary, modifiedon | itd_ispublished eq 0 | modifiedon desc |
| Service Status Board | itd_itservice | itd_name, itd_servicestate, itd_statusmessage, itd_sortorder, modifiedon | — | itd_sortorder asc |
| Services With Issues | itd_itservice | itd_name, itd_servicestate, itd_statusmessage, modifiedon | itd_servicestate ne Operational | itd_servicestate desc |
| Support Contact Directory | itd_supportcontact | itd_name, itd_email, itd_phone, itd_hours, itd_isprimary | — | itd_isprimary desc |
| Portal Users by Role | itd_portaluser | itd_name, itd_email, itd_department, itd_portalrole, itd_accessstatus | — | itd_portalrole desc, itd_name asc |
| Disabled or Locked Users | itd_portaluser | itd_name, itd_email, itd_portalrole, itd_accessstatus, modifiedon | itd_accessstatus in Disabled/Locked | modifiedon desc |
| Denied Sign-ins (Last 7 Days) | itd_signinlog | itd_email, itd_attemptedon, itd_reason | itd_outcome eq Denied; itd_attemptedon last-seven-days | itd_attemptedon desc |
| All Sign-in Attempts | itd_signinlog | itd_email, itd_outcome, itd_reason, itd_attemptedon | — | itd_attemptedon desc |
| Audit Trail | itd_auditlog | createdon, itd_actoremail, itd_action, itd_targettable, itd_targetrecord, itd_outcome, itd_source | — | createdon desc |
| Portal Configuration | itd_portalsetting | itd_name, itd_value, itd_valuetype, modifiedon, modifiedby | — | itd_name asc |

### Charts

| Chart | Table | Type | Measure | Grouped by |
|---|---|---|---|---|
| Open Tickets by Priority | itd_ticket | Pie | count | itd_priority |
| Tickets by Status | itd_ticket | Column | count | itd_ticketstatus |
| Tickets by Category | itd_ticket | Bar | count | itd_category |
| On Hold by Reason | itd_ticket | Pie | count | itd_holdreason |
| Services by State | itd_itservice | Bar | count | itd_servicestate |
| Articles by Category | itd_knowledgearticle | Pie | count | itd_category |
| Sign-ins by Outcome | itd_signinlog | Column | count | itd_outcome |
| Users by Portal Role | itd_portaluser | Pie | count | itd_portalrole |

### Classic dashboards

| Dashboard | Tiles |
|---|---|
| Service Desk Operations | 6 |

## Navigation

- **Service Desk**
  - Overview
    - Operations Dashboard → dashboard `Service Desk Operations`
  - Work
    - Tickets → table `itd_ticket` — icon: the table's own
    - Ticket Notes → table `itd_ticketnote` — icon: the table's own
- **Knowledge & Services**
  - Knowledge
    - Knowledge Articles → table `itd_knowledgearticle` — icon: the table's own
  - Services
    - IT Services → table `itd_itservice` — icon: the table's own
    - Support Contacts → table `itd_supportcontact` — icon: the table's own
- **Administration**
  - Access
    - Portal Users → table `itd_portaluser` — icon: the table's own
    - Sign-in Logs → table `itd_signinlog` — icon: the table's own
  - Governance
    - Portal Settings → table `itd_portalsetting` — icon: the table's own
    - Audit Log → table `itd_auditlog` — icon: the table's own

## Security

### Role: ITSD Service Desk Agent

The app is granted to this role, so it opens for this persona.

| Table | Access | Scope |
|---|---|---|
| itd_ticket | read, create, write, append, appendTo, assign | organization |
| itd_itservice | read, appendTo | organization |
| itd_knowledgearticle | read, appendTo, create, write | organization |
| itd_ticketnote | read, create, write, append | organization |
| itd_supportcontact | read | organization |
| itd_portaluser | read | organization |
| itd_portalsetting | read | organization |

### Role: ITSD IT Administrator

The app is granted to this role, so it opens for this persona.

| Table | Access | Scope |
|---|---|---|
| itd_ticket | read, create, write, append, appendTo, assign, share | organization |
| itd_ticketnote | read, create, write, append, delete | organization |
| itd_itservice | read, create, write, appendTo | organization |
| itd_supportcontact | read, create, write | organization |
| itd_knowledgearticle | read, create, write, appendTo | organization |
| itd_portaluser | read, create, write | organization |
| itd_signinlog | read | organization |
| itd_portalsetting | read, write | organization |
| itd_auditlog | read | organization |
