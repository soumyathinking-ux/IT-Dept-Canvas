# Power Automate flows

Thirteen cloud flows that run the IT Service Desk behind the canvas app. They all live in the **IT Service Desk Portal** solution (`ITServiceDeskPortal`, publisher prefix `itd`) and use solution-aware connection references and environment variables, so the same zip moves cleanly from dev to test to prod.

They cover both data stores the portal uses:

- **Dataverse:** tickets, portal users, sign-in logs, IT services, knowledge articles, support contacts, plus two new tables, `itd_auditlog` and `itd_portalsetting`.
- **SharePoint:** the *IT Announcements* and *IT Hardware Assets* lists.

## The flows and the problem each one solves

| # | Flow | Trigger | Store | Business problem it solves |
|---|------|---------|-------|----------------------------|
| 1 | ITSD - Ticket triage and SLA | Ticket created | Dataverse | New tickets had no target date, so nobody knew what was late. Stamps an SLA due date from the priority (hours come from portal settings), acknowledges the requester and pages the service desk at once for High and Critical tickets. |
| 2 | ITSD - SLA breach escalation | Hourly | Dataverse | Breached tickets sat quietly in the queue. Any open ticket past its SLA moves up one priority level, gets a fresh SLA window and lands in one digest mail to the service desk. |
| 3 | ITSD - Ticket status notices | Ticket status changed | Dataverse | Requesters chased the desk for updates. Sends a clear mail when a ticket goes In Progress, Resolved (with the resolution and how to reopen) or Closed. |
| 4 | ITSD - Auto-close resolved tickets | Daily 02:00 IST | Dataverse | Resolved tickets stayed open for ever and inflated the backlog. Closes tickets left Resolved longer than `AutoClose.Days` and notes why on the ticket. |
| 5 | ITSD - Outage announcement sync | Service state changed | Dataverse + SharePoint | Staff only learned about outages from colleagues. Posts a pinned SharePoint banner (Critical or Advisory) when a service degrades, and unpins it with a "back to normal" notice when it recovers. |
| 6 | ITSD - Warranty expiry watch | Monday 09:00 IST | SharePoint + Dataverse | Devices dropped out of warranty without anyone noticing. Raises one Low hardware ticket per asset nearing warranty end (no duplicates) and sends a weekly digest. |
| 7 | ITSD - Sign-in lockout guard | Denied sign-in logged | Dataverse | Repeated failed sign-ins went unnoticed. Locks the portal user after `Lockout.Threshold` denials inside `Lockout.WindowMinutes`, audits it and alerts the desk. |
| 8 | ITSD - Portal settings guard | Daily, and once when turned on | Dataverse | Flows broke if someone deleted a setting. Restores any missing default setting (SLA hours, auto-close days, lockout limits, allowed mail domain). |
| 9 | ITSD Admin - Verify administrator | Called by the Copilot Studio admin agent | Dataverse | The agent must never act for a non-admin. Confirms the caller is an active IT Administrator in the portal access list. |
| 10 | ITSD Admin - Apply change | Called by the Copilot Studio admin agent | Dataverse + SharePoint | One audited, admin-checked door for every change the agent can make: ticket priority, status, reassignment and bulk-close; service state; knowledge article publish, update and retire; device assign and return; portal settings. No deletes. |
| 11 | ITSD Admin - Get summary | Called by the Copilot Studio admin agent | Dataverse | Gives admins open tickets, SLA breaches, workload by owner and current settings on request. |
| 12 | ITSD Admin - Agent chat | Called by the canvas app's Admin Assistant screen (Power Apps V2) | Dataverse + Copilot Studio | Lets admins chat with the IT Admin Agent inside the portal. Checks the caller is an active IT Administrator, sends the message to the agent with *Execute Agent and wait*, and returns the reply and conversation id to the app. |
| 13 | ITSD - Dashboard summary | Called by the canvas app's Dashboard screen (Power Apps V2) | Dataverse | Everyone can see how the desk is doing without seeing anyone's tickets. Checks the caller is an active portal user and returns only status, priority, category and dates for the dashboard charts. |

## Design choices

- **Settings, not hard-coding.** SLA hours, auto-close days, warranty warning days, lockout limits and the escalation contact live in the `itd_portalsetting` table. Admins change them from the agent without editing a flow.
- **Audit everything.** Every change a flow or the agent makes writes a row to `itd_auditlog` with who, what, old value, new value, source and outcome.
- **Fail loudly.** Each flow wraps its work in a Try scope. The Catch scope writes a *Failed* audit row and ends the run as failed, so problems show up in run history and in the audit table.
- **Safe mail.** `Notifications.AllowedDomain` stops any flow from mailing addresses outside the organisation.
- **Solution-aware.** Connection references `itd_dataverseconnection`, `itd_sharepointconnection`, `itd_office365outlookconnection`, `itd_copilotstudioconnection`; environment variables `itd_SharePointSiteUrl`, `itd_AnnouncementsListId`, `itd_HardwareAssetsListId`, `itd_PortalAppUrl`, `itd_NotificationEmailDomain`, `itd_EscalationContactEmail`. Every value that changes per customer is an environment variable, so a buyer sets their own on import; the settings guard seeds the notification domain and escalation contact from them.

## Files

- `definitions/` holds the exported flow definitions (`NN-Name.json`).
- `src/` holds the Python that generates them and packs the solution:
  - `flowlib.py`: shared building blocks (Dataverse, SharePoint and Outlook actions, settings lookup, audit, Try/Catch).
  - `flows.py`: flows 1 to 8. `admin_flows.py`: flows 9 to 11. Flow 12 was built in the maker portal; its exported definition is in `definitions/`.
  - `build_solution.py`: writes an unmanaged solution zip with the tables, environment variables, connection references and flows.

```bash
cd flows/src
python3 flows.py                    # regenerate ../definitions
python3 build_solution.py flows     # writes src/out/ITServiceDeskPortal_flows.zip
```

Import the zip from **Solutions > Import solution** and map the three connections when asked.
