"""PBIR report for the IT Service Desk model."""
import json
from pathlib import Path

S = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
NAVY, TEAL, AMBER, RED, GREEN, INK, MUTED, BG, CARD = "#14284B", "#1FA2A6", "#E3A008", "#D64545", "#2E9E6B", "#1B2333", "#6B778C", "#F4F6FA", "#FFFFFF"

def w(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2), encoding="utf-8")

def lit(v):
    if isinstance(v, bool): return {"expr": {"Literal": {"Value": "true" if v else "false"}}}
    if isinstance(v, (int, float)): return {"expr": {"Literal": {"Value": f"{v}D"}}}
    return {"expr": {"Literal": {"Value": f"'{v}'"}}}

def color(c): return {"solid": {"color": lit(c)}}

def M(name): return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": name}}
def C(t, name): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": name}}

def proj(field, display=None):
    k = "Measure" if "Measure" in field else "Column"
    ent = field[k]["Expression"]["SourceRef"]["Entity"]; prop = field[k]["Property"]
    p = {"field": field, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if display: p["displayName"] = display
    return p

def container(title=None, bg=CARD, border=True, shadow=True, subtitle=None):
    o = {"background": [{"properties": {"show": lit(True), "color": color(bg), "transparency": lit(0)}}],
         "border": [{"properties": {"show": lit(border), "color": color("#E3E8F0"), "radius": lit(10)}}],
         "dropShadow": [{"properties": {"show": lit(shadow), "preset": lit("Custom"), "transparency": lit(88), "shadowBlur": lit(10), "shadowDistance": lit(2)}}],
         "padding": [{"properties": {"top": lit(10), "bottom": lit(10), "left": lit(12), "right": lit(12)}}]}
    if title:
        o["title"] = [{"properties": {"show": lit(True), "text": lit(title), "fontColor": color(INK), "fontSize": lit(12), "bold": lit(True), "fontFamily": lit("Segoe UI Semibold")}}]
        if subtitle:
            o["subTitle"] = [{"properties": {"show": lit(True), "text": lit(subtitle), "fontColor": color(MUTED), "fontSize": lit(9)}}]
    else:
        o["title"] = [{"properties": {"show": lit(False)}}]
    return o

class Page:
    def __init__(self, name, display, drill=None):
        # drill: list of (column field, filter name) that make this a hidden drill-through page
        self.name, self.display, self.visuals, self.z, self.drill = name, display, [], 0, drill or []
    def add(self, vname, vtype, x, y, wdt, h, roles=None, objects=None, vco=None, sort=None):
        self.z += 1
        v = {"$schema": f"{S}/visualContainer/2.1.0/schema.json", "name": vname,
             "position": {"x": x, "y": y, "z": self.z * 1000, "width": wdt, "height": h, "tabOrder": self.z * 1000},
             "visual": {"visualType": vtype}}
        if roles:
            v["visual"]["query"] = {"queryState": {r: {"projections": [proj(f) if not isinstance(f, tuple) else proj(*f) for f in fs]} for r, fs in roles.items()}}
            if sort:
                v["visual"]["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
        if objects: v["visual"]["objects"] = objects
        v["visual"]["visualContainerObjects"] = vco if vco is not None else container()
        self.visuals.append(v)
        return v

def header(p, title, subtitle_measure="Header Subtitle"):
    p.add("hdrBand", "shape", 0, 0, 1280, 84, objects={
        "shape": [{"properties": {"tileShape": lit("rectangle")}}],
        "fill": [{"properties": {"fillColor": color(NAVY), "transparency": lit(0)}}],
        "outline": [{"properties": {"show": lit(False)}}]}, vco={"title": [{"properties": {"show": lit(False)}}]})
    p.add("hdrTitle", "textbox", 24, 10, 760, 40, objects={"general": [{"properties": {"paragraphs": [{"textRuns": [
        {"value": title, "textStyle": {"fontFamily": "Segoe UI Semibold", "fontSize": "20pt", "color": "#FFFFFF"}}]}]}}]},
        vco={"background": [{"properties": {"show": lit(False)}}], "title": [{"properties": {"show": lit(False)}}]})
    p.add("hdrSub", "card", 24, 46, 760, 30, roles={"Values": [M(subtitle_measure)]}, objects={
        "labels": [{"properties": {"color": color("#C9D3E6"), "fontSize": lit(10), "fontFamily": lit("Segoe UI")}}],
        "categoryLabels": [{"properties": {"show": lit(False)}}]},
        vco={"background": [{"properties": {"show": lit(False)}}], "title": [{"properties": {"show": lit(False)}}], "border": [{"properties": {"show": lit(False)}}]})

def slicer(p, name, field, x, y, wdt, h, title, mode="Dropdown"):
    p.add(name, "slicer", x, y, wdt, h, roles={"Values": [field]}, objects={
        "data": [{"properties": {"mode": lit(mode)}}],
        "header": [{"properties": {"show": lit(True), "text": lit(title), "fontColor": color("#FFFFFF"), "textSize": lit(9)}}],
        "items": [{"properties": {"fontColor": color(INK), "background": color("#FFFFFF")}}]},
        vco={"background": [{"properties": {"show": lit(False)}}], "title": [{"properties": {"show": lit(False)}}]})

def kpi(p, name, measure, label, x, y, wdt=228, h=104, color_measure=None):
    obj = {"labels": [{"properties": {"color": color(INK), "fontSize": lit(26), "fontFamily": lit("Segoe UI Semibold")}}],
           "categoryLabels": [{"properties": {"show": lit(True), "color": color(MUTED), "fontSize": lit(10)}}]}
    if color_measure:
        obj["labels"][0]["properties"]["color"] = {"solid": {"color": {"expr": M(color_measure)}}}
    p.add(name, "card", x, y, wdt, h, roles={"Values": [(M(measure), label)]}, objects=obj,
          vco={**container(), "border": [{"properties": {"show": lit(True), "color": color(TEAL), "radius": lit(10)}}]})

def series_colors(*pairs):
    return {"dataPoint": [{"properties": {"fill": color(c)}, "selector": {"metadata": f"_Measures.{m}"}} for m, c in pairs]}

def axes():
    return {"categoryAxis": [{"properties": {"showAxisTitle": lit(False), "labelColor": color(MUTED), "fontSize": lit(9)}}],
            "valueAxis": [{"properties": {"showAxisTitle": lit(False), "labelColor": color(MUTED), "fontSize": lit(9), "gridlineColor": color("#E9EDF3")}}],
            "legend": [{"properties": {"show": lit(True), "position": lit("Top"), "labelColor": color(MUTED), "fontSize": lit(9)}}]}

def pages():
    P = []
    # 1 Executive dashboard -------------------------------------------------
    p = Page("overview", "Service Desk Overview"); header(p, "IT Service Desk  |  Overview")
    slicer(p, "slDate", C("Date", "Month Year"), 820, 14, 140, 60, "Month")
    slicer(p, "slCat", C("Category", "Category"), 970, 14, 140, 60, "Category")
    slicer(p, "slPri", C("Priority", "Priority"), 1120, 14, 140, 60, "Priority")
    for i, (m, l, cm) in enumerate([("Open Tickets", "Open tickets", None), ("SLA Met %", "SLA met", "SLA Color"),
                                    ("Median Resolution Hours", "Median hours to resolve", None), ("Open Breached", "Open and past SLA", None),
                                    ("Service Health %", "Services operational", "Health Color")]):
        kpi(p, f"kpi{i}", m, l, 24 + i * 248, 100, color_measure=cm)
    p.add("sla", "card", 24, 216, 1232, 40, roles={"Values": [M("SLA Headline")]}, objects={
        "labels": [{"properties": {"color": color(NAVY), "fontSize": lit(13), "fontFamily": lit("Segoe UI Semibold")}}],
        "categoryLabels": [{"properties": {"show": lit(False)}}]}, vco=container(bg="#E8F6F6", shadow=False, border=False))
    p.add("trend", "lineClusteredColumnComboChart", 24, 268, 760, 300,
          roles={"Category": [C("Date", "Month Year")], "Y": [(M("Tickets"), "Created"), (M("Resolved In Period"), "Resolved")], "Y2": [M("Backlog")]},
          objects={**axes(), **series_colors(("Tickets", NAVY), ("Resolved In Period", TEAL), ("Backlog", AMBER))},
          vco=container("Demand vs. delivery", subtitle="Created and resolved tickets per month, with month-end backlog"))
    p.add("pri", "donutChart", 800, 268, 456, 300, roles={"Category": [C("Priority", "Priority")], "Y": [M("Tickets")]},
          objects={"legend": [{"properties": {"show": lit(True), "position": lit("Right")}}], "labels": [{"properties": {"labelStyle": lit("Percent of total")}}],
                   "dataPoint": [{"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {"ComparisonKind": 0, "Left": C("Priority", "Priority"), "Right": {"Literal": {"Value": f"'{k}'"}}}}}]}}
                                 for k, c in [("Critical", RED), ("High", AMBER), ("Medium", TEAL), ("Low", "#8FA3BF")]]},
          vco=container("Mix by priority"))
    p.add("cat", "clusteredBarChart", 24, 580, 620, 124, roles={"Category": [C("Category", "Category")], "Y": [M("Tickets")]},
          objects={**axes(), **series_colors(("Tickets", NAVY))}, vco=container("Where demand comes from"), sort=(M("Tickets"), "Descending"))
    p.add("svc", "tableEx", 660, 580, 596, 124, roles={"Values": [C("Services", "Service"), C("Services", "State"), C("Services", "Status Message")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(NAVY)}}]}, vco=container("Service status"))
    P.append(p)
    # 2 SLA ------------------------------------------------------------------
    p = Page("sla", "SLA & Performance"); header(p, "IT Service Desk  |  SLA and performance")
    slicer(p, "slDate2", C("Date", "Month Year"), 970, 14, 140, 60, "Month")
    slicer(p, "slCat2", C("Category", "Category"), 1120, 14, 140, 60, "Category")
    for i, (m, l, cm) in enumerate([("SLA Met %", "SLA met", "SLA Color"), ("SLA Gap pts", "Points vs. 90% target", None),
                                    ("P90 Resolution Hours", "P90 hours to resolve", None), ("Due Next 24h", "Breach in next 24 h", None),
                                    ("Avg Open Age Hours", "Average open age (h)", None)]):
        kpi(p, f"kpi{i}", m, l, 24 + i * 248, 100, color_measure=cm)
    p.add("slaPri", "clusteredColumnChart", 24, 220, 610, 240, roles={"Category": [C("Priority", "Priority")], "Y": [M("SLA Met %"), M("SLA Met % Target")]},
          objects={**axes(), **series_colors(("SLA Met %", TEAL), ("SLA Met % Target", "#C9D3E6"))}, vco=container("SLA met by priority", subtitle="Against the 90% target"))
    p.add("slaTrend", "lineChart", 646, 220, 610, 240, roles={"Category": [C("Date", "Month Year")], "Y": [M("Median Resolution Hours"), M("P90 Resolution Hours")]},
          objects={**axes(), **series_colors(("Median Resolution Hours", NAVY), ("P90 Resolution Hours", AMBER))}, vco=container("How fast we resolve", subtitle="Hours from creation to resolution"))
    p.add("matrix", "pivotTable", 24, 472, 610, 232, roles={"Rows": [C("Category", "Category")], "Columns": [C("Priority", "Priority")], "Values": [M("Open Tickets")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(NAVY)}}],
                   "values": [{"properties": {"backColor": {"solid": {"color": {"expr": {"FillRule": {"Input": M("Open Tickets"),
                       "FillRule": {"linearGradient2": {"min": {"color": lit("#FFFFFF")["expr"]}, "max": {"color": lit("#F6B2B2")["expr"]}, "nullColoringStrategy": {"strategy": lit("asZero")["expr"]}}}}}}}}},
                                "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "_Measures.Open Tickets"}}]},
          vco=container("Open tickets: category x priority", subtitle="Darker cells need attention first"))
    p.add("breach", "tableEx", 646, 472, 610, 232,
          roles={"Values": [C("Tickets", "Ticket Number"), C("Tickets", "Title"), C("Priority", "Priority"), C("Tickets", "Owner"), C("Tickets", "SLA Due On"), C("Tickets", "Age Hours")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(RED)}}]},
          vco=container("Breached and still open"))
    P.append(p)
    # 3 Workload -------------------------------------------------------------
    p = Page("workload", "Team Workload"); header(p, "IT Service Desk  |  Team workload")
    slicer(p, "slPri3", C("Priority", "Priority"), 1120, 14, 140, 60, "Priority")
    kpi(p, "k1", "Open Tickets", "Open tickets", 24, 100); kpi(p, "k2", "Tickets 7d Avg", "New per day (7-day avg)", 272, 100)
    kpi(p, "k3", "Net Flow", "Net change in period", 520, 100); kpi(p, "k4", "Tickets MoM %", "Volume vs. last month", 768, 100); kpi(p, "k5", "Critical Share %", "High + critical share", 1016, 100)
    p.add("owner", "clusteredBarChart", 24, 220, 610, 484, roles={"Category": [C("Tickets", "Owner")], "Y": [M("Open Tickets"), M("Open Breached")]},
          objects={**axes(), **series_colors(("Open Tickets", NAVY), ("Open Breached", RED))}, vco=container("Open work by owner", subtitle="Red shows tickets already past SLA"),
          sort=(M("Open Tickets"), "Descending"))
    p.add("age", "clusteredColumnChart", 646, 220, 610, 236, roles={"Category": [C("Tickets", "Age Band")], "Y": [M("Open Tickets")]},
          objects={**axes(), **series_colors(("Open Tickets", TEAL))}, vco=container("Open ticket age"))
    p.add("week", "clusteredColumnChart", 646, 468, 610, 236, roles={"Category": [C("Date", "Weekday")], "Y": [M("Tickets")]},
          objects={**axes(), **series_colors(("Tickets", NAVY))}, vco=container("When tickets arrive", subtitle="Plan rota cover around the peaks"))
    P.append(p)
    # 4 Assets ---------------------------------------------------------------
    p = Page("assets", "Assets & Services"); header(p, "IT Service Desk  |  Assets and services")
    kpi(p, "k1", "Assets", "Devices tracked", 24, 100); kpi(p, "k2", "Assets Assigned %", "Devices assigned", 272, 100)
    kpi(p, "k3", "Warranty Ending 45d", "Warranty ends in 45 days", 520, 100); kpi(p, "k4", "Services Degraded", "Services not operational", 768, 100, color_measure="Health Color")
    kpi(p, "k5", "Service Health %", "Service health", 1016, 100, color_measure="Health Color")
    p.add("dev", "clusteredBarChart", 24, 220, 400, 484, roles={"Category": [C("Assets", "Device Type")], "Y": [M("Assets")]},
          objects={**axes(), **series_colors(("Assets", NAVY))}, vco=container("Devices by type"), sort=(M("Assets"), "Descending"))
    p.add("war", "donutChart", 436, 220, 400, 484, roles={"Category": [C("Assets", "Warranty Band")], "Y": [M("Assets")]},
          objects={"legend": [{"properties": {"show": lit(True), "position": lit("Bottom")}}]}, vco=container("Warranty cover"))
    p.add("warTbl", "tableEx", 848, 220, 408, 484,
          roles={"Values": [C("Assets", "Asset"), C("Assets", "Model"), C("Assets", "Assigned To"), C("Assets", "Warranty Ends On"), C("Assets", "Warranty Days Left")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(NAVY)}}]}, vco=container("Warranty watch list"),
          sort=(C("Assets", "Warranty Days Left"), "Ascending"))
    P.append(p)
    # 5 Security & governance --------------------------------------------------
    p = Page("governance", "Security & Governance"); header(p, "IT Service Desk  |  Security and governance")
    slicer(p, "slDate5", C("Date", "Month Year"), 1120, 14, 140, 60, "Month")
    kpi(p, "k1", "Sign-in Attempts", "Sign-in attempts", 24, 100); kpi(p, "k2", "Denial Rate %", "Denied sign-ins", 272, 100)
    kpi(p, "k3", "Admin Changes", "Audited changes", 520, 100); kpi(p, "k4", "Agent Changes", "Made by the admin agent", 768, 100); kpi(p, "k5", "Failed Changes", "Failed or denied", 1016, 100)
    p.add("sign", "lineChart", 24, 220, 610, 240, roles={"Category": [C("Date", "Date")], "Y": [M("Sign-in Attempts"), M("Denied Sign-ins")]},
          objects={**axes(), **series_colors(("Sign-in Attempts", NAVY), ("Denied Sign-ins", RED))}, vco=container("Portal sign-ins"))
    p.add("chan", "clusteredBarChart", 646, 220, 610, 240, roles={"Category": [C("Audit Log", "Action")], "Series": [C("Audit Log", "Channel")], "Y": [M("Admin Changes")]},
          objects=axes(), vco=container("What changed, and through which channel"))
    p.add("audit", "tableEx", 24, 472, 1232, 232,
          roles={"Values": [C("Audit Log", "Logged On"), C("Audit Log", "Summary"), C("Audit Log", "Actor"), C("Audit Log", "Channel"), C("Audit Log", "Outcome")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(NAVY)}}]}, vco=container("Audit trail"),
          sort=(C("Audit Log", "Logged On"), "Descending"))
    P.append(p)
    # 6 Ticket detail (drill-through) -------------------------------------------
    # Right-click any category, priority or owner on another page > Drill through > Ticket Detail.
    p = Page("ticketDetail", "Ticket Detail", drill=[(C("Category", "Category"), "dtCategory"),
                                                    (C("Priority", "Priority"), "dtPriority"),
                                                    (C("Tickets", "Owner"), "dtOwner")])
    header(p, "IT Service Desk  |  Ticket detail")
    p.add("back", "actionButton", 1180, 18, 76, 48, objects={
        "icon": [{"properties": {"shapeType": lit("back"), "lineColor": color("#FFFFFF")}}],
        "visualLink": [{"properties": {"show": lit(True), "type": lit("Back")}}]},
        vco={"title": [{"properties": {"show": lit(False)}}], "background": [{"properties": {"show": lit(False)}}]})
    for i, (m, l, cm) in enumerate([("Tickets", "Tickets in this slice", None), ("Open Tickets", "Still open", None),
                                    ("SLA Met %", "SLA met", "SLA Color"), ("Median Resolution Hours", "Median hours to resolve", None),
                                    ("Open Breached", "Open and past SLA", None)]):
        kpi(p, f"kpi{i}", m, l, 24 + i * 248, 100, color_measure=cm)
    p.add("dtTrend", "lineClusteredColumnComboChart", 24, 220, 610, 200,
          roles={"Category": [C("Date", "Month Year")], "Y": [(M("Tickets"), "Created")], "Y2": [M("SLA Met %")]},
          objects={**axes(), **series_colors(("Tickets", NAVY), ("SLA Met %", TEAL))},
          vco=container("Volume and SLA over time", subtitle="For the item you drilled from"))
    p.add("dtStatus", "clusteredBarChart", 646, 220, 610, 200, roles={"Category": [C("Status", "Status")], "Y": [M("Tickets")]},
          objects={**axes(), **series_colors(("Tickets", NAVY))}, vco=container("Where these tickets stand"), sort=(M("Tickets"), "Descending"))
    p.add("dtTickets", "tableEx", 24, 432, 1232, 272,
          roles={"Values": [C("Tickets", "Ticket Number"), C("Tickets", "Title"), C("Priority", "Priority"), C("Status", "Status"),
                            C("Tickets", "Requester"), C("Tickets", "Owner"), C("Tickets", "Created On"), C("Tickets", "SLA Due On"),
                            C("Tickets", "Age Hours"), C("Tickets", "Met SLA")]},
          objects={"columnHeaders": [{"properties": {"fontColor": color("#FFFFFF"), "backColor": color(NAVY)}}]},
          vco=container("Every ticket behind the numbers"), sort=(C("Tickets", "Created On"), "Descending"))
    P.append(p)
    return P

THEME = {
    "name": "IT Service Desk", "dataColors": [NAVY, TEAL, AMBER, RED, GREEN, "#7B61FF", "#8FA3BF", "#F28C38"],
    "background": BG, "foreground": INK, "tableAccent": TEAL, "good": GREEN, "neutral": AMBER, "bad": RED,
    "textClasses": {"title": {"fontFace": "Segoe UI Semibold", "color": INK, "fontSize": 12},
                    "label": {"fontFace": "Segoe UI", "color": MUTED, "fontSize": 9},
                    "callout": {"fontFace": "Segoe UI Semibold", "color": INK, "fontSize": 26}},
    "visualStyles": {"page": {"*": {"background": [{"color": {"solid": {"color": BG}}, "transparency": 0}]}}}
}

def build(root: Path):
    D = root / "definition"
    w(root / "definition.pbir", {"$schema": f"{S}/definitionProperties/2.0.0/schema.json", "version": "4.0",
                                 "datasetReference": {"byPath": {"path": "../ITServiceDesk.SemanticModel"}}})
    w(D / "version.json", {"$schema": f"{S}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    av = {"visual": "1.8.95", "report": "2.0.95", "page": "1.3.95"}
    w(D / "report.json", {"$schema": f"{S}/report/3.0.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": av, "type": "SharedResources"},
                            "customTheme": {"name": "ITServiceDesk.json", "reportVersionAtImport": av, "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
                             {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "ITServiceDesk.json", "path": "ITServiceDesk.json", "type": "CustomTheme"}]}],
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True}})
    # Power BI's standard base theme (the one Desktop writes); the service renderer needs a complete base theme.
    base = (Path(__file__).parent / "basetheme_CY24SU10.json").read_bytes()
    (root / "StaticResources" / "SharedResources" / "BaseThemes").mkdir(parents=True, exist_ok=True)
    (root / "StaticResources" / "SharedResources" / "BaseThemes" / "CY24SU10.json").write_bytes(base)
    w(root / "StaticResources" / "RegisteredResources" / "ITServiceDesk.json", THEME)
    ps = pages()
    w(D / "pages" / "pages.json", {"$schema": f"{S}/pagesMetadata/1.0.0/schema.json", "pageOrder": [p.name for p in ps], "activePageName": ps[0].name})
    for p in ps:
        pj = {"$schema": f"{S}/page/1.3.0/schema.json", "name": p.name, "displayName": p.display,
              "displayOption": "FitToPage", "height": 720, "width": 1280,
              "objects": {"background": [{"properties": {"color": color(BG), "transparency": lit(0)}}]}}
        if p.drill:
            pj["pageBinding"] = {"name": f"{p.name}Binding", "type": "Drillthrough", "referenceScope": "Default", "acceptsFilterContext": "Default",
                                 "parameters": [{"name": f"{n}Param", "boundFilter": n, "fieldExpr": f} for f, n in p.drill]}
            pj["visibility"] = "HiddenInViewMode"
            pj["filterConfig"] = {"filters": [{"name": n, "field": f, "type": "Categorical", "howCreated": "Drillthrough"} for f, n in p.drill]}
        w(D / "pages" / p.name / "page.json", pj)
        for v in p.visuals:
            w(D / "pages" / p.name / "visuals" / v["name"] / "visual.json", v)
