# Power BI: IT Service Desk analytics

A Power BI project (PBIP) with a star-schema semantic model in TMDL and a six-page report in PBIR (five pages plus a hidden drill-through page). It reads the same Dataverse tables and SharePoint list that the canvas app and flows use, so the report shows the live state of the service desk.

## What's here

| Path | What it is |
|---|---|
| `ITServiceDesk.pbip` | Open this in Power BI Desktop. |
| `ITServiceDesk.SemanticModel/` | The model as TMDL: tables, relationships, measures, parameters. |
| `ITServiceDesk.Report/` | The report as PBIR: pages, visuals and the custom navy and teal theme. |
| `src/gen.py`, `src/report.py` | Generators that write both folders. Run `python3 src/gen.py` from this folder to rebuild them. |

## The model

```
                 Priority     Status      Category
                     \           |           /
   Date ──────────── Tickets (fact) ─────────
    │  \  (Created: active; SLA Due and Resolved: inactive, switched on with USERELATIONSHIP)
    │   └──────────── Sign-ins (fact)
    │   └──────────── Audit Log (fact)
    └ - - - - - - - - Assets (SharePoint, Warranty Ends On: inactive)
                      Services (snapshot, no date)
```

- **Dimensions:** Date (DAX calendar marked as a date table, with month, week and weekday sort columns), Priority, Status (with an Open or Done stage) and Category. The three choice dimensions are small static tables keyed on the Dataverse option values, so labels and sort order never depend on the source.
- **Facts:** Tickets, Sign-ins and Audit Log come from Dataverse through the TDS endpoint, converted from UTC to India Standard Time in Power Query. Assets comes from the SharePoint Hardware Assets list. Services is a snapshot of the service catalogue.
- **Calculated columns on Tickets:** Is Done, Resolved On, Resolution Hours, Age Hours, Met SLA, Is Breached and Age Band.
- **Parameters:** `DataverseUrl`, `SharePointSite` and `HardwareAssetsListId`, so a customer points the model at their own environment without editing queries.

## Measures

About 40 measures, grouped in display folders:

- **1 Volume:** Tickets, Open Tickets, Resolved Tickets, Critical Open, Critical Share %.
- **2 SLA:** Open Breached, Due Next 24h, SLA Met %, SLA Met % Target (90%), SLA Gap pts, SLA Met % PM.
- **3 Speed:** Average, median and P90 resolution hours, average open age.
- **4 Trend:** Backlog (open tickets at the end of each period), Resolved In Period (on the resolved date through `USERELATIONSHIP`), Net Flow, previous month, month on month %, 7-day average, year to date.
- **5 Platform:** service health %, services degraded, sign-in attempts and denial rate, admin changes split by channel (app, flow or admin agent), failed changes, assets assigned %, warranties ending in 45 days.
- **6 Formatting:** SLA Color and Health Color for conditional formatting, plus a dynamic header subtitle and an SLA headline sentence.

## Report pages

1. **Service Desk Overview** (executive dashboard): five KPI cards, an SLA headline, created vs. resolved with backlog, priority mix, demand by category and live service status.
2. **SLA & Performance:** SLA met by priority against target, median and P90 resolution trend, a category by priority heat map and the breached-and-open list.
3. **Team Workload:** open and breached work by owner, open ticket age bands and arrival by weekday.
4. **Assets & Services:** devices by type, warranty cover and a warranty watch list.
5. **Security & Governance:** portal sign-ins and denials, audited changes by channel and the full audit trail.
6. **Ticket Detail** (hidden drill-through): right-click any category, priority or owner on another page and choose Drill through > Ticket Detail. It shows KPIs, the volume and SLA trend, status mix and every ticket behind the number, with a Back button.

The drill-through page is generated from `src/report.py`. When you first open the project, check in Power BI Desktop that Ticket Detail lists Category, Priority and Owner under Drill through; if Desktop drops them, drag those three fields into the Drill through well and save.

## Open, publish and pin the dashboard

1. Turn on the TDS endpoint in the Power Platform admin center (Environment > Settings > Product > Features > TDS endpoint). The Dataverse connector needs it.
2. Open `ITServiceDesk.pbip` in Power BI Desktop (PBIP and TMDL preview features on). Set the three parameters, sign in to Dataverse and SharePoint with an organisational account, and refresh.
3. Publish to a workspace. A shared workspace needs Power BI Pro, Premium Per User or a Fabric capacity.
4. In the service, open the Overview page and pin the KPI cards, the trend and the service status visuals to a new dashboard called **IT Service Desk**. Dashboards exist only in the Power BI service, so this step is done there.
5. Set a scheduled refresh (hourly suits a service desk) with the same credentials.
