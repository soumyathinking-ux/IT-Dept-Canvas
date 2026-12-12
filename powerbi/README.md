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

The drill-through page is generated from `src/report.py`, which binds Category, Priority and Owner as drill-through filters (`pageBinding.parameters`), so the service offers Drill through > Ticket Detail with no manual step.

## Deploy

There are two ways to get the model and report into a workspace.

### From Power BI Desktop

1. Turn on the TDS endpoint in the Power Platform admin center (Environment > Settings > Product > Features > TDS endpoint). The Dataverse connector needs it.
2. Open `ITServiceDesk.pbip` in Power BI Desktop (PBIP and TMDL preview features on). Set the three parameters, sign in to Dataverse and SharePoint with an organisational account, and refresh.
3. Publish to a workspace. A shared workspace needs Power BI Pro, Premium Per User or a Fabric capacity.

### From the browser, without Desktop

`src/deploy_fabric.py` pushes the TMDL model and PBIR report straight from this repo through the Fabric item definition APIs. Run it once from a notebook in a workspace on a Fabric or Fabric Trial capacity; it creates the items the first time and updates them by name on later runs. Then sign in to the Dataverse and SharePoint data sources in the semantic model's settings and refresh.

The notebook is only a deployment tool. Once the items exist you can delete it, empty it from the workspace recycle bin, and move the workspace back to Power BI Pro (Workspace settings > License info). Power BI will not move a workspace off Fabric capacity while it still holds any Fabric item, including one in the recycle bin.

## Dashboard and refresh

1. In the service, open the Overview page and pin the KPI cards, the trend and the service status visuals to a dashboard called **IT Service Desk Dashboard**. Dashboards exist only in the Power BI service, so this step is done there.
2. Set a scheduled refresh with the same credentials. Power BI Pro allows up to 8 scheduled refreshes a day; the reference setup refreshes at 6, 8 and 10 AM and 12, 2, 4, 6 and 8 PM India Standard Time, with failure notices to the model owner. Hourly refresh needs Premium Per User or a Fabric capacity.

## Fixes worth knowing

- **Conditional colour rules:** in PBIR, a `FillRule` gradient takes bare `{"Literal": ...}` values. Wrapping them in an extra `expr` object makes the service hang while loading the page, with no error.
- **Base theme:** the report uses the standard `CY24SU10` base theme and report schema 3.0.0, which the service renders without Desktop.
