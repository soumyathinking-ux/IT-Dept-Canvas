"""Small helpers to write Power Automate (Logic Apps) definitions as Python dicts."""
DV, SP, OL = "shared_commondataserviceforapps", "shared_sharepointonline", "shared_office365"
REFS = {DV: "itd_dataverseconnection", SP: "itd_sharepointconnection", OL: "itd_office365outlookconnection"}
ENV = {
    "site": ("SharePoint Site URL (itd_SharePointSiteUrl)", "itd_SharePointSiteUrl", "https://0p1k4.sharepoint.com"),
    "ann": ("Announcements List (itd_AnnouncementsListId)", "itd_AnnouncementsListId", "e6bf5a88-6995-41d0-b2b1-373805b9a5c9"),
    "hw": ("Hardware Assets List (itd_HardwareAssetsListId)", "itd_HardwareAssetsListId", "b86891fc-ff88-4c5d-aad4-5e3329ba75bb"),
    "app": ("Portal App URL (itd_PortalAppUrl)", "itd_PortalAppUrl", "https://apps.powerapps.com/"),
    "domain": ("Notification Email Domain (itd_NotificationEmailDomain)", "itd_NotificationEmailDomain", "0p1k4.onmicrosoft.com"),
    "esc": ("Escalation Contact Email (itd_EscalationContactEmail)", "itd_EscalationContactEmail", ""),
}
P = {"Low": 174400000, "Medium": 174400001, "High": 174400002, "Critical": 174400003}
S = {"New": 174400000, "In Progress": 174400001, "On Hold": 174400002, "Resolved": 174400003, "Closed": 174400004}
SVC = {"Operational": 174400000, "Degraded": 174400001, "Partial Outage": 174400002, "Major Outage": 174400003, "Under Maintenance": 174400004}

def env(k):
    return f"@parameters('{ENV[k][0]}')"

def envx(k):  # inside an expression
    return f"parameters('{ENV[k][0]}')"

def op(api, operation, params, after=None, **extra):
    a = {"type": "OpenApiConnection", "inputs": {"host": {"apiId": f"/providers/Microsoft.PowerApps/apis/{api}",
         "connectionName": api, "operationId": operation}, "parameters": params,
         "authentication": "@parameters('$authentication')"}, "runAfter": after or {}}
    a.update(extra)
    return a

def dv_list(entity, select=None, filt=None, order=None, top=None, after=None):
    p = {"entityName": entity}
    if select: p["$select"] = select
    if filt: p["$filter"] = filt
    if order: p["$orderby"] = order
    if top: p["$top"] = top
    return op(DV, "ListRecords", p, after)

def dv_update(entity, rid, fields, after=None):
    p = {"entityName": entity, "recordId": rid}
    p.update({f"item/{k}": v for k, v in fields.items()})
    return op(DV, "UpdateRecord", p, after)

def dv_create(entity, fields, after=None):
    p = {"entityName": entity}
    p.update({f"item/{k}": v for k, v in fields.items()})
    return op(DV, "CreateRecord", p, after)

def mail(to, subject, body, after=None, importance="Normal"):
    return op(OL, "SendEmailV2", {"emailMessage/To": to, "emailMessage/Subject": subject,
              "emailMessage/Body": body, "emailMessage/Importance": importance}, after)

def compose(value, after=None):
    return {"type": "Compose", "inputs": value, "runAfter": after or {}}

def cond(expr, yes, no=None, after=None):
    return {"type": "If", "expression": expr, "actions": yes, "else": {"actions": no or {}}, "runAfter": after or {}}

def foreach(items, actions, after=None, concurrency=None):
    a = {"type": "Foreach", "foreach": items, "actions": actions, "runAfter": after or {}}
    if concurrency:
        a["runtimeConfiguration"] = {"concurrency": {"repetitions": concurrency}}
    return a

def init_var(name, typ, value, after=None):
    return {"type": "InitializeVariable", "inputs": {"variables": [{"name": name, "type": typ, "value": value}]},
            "runAfter": after or {}}

def append_var(name, value, after=None):
    return {"type": "AppendToStringVariable", "inputs": {"name": name, "value": value}, "runAfter": after or {}}

def incr(name, after=None):
    return {"type": "IncrementVariable", "inputs": {"name": name, "value": 1}, "runAfter": after or {}}

def setvar(name, value, after=None):
    return {"type": "SetVariable", "inputs": {"name": name, "value": value}, "runAfter": after or {}}

def ok(name):
    return {name: ["Succeeded"]}

def audit(summary, action, table, record, old, new, source, outcome="Succeeded", actor="@{workflow()?['tags']?['flowDisplayName']}", after=None):
    return dv_create("itd_auditlogs", {"itd_name": summary, "itd_actoremail": actor, "itd_action": action,
                     "itd_targettable": table, "itd_targetrecord": record, "itd_oldvalue": old, "itd_newvalue": new,
                     "itd_source": source, "itd_outcome": outcome}, after)

def settings_block(after=None):
    """Load itd_portalsetting rows into one object: outputs('Settings')?['SLA.High.Hours']."""
    return {
        "List_portal_settings": dv_list("itd_portalsettings", "itd_name,itd_value", "statecode eq 0", top=200, after=after),
        "Select_settings_as_pairs": {"type": "Select", "inputs": {"from": "@outputs('List_portal_settings')?['body/value']",
            "select": "@concat('\"', item()?['itd_name'], '\":\"', replace(coalesce(item()?['itd_value'], ''), '\"', ''''), '\"')"},
            "runAfter": ok("List_portal_settings")},
        "Settings": compose("@json(concat('{', join(body('Select_settings_as_pairs'), ','), '}'))", ok("Select_settings_as_pairs")),
        "Get_primary_support_contact": dv_list("itd_supportcontacts", "itd_name,itd_email", "itd_isprimary eq true and statecode eq 0",
                                               top=1, after=ok("Settings")),
        "Support_mailbox": compose("@coalesce(outputs('Settings')?['Escalation.Contact'], first(outputs('Get_primary_support_contact')?['body/value'])?['itd_email'])",
                                   ok("Get_primary_support_contact")),
    }

def setting(key, default):
    return f"coalesce(outputs('Settings')?['{key}'], '{default}')"

def allowed(email_expr):
    return {"endsWith": [f"@toLower(coalesce({email_expr}, ''))", f"@toLower(concat('@', {setting('Notifications.AllowedDomain', '')}))"]}

def try_catch(name_try, actions, source, after=None):
    """Wrap actions in Try; Catch logs a failed audit record and fails the run."""
    return {
        "Try": {"type": "Scope", "actions": actions, "runAfter": after or {}},
        "Catch": {"type": "Scope", "runAfter": {"Try": ["Failed", "TimedOut"]}, "actions": {
            "Log_failure_to_audit": audit(f"{source} failed: @{{workflow()?['run']?['name']}}", "Flow.Error", "flow", "@{workflow()?['run']?['name']}",
                                          "", "@{string(result('Try'))}", source, "Failed"),
            "Fail_run": {"type": "Terminate", "inputs": {"runStatus": "Failed", "runError": {"code": "TryScopeFailed",
                         "message": f"{source} failed; see the Audit Log table."}}, "runAfter": ok("Log_failure_to_audit")}}},
    }

def definition(triggers, actions, envs=(), connectors=(DV,)):
    params = {"$connections": {"defaultValue": {}, "type": "Object"}, "$authentication": {"defaultValue": {}, "type": "SecureObject"}}
    for k in envs:
        n, schema, default = ENV[k]
        params[n] = {"defaultValue": default, "type": "String", "metadata": {"schemaName": schema}}
    return {"properties": {"connectionReferences": {c: {"runtimeSource": "embedded", "connection": {"connectionReferenceLogicalName": REFS[c]},
            "api": {"name": c}} for c in connectors}, "definition": {
            "$schema": "https://schema.management.azure.com/providers/Microsoft.Logic/schemas/2016-06-01/workflowdefinition.json#",
            "contentVersion": "1.0.0.0", "parameters": params, "triggers": triggers, "actions": actions}, "templateName": None},
            "schemaVersion": "1.0.0.0"}

def dv_trigger(entity, message, filtering=None, filterexpr=None):
    p = {"subscriptionRequest/message": message, "subscriptionRequest/entityname": entity, "subscriptionRequest/scope": 4}
    if filtering: p["subscriptionRequest/filteringattributes"] = filtering
    if filterexpr: p["subscriptionRequest/filterexpression"] = filterexpr
    return {"type": "OpenApiConnectionWebhook", "inputs": {"host": {"apiId": f"/providers/Microsoft.PowerApps/apis/{DV}",
            "connectionName": DV, "operationId": "SubscribeWebhookTrigger"}, "parameters": p,
            "authentication": "@parameters('$authentication')"}}

def recurrence(freq, interval, hours=None, minutes=0, weekdays=None, start=None):
    r = {"frequency": freq, "interval": interval, "timeZone": "India Standard Time"}
    sch = {}
    if hours is not None: sch["hours"] = [str(h) for h in hours]; sch["minutes"] = [minutes]
    if weekdays: sch["weekDays"] = weekdays
    if sch: r["schedule"] = sch
    if start: r["startTime"] = start
    return {"type": "Recurrence", "recurrence": r}

def skills_trigger(props):
    return {"type": "Request", "kind": "Skills", "inputs": {"schema": {"type": "object", "properties": {
        k: {"title": t, "type": "string", "description": d, "x-ms-dynamically-added": True, "x-ms-content-hint": "TEXT"}
        for k, (t, d) in props.items()}, "required": list(props)}}}

def skills_response(body, after=None):
    return {"type": "Response", "kind": "Skills", "inputs": {"statusCode": 200, "body": body, "schema": {"type": "object",
            "properties": {k: {"title": k, "type": "string", "x-ms-dynamically-added": True} for k in body}}}, "runAfter": after or {}}
