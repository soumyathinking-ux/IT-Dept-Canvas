"""Generates the IT Service Desk PBIP: TMDL semantic model + PBIR report."""
import json, uuid, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # the powerbi folder
NS = uuid.UUID("3b8f6f0e-6a55-4f0b-9d6b-1c2a2d1e7a10")
def lt(*k): return str(uuid.uuid5(NS, "/".join(k)))
SM = ROOT / "ITServiceDesk.SemanticModel"
RP = ROOT / "ITServiceDesk.Report"

def w(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s if isinstance(s, str) else json.dumps(s, indent=2), encoding="utf-8")

def q(n):  # TMDL quoting
    return f"'{n}'" if any(c in n for c in " %&()-.'/") or n[0].isdigit() else n

def ind(text, n):
    return "\n".join(("\t" * n + l) if l.strip() else "" for l in text.strip("\n").split("\n"))

# ------------------------------------------------------------------ tables
TABLES = {}
def table(name, cols, partition, measures=(), extra=""):
    TABLES[name] = (cols, partition, measures, extra)

def col(name, dtype, src=None, expr=None, fmt=None, summ="none", hidden=False, key=False, sortby=None, cat=None, folder=None):
    return dict(name=name, dtype=dtype, src=src, expr=expr, fmt=fmt, summ=summ, hidden=hidden, key=key, sortby=sortby, cat=cat, folder=folder)

def meas(name, expr, fmt=None, folder=None, desc=None):
    return dict(name=name, expr=expr, fmt=fmt, folder=folder, desc=desc)

IST = 'each if _ = null then null else DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTime.AddZone(_, 0), 5, 30))'

def dv_m(entity, keep, rename, types, extra_steps=""):
    keep_s = ", ".join(f'"{k}"' for k in keep)
    ren = ", ".join(f'{{"{a}", "{b}"}}' for a, b in rename)
    typ = ", ".join(f'{{"{a}", {b}}}' for a, b in types)
    dt = [b for a, b in rename if b.endswith(" On")]
    tz = ", ".join(f'{{"{c}", {IST}, type datetime}}' for c in dt)
    last = "Typed"
    s = f"""let
    Source = CommonDataService.Database(DataverseUrl),
    Data = Source{{[Schema = "dbo", Item = "{entity}"]}}[Data],
    Kept = Table.SelectColumns(Data, {{{keep_s}}}, MissingField.UseNull),
    Renamed = Table.RenameColumns(Kept, {{{ren}}}),
    Typed = Table.TransformColumnTypes(Renamed, {{{typ}}})"""
    if tz:
        s += f""",
    ToIST = Table.TransformColumns(Typed, {{{tz}}})"""
        last = "ToIST"
    if extra_steps:
        s += ",\n" + extra_steps.replace("{prev}", last)
        last = "Final"
    return s + f"\nin\n    {last}"

def static_m(cols, rows):
    head = ", ".join(f'"{c}"' for c, _ in cols)
    types = ", ".join(f'{c} = {t}' if " " not in c else f'#"{c}" = {t}' for c, t in cols)
    body = ",\n        ".join("{" + ", ".join(json.dumps(v) for v in r) + "}" for r in rows)
    return f"""let
    Source = #table(
        type table [{types}],
        {{
        {body}
        }})
in
    Source"""

# Dimensions ------------------------------------------------------------
table("Priority", [
    col("Priority Key", "int64", "Priority Key", hidden=True, key=True),
    col("Priority", "string", "Priority", sortby="Priority Sort"),
    col("Priority Sort", "int64", "Priority Sort", hidden=True),
    col("Target Hours", "int64", "Target Hours", summ="none"),
], ("m", static_m([("Priority Key", "Int64.Type"), ("Priority", "text"), ("Priority Sort", "Int64.Type"), ("Target Hours", "Int64.Type")],
    [[174400003, "Critical", 1, 4], [174400002, "High", 2, 8], [174400001, "Medium", 3, 24], [174400000, "Low", 4, 72]])))

table("Status", [
    col("Status Key", "int64", "Status Key", hidden=True, key=True),
    col("Status", "string", "Status", sortby="Status Sort"),
    col("Status Sort", "int64", "Status Sort", hidden=True),
    col("Stage", "string", "Stage"),
], ("m", static_m([("Status Key", "Int64.Type"), ("Status", "text"), ("Status Sort", "Int64.Type"), ("Stage", "text")],
    [[174400000, "New", 1, "Open"], [174400001, "In Progress", 2, "Open"], [174400002, "On Hold", 3, "Open"],
     [174400003, "Resolved", 4, "Done"], [174400004, "Closed", 5, "Done"]])))

CATS = ["Hardware", "Software", "Network & Wi-Fi", "Accounts & Access", "Email & Calendar", "Printing", "Security", "Other"]
table("Category", [
    col("Category Key", "int64", "Category Key", hidden=True, key=True),
    col("Category", "string", "Category", sortby="Category Sort"),
    col("Category Sort", "int64", "Category Sort", hidden=True),
], ("m", static_m([("Category Key", "Int64.Type"), ("Category", "text"), ("Category Sort", "Int64.Type")],
    [[174400000 + i, c, i + 1] for i, c in enumerate(CATS)])))

DATE_DAX = """
VAR _first = DATE(YEAR(MINX(Tickets, Tickets[Created Date])), 1, 1)
VAR _last  = DATE(YEAR(TODAY()), 12, 31)
RETURN
ADDCOLUMNS(
    CALENDAR(COALESCE(_first, DATE(YEAR(TODAY()), 1, 1)), _last),
    "Year", YEAR([Date]),
    "Quarter", "Q" & QUARTER([Date]),
    "Year Quarter", YEAR([Date]) & " Q" & QUARTER([Date]),
    "Month Number", MONTH([Date]),
    "Month", FORMAT([Date], "mmm"),
    "Month Year", FORMAT([Date], "mmm yyyy"),
    "Year Month Key", YEAR([Date]) * 100 + MONTH([Date]),
    "Week Start", [Date] - WEEKDAY([Date], 2) + 1,
    "Weekday", FORMAT([Date], "ddd"),
    "Weekday Number", WEEKDAY([Date], 2),
    "Is Weekend", WEEKDAY([Date], 2) > 5,
    "Is Past", [Date] <= TODAY()
)"""
table("Date", [
    col("Date", "dateTime", "[Date]", fmt="dd mmm yyyy", key=True),
    col("Year", "int64", "[Year]", fmt="0"),
    col("Quarter", "string", "[Quarter]"),
    col("Year Quarter", "string", "[Year Quarter]"),
    col("Month Number", "int64", "[Month Number]", hidden=True),
    col("Month", "string", "[Month]", sortby="Month Number"),
    col("Month Year", "string", "[Month Year]", sortby="Year Month Key"),
    col("Year Month Key", "int64", "[Year Month Key]", hidden=True),
    col("Week Start", "dateTime", "[Week Start]", fmt="dd mmm yyyy"),
    col("Weekday", "string", "[Weekday]", sortby="Weekday Number"),
    col("Weekday Number", "int64", "[Weekday Number]", hidden=True),
    col("Is Weekend", "boolean", "[Is Weekend]"),
    col("Is Past", "boolean", "[Is Past]"),
], ("calculated", DATE_DAX), extra="dataCategory: Time")

# Facts ----------------------------------------------------------------
table("Tickets", [
    col("Ticket Id", "string", "Ticket Id", hidden=True),
    col("Ticket Number", "string", "Ticket Number"),
    col("Title", "string", "Title"),
    col("Priority Key", "int64", "Priority Key", hidden=True),
    col("Status Key", "int64", "Status Key", hidden=True),
    col("Category Key", "int64", "Category Key", hidden=True),
    col("Requester", "string", "Requester"),
    col("Owner", "string", "Owner"),
    col("Created On", "dateTime", "Created On", fmt="dd mmm yyyy hh:nn"),
    col("Last Updated On", "dateTime", "Last Updated On", fmt="dd mmm yyyy hh:nn"),
    col("SLA Due On", "dateTime", "SLA Due On", fmt="dd mmm yyyy hh:nn"),
    col("Recorded Resolved On", "dateTime", "Recorded Resolved On", fmt="dd mmm yyyy hh:nn", hidden=True),
    col("Created Date", "dateTime", expr="DATEVALUE(Tickets[Created On])", fmt="dd mmm yyyy", hidden=True),
    col("SLA Due Date", "dateTime", expr="IF(NOT ISBLANK(Tickets[SLA Due On]), DATEVALUE(Tickets[SLA Due On]))", fmt="dd mmm yyyy", hidden=True),
    col("Is Done", "boolean", expr='RELATED(\'Status\'[Stage]) = "Done"', folder="Flags"),
    col("Resolved On", "dateTime", expr="IF(Tickets[Is Done], COALESCE(Tickets[Recorded Resolved On], Tickets[Last Updated On]))", fmt="dd mmm yyyy hh:nn"),
    col("Resolved Date", "dateTime", expr="IF(Tickets[Is Done], DATEVALUE(Tickets[Resolved On]))", fmt="dd mmm yyyy", hidden=True),
    col("Resolution Hours", "double", expr="IF(Tickets[Is Done], DATEDIFF(Tickets[Created On], Tickets[Resolved On], MINUTE) / 60.0)", fmt="#,0.0", summ="none"),
    col("Age Hours", "double", expr="DATEDIFF(Tickets[Created On], IF(Tickets[Is Done], Tickets[Resolved On], NOW()), MINUTE) / 60.0", fmt="#,0.0", summ="none"),
    col("Met SLA", "boolean", expr="""
            VAR _due = COALESCE(Tickets[SLA Due On], Tickets[Created On] + RELATED(Priority[Target Hours]) / 24.0)
            RETURN IF(Tickets[Is Done], Tickets[Resolved On] <= _due, NOW() <= _due)""", folder="Flags"),
    col("Is Breached", "boolean", expr="NOT Tickets[Met SLA]", folder="Flags"),
    col("Age Band", "string", expr="""
            SWITCH(TRUE(),
                Tickets[Age Hours] < 4, "0-4 h",
                Tickets[Age Hours] < 24, "4-24 h",
                Tickets[Age Hours] < 72, "1-3 days",
                Tickets[Age Hours] < 168, "3-7 days",
                "7+ days")""", sortby="Age Band Sort"),
    col("Age Band Sort", "int64", expr="""
            SWITCH(TRUE(), Tickets[Age Hours] < 4, 1, Tickets[Age Hours] < 24, 2, Tickets[Age Hours] < 72, 3, Tickets[Age Hours] < 168, 4, 5)""", hidden=True),
], ("m", dv_m("itd_ticket",
    ["itd_ticketid", "itd_ticketnumber", "itd_name", "itd_priority", "itd_ticketstatus", "itd_category", "itd_requestername", "owneridname", "createdon", "modifiedon", "itd_sladueon", "itd_resolvedon"],
    [("itd_ticketid", "Ticket Id"), ("itd_ticketnumber", "Ticket Number"), ("itd_name", "Title"), ("itd_priority", "Priority Key"), ("itd_ticketstatus", "Status Key"),
     ("itd_category", "Category Key"), ("itd_requestername", "Requester"), ("owneridname", "Owner"), ("createdon", "Created On"), ("modifiedon", "Last Updated On"), ("itd_sladueon", "SLA Due On"), ("itd_resolvedon", "Recorded Resolved On")],
    [("Ticket Id", "type text"), ("Priority Key", "Int64.Type"), ("Status Key", "Int64.Type"), ("Category Key", "Int64.Type"),
     ("Created On", "type datetime"), ("Last Updated On", "type datetime"), ("SLA Due On", "type datetime"), ("Recorded Resolved On", "type datetime")])))

table("Services", [
    col("Service", "string", "Service"),
    col("State", "string", "State", sortby="State Key"),
    col("State Key", "int64", "State Key", hidden=True),
    col("Status Message", "string", "Status Message"),
    col("Changed On", "dateTime", "Changed On", fmt="dd mmm yyyy hh:nn"),
    col("Is Healthy", "boolean", expr='Services[State] = "Operational"'),
], ("m", dv_m("itd_itservice", ["itd_name", "itd_servicestate", "itd_servicestatename", "itd_statusmessage", "modifiedon"],
    [("itd_name", "Service"), ("itd_servicestate", "State Key"), ("itd_servicestatename", "State"), ("itd_statusmessage", "Status Message"), ("modifiedon", "Changed On")],
    [("State Key", "Int64.Type"), ("Changed On", "type datetime")])))

table("Sign-ins", [
    col("User", "string", "User"),
    col("Outcome", "string", "Outcome"),
    col("Signed In On", "dateTime", "Signed In On", fmt="dd mmm yyyy hh:nn"),
    col("Sign-in Date", "dateTime", expr="DATEVALUE('Sign-ins'[Signed In On])", fmt="dd mmm yyyy", hidden=True),
], ("m", dv_m("itd_signinlog", ["itd_email", "itd_outcomename", "createdon"],
    [("itd_email", "User"), ("itd_outcomename", "Outcome"), ("createdon", "Signed In On")], [("Signed In On", "type datetime")])))

table("Audit Log", [
    col("Summary", "string", "Summary"),
    col("Actor", "string", "Actor"),
    col("Action", "string", "Action"),
    col("Target Table", "string", "Target Table"),
    col("Target Record", "string", "Target Record"),
    col("Source", "string", "Source"),
    col("Outcome", "string", "Outcome"),
    col("Logged On", "dateTime", "Logged On", fmt="dd mmm yyyy hh:nn"),
    col("Logged Date", "dateTime", expr="DATEVALUE('Audit Log'[Logged On])", fmt="dd mmm yyyy", hidden=True),
    col("Channel", "string", expr="""
            SWITCH(TRUE(),
                CONTAINSSTRING('Audit Log'[Source], "Copilot"), "Admin agent",
                CONTAINSSTRING('Audit Log'[Source], "Flow"), "Automation",
                "Portal")"""),
], ("m", dv_m("itd_auditlog", ["itd_name", "itd_actoremail", "itd_action", "itd_targettable", "itd_targetrecord", "itd_source", "itd_outcome", "createdon"],
    [("itd_name", "Summary"), ("itd_actoremail", "Actor"), ("itd_action", "Action"), ("itd_targettable", "Target Table"), ("itd_targetrecord", "Target Record"),
     ("itd_source", "Source"), ("itd_outcome", "Outcome"), ("createdon", "Logged On")], [("Logged On", "type datetime")])))

ASSETS_M = """let
    Source = SharePoint.Tables(SharePointSite, [Implementation = "2.0", ViewMode = "All"]),
    Items = Source{[Id = HardwareAssetsListId]}[Items],
    Kept = Table.SelectColumns(Items, {"Title", "DeviceType", "Model", "SerialNumber", "AssignedToEmail", "AssetStatus", "PurchaseDate", "WarrantyExpires"}, MissingField.UseNull),
    Renamed = Table.RenameColumns(Kept, {{"Title", "Asset"}, {"DeviceType", "Device Type"}, {"SerialNumber", "Serial Number"}, {"AssignedToEmail", "Assigned To"}, {"AssetStatus", "Asset Status"}, {"PurchaseDate", "Purchased On"}, {"WarrantyExpires", "Warranty Ends On"}}),
    Flattened = Table.TransformColumns(Renamed, {{"Device Type", each if _ is record then Record.FieldOrDefault(_, "Value") else _, type text}, {"Asset Status", each if _ is record then Record.FieldOrDefault(_, "Value") else _, type text}}),
    Typed = Table.TransformColumnTypes(Flattened, {{"Asset", type text}, {"Model", type text}, {"Serial Number", type text}, {"Assigned To", type text}, {"Purchased On", type date}, {"Warranty Ends On", type date}})
in
    Typed"""
table("Assets", [
    col("Asset", "string", "Asset"),
    col("Device Type", "string", "Device Type"),
    col("Model", "string", "Model"),
    col("Serial Number", "string", "Serial Number"),
    col("Assigned To", "string", "Assigned To"),
    col("Asset Status", "string", "Asset Status"),
    col("Purchased On", "dateTime", "Purchased On", fmt="dd mmm yyyy"),
    col("Warranty Ends On", "dateTime", "Warranty Ends On", fmt="dd mmm yyyy"),
    col("Warranty Days Left", "int64", expr="IF(NOT ISBLANK(Assets[Warranty Ends On]), DATEDIFF(TODAY(), Assets[Warranty Ends On], DAY))", fmt="#,0", summ="none"),
    col("Warranty Band", "string", expr="""
            SWITCH(TRUE(),
                ISBLANK(Assets[Warranty Days Left]), "Unknown",
                Assets[Warranty Days Left] < 0, "Expired",
                Assets[Warranty Days Left] <= 45, "Ends within 45 days",
                Assets[Warranty Days Left] <= 180, "Ends within 6 months",
                "Covered")"""),
], ("m", ASSETS_M))

# Measures -------------------------------------------------------------
M = []
def m(n, e, f=None, folder=None, d=None): M.append(meas(n, e, f, folder, d))
F1, F2, F3, F4, F5, F6 = "1 Volume", "2 SLA", "3 Speed", "4 Trend", "5 Platform", "6 Formatting"
m("Tickets", "COUNTROWS(Tickets)", "#,0", F1, "Tickets created in the filter context.")
m("Open Tickets", 'CALCULATE([Tickets], \'Status\'[Stage] = "Open")', "#,0", F1)
m("Resolved Tickets", 'CALCULATE([Tickets], \'Status\'[Stage] = "Done")', "#,0", F1)
m("Critical Open", 'CALCULATE([Open Tickets], Priority[Priority] = "Critical")', "#,0", F1)
m("Critical Share %", 'DIVIDE(CALCULATE([Tickets], Priority[Priority] IN {"Critical", "High"}), [Tickets])', "0.0%", F1, "Share of tickets raised as High or Critical.")
m("Open Breached", 'CALCULATE([Open Tickets], Tickets[Is Breached] = TRUE())', "#,0", F2, "Open tickets already past their SLA due time.")
m("Due Next 24h", """
VAR _now = NOW()
RETURN
    CALCULATE(
        [Open Tickets],
        Tickets[SLA Due On] > _now,
        Tickets[SLA Due On] <= _now + 1
    )""", "#,0", F2, "Open tickets that breach in the next 24 hours unless worked.")
m("SLA Met %", """
VAR _done = [Resolved Tickets]
VAR _met = CALCULATE([Resolved Tickets], Tickets[Met SLA] = TRUE())
RETURN DIVIDE(_met, _done)""", "0.0%", F2, "Resolved tickets closed inside their SLA.")
m("SLA Met % Target", "0.9", "0%", F2)
m("SLA Gap pts", "([SLA Met %] - [SLA Met % Target]) * 100", "+0.0;-0.0;0.0", F2)
m("SLA Met % PM", "CALCULATE([SLA Met %], DATEADD('Date'[Date], -1, MONTH))", "0.0%", F2)
m("Avg Resolution Hours", "AVERAGEX(FILTER(Tickets, Tickets[Is Done]), Tickets[Resolution Hours])", "#,0.0", F3)
m("Median Resolution Hours", "MEDIANX(FILTER(Tickets, Tickets[Is Done]), Tickets[Resolution Hours])", "#,0.0", F3)
m("P90 Resolution Hours", "PERCENTILEX.INC(FILTER(Tickets, Tickets[Is Done]), Tickets[Resolution Hours], 0.9)", "#,0.0", F3, "Ninety per cent of tickets close faster than this.")
m("Avg Open Age Hours", 'AVERAGEX(FILTER(Tickets, NOT Tickets[Is Done]), Tickets[Age Hours])', "#,0.0", F3)
m("Backlog", """
VAR _day = MAX('Date'[Date])
RETURN
    CALCULATE(
        COUNTROWS(Tickets),
        REMOVEFILTERS('Date'),
        Tickets[Created Date] <= _day,
        OR(NOT Tickets[Is Done], Tickets[Resolved Date] > _day)
    )""", "#,0", F4, "Tickets open at the end of each day, rebuilt from created and resolved dates.")
m("Resolved In Period", """
CALCULATE(
    COUNTROWS(Tickets),
    USERELATIONSHIP(Tickets[Resolved Date], 'Date'[Date]),
    Tickets[Is Done] = TRUE()
)""", "#,0", F4)
m("Net Flow", "[Tickets] - [Resolved In Period]", "+#,0;-#,0;0", F4, "Positive means the backlog grew.")
m("Tickets PM", "CALCULATE([Tickets], DATEADD('Date'[Date], -1, MONTH))", "#,0", F4)
m("Tickets MoM %", "DIVIDE([Tickets] - [Tickets PM], [Tickets PM])", "+0%;-0%;0%", F4)
m("Tickets 7d Avg", """
DIVIDE(
    CALCULATE([Tickets], DATESINPERIOD('Date'[Date], MAX('Date'[Date]), -7, DAY)),
    7
)""", "#,0.0", F4)
m("Tickets YTD", "TOTALYTD([Tickets], 'Date'[Date])", "#,0", F4)
m("Services", "COUNTROWS(Services)", "#,0", F5)
m("Services Degraded", 'COUNTROWS(FILTER(Services, NOT Services[Is Healthy]))', "#,0", F5)
m("Service Health %", 'DIVIDE(COUNTROWS(FILTER(Services, Services[Is Healthy])), [Services])', "0%", F5)
m("Sign-in Attempts", "COUNTROWS('Sign-ins')", "#,0", F5)
m("Denied Sign-ins", "CALCULATE([Sign-in Attempts], 'Sign-ins'[Outcome] = \"Denied\")", "#,0", F5)
m("Denial Rate %", "DIVIDE([Denied Sign-ins], [Sign-in Attempts])", "0.0%", F5)
m("Admin Changes", "COUNTROWS('Audit Log')", "#,0", F5)
m("Agent Changes", "CALCULATE([Admin Changes], 'Audit Log'[Channel] = \"Admin agent\")", "#,0", F5)
m("Failed Changes", "CALCULATE([Admin Changes], 'Audit Log'[Outcome] IN {\"Failed\", \"Denied\"})", "#,0", F5)
m("Assets", "COUNTROWS(Assets)", "#,0", F5)
m("Assets Assigned %", "DIVIDE(COUNTROWS(FILTER(Assets, NOT ISBLANK(Assets[Assigned To]))), [Assets])", "0%", F5)
m("Warranty Ending 45d", 'COUNTROWS(FILTER(Assets, Assets[Warranty Band] = "Ends within 45 days"))', "#,0", F5)
m("SLA Color", """
SWITCH(TRUE(),
    ISBLANK([SLA Met %]), "#8A94A6",
    [SLA Met %] >= [SLA Met % Target], "#2E9E6B",
    [SLA Met %] >= 0.75, "#E3A008",
    "#D64545")""", None, F6, "Traffic-light colour for SLA visuals.")
m("Health Color", 'IF([Services Degraded] = 0, "#2E9E6B", "#D64545")', None, F6)
m("Header Subtitle", '''
VAR _from = MIN('Date'[Date])
VAR _to = MIN(MAX('Date'[Date]), TODAY())
RETURN "Tickets created " & FORMAT(_from, "d mmm yyyy") & " to " & FORMAT(_to, "d mmm yyyy") & "  |  Refreshed " & FORMAT(NOW(), "d mmm yyyy hh:nn")''', None, F6)
m("SLA Headline", '''
VAR _p = [SLA Met %]
RETURN IF(ISBLANK(_p), "No resolved tickets yet",
    FORMAT(_p, "0%") & " of tickets met SLA, " & FORMAT(ABS([SLA Gap pts]), "0.0") & IF([SLA Gap pts] >= 0, " pts above", " pts below") & " the 90% target")''', None, F6)
table("_Measures", [col("Dummy", "string", "Dummy", hidden=True)], ("m", 'let\n    Source = #table(type table [Dummy = text], {})\nin\n    Source'), M)

REL = [
    ("Tickets", "Created Date", "Date", "Date", True),
    ("Tickets", "SLA Due Date", "Date", "Date", False),
    ("Tickets", "Resolved Date", "Date", "Date", False),
    ("Tickets", "Priority Key", "Priority", "Priority Key", True),
    ("Tickets", "Status Key", "Status", "Status Key", True),
    ("Tickets", "Category Key", "Category", "Category Key", True),
    ("Sign-ins", "Sign-in Date", "Date", "Date", True),
    ("Audit Log", "Logged Date", "Date", "Date", True),
    ("Assets", "Warranty Ends On", "Date", "Date", False),
]

# ------------------------------------------------------------------ writers
def tmdl_table(name, spec):
    cols, part, measures, extra = spec
    L = [f"table {q(name)}", f"\tlineageTag: {lt('t', name)}"]
    if extra: L.append("\t" + extra)
    L.append("")
    for mm in measures:
        e = mm["expr"].strip("\n")
        if mm["desc"]: L.append(f"\t/// {mm['desc']}")
        if "\n" in e:
            L.append(f"\tmeasure {q(mm['name'])} =")
            L.append(ind(e, 3))
        else:
            L.append(f"\tmeasure {q(mm['name'])} = {e}")
        if mm["fmt"]: L.append(f"\t\tformatString: {mm['fmt']}")
        if mm["folder"]: L.append(f"\t\tdisplayFolder: {mm['folder']}")
        L.append(f"\t\tlineageTag: {lt('m', name, mm['name'])}")
        L.append("")
    for c in cols:
        if c["expr"]:
            e = c["expr"].strip("\n")
            if "\n" in e:
                L.append(f"\tcolumn {q(c['name'])} =")
                L.append(ind("\n".join(l.strip() for l in e.split("\n") if l.strip()), 3))
            else:
                L.append(f"\tcolumn {q(c['name'])} = {e}")
        else:
            L.append(f"\tcolumn {q(c['name'])}")
        L.append(f"\t\tdataType: {c['dtype']}")
        if c["key"]: L.append("\t\tisKey")
        if c["hidden"]: L.append("\t\tisHidden")
        if c["fmt"]: L.append(f"\t\tformatString: {c['fmt']}")
        if c["folder"]: L.append(f"\t\tdisplayFolder: {c['folder']}")
        L.append(f"\t\tlineageTag: {lt('c', name, c['name'])}")
        L.append(f"\t\tsummarizeBy: {c['summ']}")
        if c["src"]: L.append(f"\t\tsourceColumn: {c['src']}")
        if c["sortby"]: L.append(f"\t\tsortByColumn: {q(c['sortby'])}")
        L.append("")
        L.append("\t\tannotation SummarizationSetBy = Automatic")
        L.append("")
    kind, src = part
    if kind == "calculated":
        L += [f"\tpartition {q(name)} = calculated", "\t\tmode: import", "\t\tsource = ```", ind(src.strip(), 4), "\t\t\t\t```", ""]
    else:
        L += [f"\tpartition {q(name)} = m", "\t\tmode: import", "\t\tsource =", ind(src, 4), ""]
    L.append("\tannotation PBI_ResultType = Table")
    return "\n".join(l for l in L) + "\n"

def build():
    for d in (SM, RP):
        if d.exists(): shutil.rmtree(d)
    D = SM / "definition"
    w(D / "database.tmdl", "database\n\tcompatibilityLevel: 1601\n")
    order = ["_Measures", "Tickets", "Date", "Priority", "Status", "Category", "Services", "Sign-ins", "Audit Log", "Assets"]
    model = ["model Model", "\tculture: en-US", "\tdefaultPowerBIDataSourceVersion: powerBI_V3", "\tdiscourageImplicitMeasures",
             "\tsourceQueryCulture: en-US", "\tdataAccessOptions", "\t\tlegacyRedirects", "\t\treturnErrorValuesAsNull", "",
             f"annotation PBI_QueryOrder = {json.dumps(order)}", "", "annotation __PBI_TimeIntelligenceEnabled = 0", ""]
    model += [f"ref table {q(t)}" for t in order]
    w(D / "model.tmdl", "\n".join(model) + "\n")
    exprs = [
        ("DataverseUrl", "orgfc716184.crm.dynamics.com", "Dataverse environment host (TDS endpoint must be on)."),
        ("SharePointSite", "https://0p1k4.sharepoint.com", "SharePoint site that holds the IT lists."),
        ("HardwareAssetsListId", "b86891fc-ff88-4c5d-aad4-5e3329ba75bb", "GUID of the IT Hardware Assets list."),
    ]
    E = []
    for n, v, d in exprs:
        E += [f"/// {d}", f'expression {n} = "{v}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]',
              f"\tlineageTag: {lt('e', n)}", "", "\tannotation PBI_ResultType = Text", ""]
    w(D / "expressions.tmdl", "\n".join(E))
    R = []
    for ft, fc, tt, tc, active in REL:
        R += [f"relationship {lt('r', ft, fc, tt)}"]
        if not active: R.append("\tisActive: false")
        R += [f"\tfromColumn: {q(ft)}.{q(fc)}", f"\ttoColumn: {q(tt)}.{q(tc)}", ""]
    w(D / "relationships.tmdl", "\n".join(R))
    for t in order:
        w(D / "tables" / f"{t}.tmdl", tmdl_table(t, TABLES[t]))
    w(SM / "definition.pbism", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {}})
    w(ROOT / "ITServiceDesk.pbip", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": "ITServiceDesk.Report"}}], "settings": {"enableAutoRecovery": True}})
    w(ROOT / ".gitignore", "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n")
    import report
    report.build(RP)
    # Fabric Git integration item files, so a workspace can sync this folder from GitHub.
    for d, typ in ((SM, "SemanticModel"), (RP, "Report")):
        w(d / ".platform", {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
                            "metadata": {"type": typ, "displayName": "ITServiceDesk"},
                            "config": {"version": "2.0", "logicalId": lt("platform", typ)}})

if __name__ == "__main__":
    build()
    print("ok")
