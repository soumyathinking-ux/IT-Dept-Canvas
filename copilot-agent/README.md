# IT Admin Agent (classic Copilot Studio)

A hand-built, topic-based Copilot Studio agent that lets IT Administrators run the service desk back office in plain language, without opening the portal. Generative answers and generative orchestration are off: every conversation follows a topic that was designed and reviewed, so the agent can only do what is listed here.

## The business problem

Admins handle a steady stream of small, repetitive changes: bump a ticket to Critical, reassign it, close the resolved backlog, flag an outage, retire an outdated article, hand out a laptop, change an SLA value. Each one means opening the app, finding the record and editing it, and none of them used to leave a trace of who changed what. The agent turns each of those into a two-minute chat that **checks the person is an admin, reads the change back, asks for a yes and writes an audit record**.

## What it can do

| Area | Topics |
| --- | --- |
| Tickets | Change ticket priority (recalculates the SLA due time), Change ticket status, Reassign ticket, Bulk close resolved tickets |
| Service status | Flag service status (Operational, Degraded, Partial Outage, Major Outage, Under Maintenance) with a banner message |
| Knowledge base | Publish, Update (summary) and Retire knowledge articles |
| Devices | Assign device, Return device (SharePoint "Hardware Assets" list) |
| Settings | Change portal setting (for example `SLA.Critical.Hours`, `Escalation.Contact`) |
| Summaries | Service desk summary: open tickets, SLA breaches, team workload, current settings |
| Guardrails | Out of scope requests, What can you do, Conversation Start, Fallback, On Error |

## What it will never do

- Delete anything. Retire or archive instead.
- Change security roles, users or permissions.
- Edit flows, the canvas app, the model-driven app or the solution.

The "Out of scope requests" topic catches these asks and explains why.

## The safety pattern in every change topic

```
User asks → Verify administrator (flow) ──not admin──▶ stop
                 │ admin
                 ▼
        Ask target + new value
                 ▼
        Read it back, ask yes/no ──no──▶ "Okay, I've changed nothing."
                 │ yes
                 ▼
        Apply change (flow): re-checks the role, validates, updates
        Dataverse or SharePoint, writes an itd_auditlog row (old value,
        new value, actor, source = "Admin Agent")
                 ▼
        Agent replies with the flow's result
```

The role is checked twice on purpose: once so a non-admin is turned away before answering questions, and again inside the flow so nobody can reach the change by calling the flow directly. Authentication is Microsoft Entra ID (`authenticationmode 2`), so `System.User.Email` is the signed-in user.

## Flows it calls

All three live in the same solution (see [`../flows`](../flows)) and use the Copilot Studio skills trigger:

| Flow | Inputs | Returns |
| --- | --- | --- |
| ITSD Admin - Verify administrator | `actorEmail` | `isAdmin` ("true" or "false") |
| ITSD Admin - Apply change | `actorEmail`, `action`, `target`, `value`, `note` | `result`, `outcome` |
| ITSD Admin - Get summary | `actorEmail`, `summaryType` | `summary` |

Flow ids are deterministic (uuid5 of the flow name), so the topics point at the right flows in any environment the solution is imported into.

## Folder layout

- `topics/` — one YAML file per topic, in Copilot Studio's code-editor format
- `src/build_agent.py` — generates the topics and the import package
- `out/ITServiceDeskPortal_agent.zip` — unmanaged solution with the agent (`itd_itAdminAgent`) and its 17 topics

## Installing

1. Import the flows solution first (the agent calls those flows).
2. Import `out/ITServiceDeskPortal_agent.zip` (Solutions > Import).
3. Open the agent in Copilot Studio and check **Topics**. In the NEXUS360 dev environment the import created all 17 topics but left their content empty, so the agent showed "Create your first topic". If that happens:
   - For each topic, open **Code editor** and paste the matching file from `topics/`, then save. (In the dev environment this was done by writing each file into the topic's `data` field through the Dataverse Web API.)
   - Make sure each change topic is linked to the flows it calls (Verify administrator, Apply change, or Get summary). If the test pane says a flow "was not found in the bot definition", open the topic and re-select the flow in its action, or add the three flows under **Tools**.
4. Under Settings > Security, keep **Authenticate with Microsoft** on, then publish and add the agent to Teams for the IT Administrators.

## Status (13 Dec 2026)

Live in the dev environment and published. Tested in the test pane with a read-only ask: "give me a summary" > Open tickets returned the open ticket count by priority and the oldest ticket. No change topics were run during testing.

Rebuild with `python src/build_agent.py`.
