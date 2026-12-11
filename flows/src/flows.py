"""Defines the IT Service Desk cloud flows and writes flows/*.json for build_solution.py."""
import json
from pathlib import Path
from flowlib import *

OUT = Path(__file__).resolve().parent.parent / "definitions"
FLOWS = []

def add(name, desc, state, triggers, actions, envs=(), connectors=(DV,)):
    d = definition(triggers, actions, envs, connectors)
    d["_name"], d["_description"], d["_state"] = name, desc, state
    FLOWS.append(d)

APP_LINK = f"<p><a href=\"@{{{envx('app')}}}\">Open the IT Service Desk portal</a></p>"
T = "triggerOutputs()?['body/{}']"

# 1 ---------------------------------------------------------------- triage + SLA
hours = ("@int(if(equals(" + T.format("itd_priority") + f", {P['Critical']}), {setting('SLA.Critical.Hours', 4)}, "
         "if(equals(" + T.format("itd_priority") + f", {P['High']}), {setting('SLA.High.Hours', 8)}, "
         "if(equals(" + T.format("itd_priority") + f", {P['Medium']}), {setting('SLA.Medium.Hours', 24)}, {setting('SLA.Low.Hours', 72)}))))")
a = settings_block()
a.update(try_catch("Try", {
    "SLA_hours": compose(hours),
    "SLA_due_on": compose("@addHours(utcNow(), outputs('SLA_hours'))", ok("SLA_hours")),
    "Stamp_SLA_due_date": dv_update("itd_tickets", "@" + T.format("itd_ticketid").replace("@", ""), {"itd_sladueon": "@outputs('SLA_due_on')"}, ok("SLA_due_on")),
    "Requester_is_internal": cond({"and": [allowed(T.format("itd_requesteremail"))]}, {
        "Send_acknowledgement": mail("@{" + T.format("itd_requesteremail") + "}",
            "We received your ticket @{" + T.format("itd_ticketnumber") + "}: @{" + T.format("itd_name") + "}",
            "<p>Hi @{" + T.format("itd_requestername") + "},</p><p>Your request <b>@{" + T.format("itd_ticketnumber") +
            "}</b> is logged with priority <b>@{" + T.format("_itd_priority_label") +
            "}</b>. Our target is to resolve it by <b>@{convertFromUtc(outputs('SLA_due_on'), 'India Standard Time', 'dd MMM yyyy, hh:mm tt')} IST</b>.</p>" + APP_LINK)},
        after=ok("Stamp_SLA_due_date")),
    "High_or_critical": cond({"greaterOrEquals": ["@" + T.format("itd_priority"), P["High"]]}, {
        "Alert_service_desk": mail("@{outputs('Support_mailbox')}",
            "[@{" + T.format("_itd_priority_label") + "}] @{" + T.format("itd_ticketnumber") + "} needs attention",
            "<p><b>@{" + T.format("itd_name") + "}</b></p><p>@{" + T.format("itd_description") + "}</p><p>Requester: @{" + T.format("itd_requestername") +
            "} (@{" + T.format("itd_requesteremail") + "})<br>SLA due: @{convertFromUtc(outputs('SLA_due_on'), 'India Standard Time', 'dd MMM yyyy, hh:mm tt')} IST</p>" + APP_LINK,
            importance="High")}, after=ok("Requester_is_internal")),
    "Audit_triage": audit("SLA set for @{" + T.format("itd_ticketnumber") + "}", "Ticket.SetSLA", "itd_ticket", "@{" + T.format("itd_ticketnumber") + "}",
                          "", "@{outputs('SLA_due_on')}", "Flow: Ticket triage and SLA", after=ok("High_or_critical")),
}, "Ticket triage and SLA", ok("Support_mailbox")))
add("ITSD - Ticket triage and SLA",
    "When a ticket is logged: stamps the SLA due date from its priority (hours come from Portal Settings), acknowledges the requester and alerts the service desk on High or Critical tickets.",
    "on", {"When_a_ticket_is_added": dv_trigger("itd_ticket", 1)}, a, envs=("app",), connectors=(DV, OL))

# 2 ---------------------------------------------------------------- SLA breach escalation
nextp = f"@if(less(items('For_each_breached_ticket')?['itd_priority'], {P['Critical']}), add(items('For_each_breached_ticket')?['itd_priority'], 1), {P['Critical']})"
newhours = ("@int(if(equals(outputs('Bumped_priority'), " + str(P['Critical']) + f"), {setting('SLA.Critical.Hours', 4)}, "
            "if(equals(outputs('Bumped_priority'), " + str(P['High']) + f"), {setting('SLA.High.Hours', 8)}, {setting('SLA.Medium.Hours', 24)})))")
row = ("<tr><td>@{items('For_each_breached_ticket')?['itd_ticketnumber']}</td><td>@{items('For_each_breached_ticket')?['itd_name']}</td>"
       "<td>@{items('For_each_breached_ticket')?['itd_priority@OData.Community.Display.V1.FormattedValue']}</td>"
       "<td>@{convertFromUtc(items('For_each_breached_ticket')?['itd_sladueon'], 'India Standard Time', 'dd MMM, hh:mm tt')}</td>"
       "<td>@{div(sub(ticks(utcNow()), ticks(items('For_each_breached_ticket')?['itd_sladueon'])), 36000000000)} h</td></tr>")
a = settings_block()
a["Init_rows"] = init_var("Rows", "string", "", ok("Support_mailbox"))
a["Init_count"] = init_var("Breaches", "integer", 0, ok("Init_rows"))
a.update(try_catch("Try", {
    "List_breached_tickets": dv_list("itd_tickets", "itd_ticketid,itd_ticketnumber,itd_name,itd_priority,itd_sladueon,itd_requesteremail",
        f"(itd_ticketstatus eq {S['New']} or itd_ticketstatus eq {S['In Progress']}) and itd_sladueon ne null and itd_sladueon lt @{{utcNow()}}", "itd_sladueon asc", 250),
    "For_each_breached_ticket": foreach("@outputs('List_breached_tickets')?['body/value']", {
        "Bumped_priority": compose(nextp),
        "New_SLA_hours": compose(newhours, ok("Bumped_priority")),
        "Escalate_and_rebaseline": dv_update("itd_tickets", "@items('For_each_breached_ticket')?['itd_ticketid']",
            {"itd_priority": "@outputs('Bumped_priority')", "itd_sladueon": "@addHours(utcNow(), outputs('New_SLA_hours'))"}, ok("New_SLA_hours")),
        "Add_row": append_var("Rows", row, ok("Escalate_and_rebaseline")),
        "Count_breach": incr("Breaches", ok("Add_row")),
        "Audit_escalation": audit("SLA breached: @{items('For_each_breached_ticket')?['itd_ticketnumber']} escalated", "Ticket.Escalate", "itd_ticket",
            "@{items('For_each_breached_ticket')?['itd_ticketnumber']}", "@{items('For_each_breached_ticket')?['itd_priority']}",
            "@{outputs('Bumped_priority')}", "Flow: SLA breach escalation", after=ok("Count_breach")),
    }, ok("List_breached_tickets"), concurrency=1),
    "Any_breaches": cond({"greater": ["@variables('Breaches')", 0]}, {
        "Send_breach_digest": mail("@{outputs('Support_mailbox')}", "SLA breach digest: @{variables('Breaches')} ticket(s) escalated",
            "<p>These open tickets passed their SLA due time. Each one moved up one priority level and got a fresh SLA window.</p>"
            "<table border=\"1\" cellpadding=\"6\" style=\"border-collapse:collapse;font-family:Segoe UI\"><tr style=\"background:#1E1B4B;color:#fff\">"
            "<th>Ticket</th><th>Title</th><th>Was</th><th>Was due (IST)</th><th>Overdue</th></tr>@{variables('Rows')}</table>" + APP_LINK, importance="High")},
        after=ok("For_each_breached_ticket")),
}, "SLA breach escalation", ok("Init_count")))
add("ITSD - SLA breach escalation",
    "Hourly: finds open tickets past their SLA due time, raises each one priority level (up to Critical), starts a new SLA window and sends the service desk one digest.",
    "on", {"Every_hour": recurrence("Hour", 1)}, a, envs=("app",), connectors=(DV, OL))

# 3 ---------------------------------------------------------------- status change notices
st = T.format("itd_ticketstatus")
a = settings_block()
a.update(try_catch("Try", {
    "Status_label": compose("@{" + T.format("_itd_ticketstatus_label") + "}"),
    "Notify_on_status": {"type": "Switch", "expression": "@" + st, "runAfter": ok("Status_label"), "cases": {
        "In_progress": {"case": S["In Progress"], "actions": {"Internal_1": cond({"and": [allowed(T.format("itd_requesteremail"))]}, {
            "Mail_in_progress": mail("@{" + T.format("itd_requesteremail") + "}", "@{" + T.format("itd_ticketnumber") + "} is being worked on",
                "<p>Hi @{" + T.format("itd_requestername") + "},</p><p>An IT agent has picked up <b>@{" + T.format("itd_name") + "}</b>.</p>" + APP_LINK)})}},
        "Resolved": {"case": S["Resolved"], "actions": {"Internal_2": cond({"and": [allowed(T.format("itd_requesteremail"))]}, {
            "Mail_resolved": mail("@{" + T.format("itd_requesteremail") + "}", "Resolved: @{" + T.format("itd_ticketnumber") + "} @{" + T.format("itd_name") + "}",
                "<p>Hi @{" + T.format("itd_requestername") + "},</p><p>We marked your ticket as resolved.</p><blockquote>@{coalesce(" + T.format("itd_resolution") +
                ", 'No resolution notes were added.')}</blockquote><p>If the problem is still there, open the ticket in the portal and set it back to In Progress within @{"
                + setting('AutoClose.Days', 5) + "} days; after that it closes automatically.</p>" + APP_LINK)})}},
        "Closed": {"case": S["Closed"], "actions": {"Internal_3": cond({"and": [allowed(T.format("itd_requesteremail"))]}, {
            "Mail_closed": mail("@{" + T.format("itd_requesteremail") + "}", "Closed: @{" + T.format("itd_ticketnumber") + "}",
                "<p>Hi @{" + T.format("itd_requestername") + "},</p><p>Ticket <b>@{" + T.format("itd_name") + "}</b> is now closed. Log a new ticket any time you need help.</p>" + APP_LINK)})}},
    }, "default": {"actions": {}}},
    "Audit_status": audit("@{" + T.format("itd_ticketnumber") + "} is now @{outputs('Status_label')}", "Ticket.StatusNotice", "itd_ticket",
        "@{" + T.format("itd_ticketnumber") + "}", "", "@{outputs('Status_label')}", "Flow: Ticket status notices", after=ok("Notify_on_status")),
}, "Ticket status notices", ok("Support_mailbox")))
add("ITSD - Ticket status notices",
    "When a ticket's status changes: tells the requester it is in progress, resolved (with the resolution and how to reopen) or closed.",
    "on", {"When_ticket_status_changes": dv_trigger("itd_ticket", 3, "itd_ticketstatus")}, a, envs=("app",), connectors=(DV, OL))

# 4 ---------------------------------------------------------------- auto-close
a = settings_block()
a["Init_closed"] = init_var("Closed", "integer", 0, ok("Support_mailbox"))
a.update(try_catch("Try", {
    "Cutoff": compose(f"@addDays(utcNow(), mul(-1, int({setting('AutoClose.Days', 5)})))"),
    "List_stale_resolved_tickets": dv_list("itd_tickets", "itd_ticketid,itd_ticketnumber,itd_resolution",
        f"itd_ticketstatus eq {S['Resolved']} and modifiedon lt @{{outputs('Cutoff')}}", top=500, after=ok("Cutoff")),
    "For_each_stale_ticket": foreach("@outputs('List_stale_resolved_tickets')?['body/value']", {
        "Close_ticket": dv_update("itd_tickets", "@items('For_each_stale_ticket')?['itd_ticketid']", {"itd_ticketstatus": S["Closed"],
            "itd_resolution": f"@{{coalesce(items('For_each_stale_ticket')?['itd_resolution'], '')}}\n[Auto-closed @{{formatDateTime(utcNow(), 'yyyy-MM-dd')}}: no reply within @{{{setting('AutoClose.Days', 5)}}} days of resolution]"}),
        "Count_closed": incr("Closed", ok("Close_ticket")),
        "Audit_close": audit("Auto-closed @{items('For_each_stale_ticket')?['itd_ticketnumber']}", "Ticket.AutoClose", "itd_ticket",
            "@{items('For_each_stale_ticket')?['itd_ticketnumber']}", "Resolved", "Closed", "Flow: Auto-close resolved tickets", after=ok("Count_closed")),
    }, ok("List_stale_resolved_tickets"), concurrency=5),
}, "Auto-close resolved tickets", ok("Init_closed")))
add("ITSD - Auto-close resolved tickets",
    "Daily at 02:00 IST: closes tickets that stayed Resolved longer than AutoClose.Days (Portal Settings) so the backlog and SLA reports stay accurate.",
    "on", {"Daily_0200_IST": recurrence("Day", 1, hours=[2])}, a, connectors=(DV,))

# 5 ---------------------------------------------------------------- outage -> SharePoint banner
state = T.format("itd_servicestate")
sev = (f"@if(equals({state}, {SVC['Major Outage']}), 'Critical', if(equals({state}, {SVC['Partial Outage']}), 'Critical', 'Advisory'))")
a = try_catch("Try", {
    "State_label": compose("@{" + T.format("_itd_servicestate_label") + "}"),
    "Back_to_operational": cond({"equals": ["@" + state, SVC["Operational"]]}, {
        "Find_open_banners": op(SP, "GetItems", {"dataset": env("site"), "table": env("ann"),
            "$filter": "IsPinned eq 1 and startswith(Title, '@{replace(" + T.format("itd_name") + ", '''', '''''')}')", "$top": 50}),
        "Expire_each_banner": foreach("@outputs('Find_open_banners')?['body/value']", {
            "Unpin_and_expire": op(SP, "PatchItem", {"dataset": env("site"), "table": env("ann"), "id": "@items('Expire_each_banner')?['ID']",
                "item/Title": "@items('Expire_each_banner')?['Title']", "item/IsPinned": False, "item/ExpiresOn": "@utcNow()"})}, ok("Find_open_banners")),
        "Post_restored_notice": op(SP, "PostItem", {"dataset": env("site"), "table": env("ann"),
            "item/Title": "@{" + T.format("itd_name") + "} is back to normal", "item/Body": "@{coalesce(" + T.format("itd_statusmessage") + ", 'The service is fully operational again.')}",
            "item/Severity/Value": "Info", "item/PublishOn": "@utcNow()", "item/ExpiresOn": "@addDays(utcNow(), 1)", "item/IsPinned": False}, ok("Expire_each_banner")),
    }, {
        "Post_outage_banner": op(SP, "PostItem", {"dataset": env("site"), "table": env("ann"),
            "item/Title": "@{" + T.format("itd_name") + "}: @{outputs('State_label')}",
            "item/Body": "@{coalesce(" + T.format("itd_statusmessage") + ", 'We are aware of the issue and working on it. Updates will follow here.')}",
            "item/Severity/Value": sev, "item/PublishOn": "@utcNow()", "item/ExpiresOn": "@addDays(utcNow(), 3)", "item/IsPinned": True}),
    }, ok("State_label")),
    "Audit_service": audit("@{" + T.format("itd_name") + "} set to @{outputs('State_label')}; announcement synced", "Service.AnnouncementSync",
        "itd_itservice", "@{" + T.format("itd_name") + "}", "", "@{outputs('State_label')}", "Flow: Outage announcement sync", after=ok("Back_to_operational")),
}, "Outage announcement sync")
add("ITSD - Outage announcement sync",
    "When a service's state changes on the status board: posts a pinned banner to the IT Announcements list for an outage, degradation or maintenance, and expires it with an all-clear when the service is Operational again.",
    "on", {"When_service_state_changes": dv_trigger("itd_itservice", 3, "itd_servicestate")}, a, envs=("site", "ann"), connectors=(DV, SP))

# 6 ---------------------------------------------------------------- warranty watch
it = "items('For_each_expiring_device')"
row = (f"<tr><td>@{{{it}?['Title']}}</td><td>@{{{it}?['SerialNumber']}}</td><td>@{{{it}?['AssignedToEmail']}}</td>"
       f"<td>@{{formatDateTime({it}?['WarrantyExpires'], 'dd MMM yyyy')}}</td><td>@{{outputs('Ticket_action')}}</td></tr>")
a = settings_block()
a["Init_rows"] = init_var("Rows", "string", "", ok("Support_mailbox"))
a["Init_count"] = init_var("Expiring", "integer", 0, ok("Init_rows"))
a.update(try_catch("Try", {
    "Horizon": compose(f"@formatDateTime(addDays(utcNow(), int({setting('Warranty.WarningDays', 45)})), 'yyyy-MM-dd')"),
    "Get_expiring_devices": op(SP, "GetItems", {"dataset": env("site"), "table": env("hw"),
        "$filter": "WarrantyExpires le '@{outputs('Horizon')}' and WarrantyExpires ge '@{formatDateTime(utcNow(), 'yyyy-MM-dd')}' and AssetStatus ne 'Retired'",
        "$top": 500}, ok("Horizon")),
    "For_each_expiring_device": foreach("@outputs('Get_expiring_devices')?['body/value']", {
        "Find_open_warranty_ticket": dv_list("itd_tickets", "itd_ticketnumber",
            f"contains(itd_name, '@{{{it}?['SerialNumber']}}') and itd_ticketstatus ne {S['Closed']} and itd_ticketstatus ne {S['Resolved']}", top=1),
        "Already_tracked": cond({"greater": ["@length(outputs('Find_open_warranty_ticket')?['body/value'])", 0]}, {
            "Note_existing": compose("Already open: @{first(outputs('Find_open_warranty_ticket')?['body/value'])?['itd_ticketnumber']}")}, {
            "Raise_warranty_ticket": dv_create("itd_tickets", {"itd_name": f"Warranty ending: @{{{it}?['Title']}} (@{{{it}?['SerialNumber']}})",
                "itd_description": f"Warranty for @{{{it}?['Model']}} serial @{{{it}?['SerialNumber']}} ends on @{{formatDateTime({it}?['WarrantyExpires'], 'dd MMM yyyy')}}. Decide: extend cover, plan a replacement or retire the device.",
                "itd_category": 174400000, "itd_priority": P["Low"], "itd_ticketstatus": S["New"],
                "itd_requestername": "IT Asset Watch", "itd_requesteremail": f"@{{coalesce({it}?['AssignedToEmail'], outputs('Support_mailbox'))}}"}),
            "Note_created": compose("Created ticket")}, ok("Find_open_warranty_ticket")),
        "Ticket_action": compose("@{coalesce(outputs('Note_existing'), outputs('Note_created'))}", ok("Already_tracked")),
        "Add_row": append_var("Rows", row, ok("Ticket_action")),
        "Count_device": incr("Expiring", ok("Add_row")),
    }, ok("Get_expiring_devices"), concurrency=1),
    "Any_expiring": cond({"greater": ["@variables('Expiring')", 0]}, {
        "Send_warranty_digest": mail("@{outputs('Support_mailbox')}", "Warranty watch: @{variables('Expiring')} device(s) expire within @{" + setting('Warranty.WarningDays', 45) + "} days",
            "<table border=\"1\" cellpadding=\"6\" style=\"border-collapse:collapse;font-family:Segoe UI\"><tr style=\"background:#1E1B4B;color:#fff\">"
            "<th>Device</th><th>Serial</th><th>Assigned to</th><th>Warranty ends</th><th>Ticket</th></tr>@{variables('Rows')}</table>")},
        after=ok("For_each_expiring_device")),
    "Audit_warranty": audit("Warranty watch checked @{variables('Expiring')} device(s)", "Asset.WarrantyWatch", "IT Hardware Assets", "weekly run",
        "", "@{variables('Expiring')}", "Flow: Warranty expiry watch", after=ok("Any_expiring")),
}, "Warranty expiry watch", ok("Init_count")))
add("ITSD - Warranty expiry watch",
    "Mondays 09:00 IST: finds SharePoint hardware whose warranty ends within Warranty.WarningDays, raises one Low hardware ticket per device (no duplicates) and sends a digest.",
    "on", {"Monday_0900_IST": recurrence("Week", 1, hours=[9], weekdays=["Monday"])}, a, envs=("site", "hw"), connectors=(DV, SP, OL))

# 7 ---------------------------------------------------------------- lockout guard
em = T.format("itd_email")
a = settings_block()
a.update(try_catch("Try", {
    "Window_start": compose(f"@addMinutes(utcNow(), mul(-1, int({setting('Lockout.WindowMinutes', 15)})))"),
    "Count_recent_denials": dv_list("itd_signinlogs", "itd_signinlogid",
        "itd_email eq '@{replace(" + em + ", '''', '''''')}' and itd_outcome eq 174400001 and createdon ge @{outputs('Window_start')}", top=50, after=ok("Window_start")),
    "Over_threshold": cond({"greaterOrEquals": ["@length(outputs('Count_recent_denials')?['body/value'])", f"@int({setting('Lockout.Threshold', 5)})"]}, {
        "Find_portal_user": dv_list("itd_portalusers", "itd_portaluserid,itd_accessstatus", "itd_email eq '@{replace(" + em + ", '''', '''''')}' and itd_accessstatus eq 174400000", top=1),
        "Lock_if_active": foreach("@outputs('Find_portal_user')?['body/value']", {
            "Lock_account": dv_update("itd_portalusers", "@items('Lock_if_active')?['itd_portaluserid']", {"itd_accessstatus": 174400002}),
            "Audit_lock": audit("Portal account locked after repeated failed sign-ins: @{" + em + "}", "PortalUser.Lock", "itd_portaluser", "@{" + em + "}",
                "Active", "Locked", "Flow: Sign-in lockout guard", after=ok("Lock_account")),
            "Alert_security": mail("@{outputs('Support_mailbox')}", "Portal account locked: @{" + em + "}",
                "<p>@{length(outputs('Count_recent_denials')?['body/value'])} denied sign-ins in the last @{" + setting('Lockout.WindowMinutes', 15) +
                "} minutes. The portal account is now Locked. An IT Administrator can unlock it in the Users screen after checking with the user.</p>",
                after=ok("Audit_lock"), importance="High"),
        }, ok("Find_portal_user"))}, after=ok("Count_recent_denials")),
}, "Sign-in lockout guard", ok("Support_mailbox")))
add("ITSD - Sign-in lockout guard",
    "When a denied sign-in is logged: if the same email failed Lockout.Threshold times inside Lockout.WindowMinutes, locks the portal account, audits it and alerts the service desk.",
    "on", {"When_a_denied_signin_is_logged": dv_trigger("itd_signinlog", 1, filterexpr="itd_outcome eq 174400001")}, a, connectors=(DV, OL))

# 8 ---------------------------------------------------------------- settings guard
DEFAULTS = [("SLA.Critical.Hours", "4", "Number", "Hours to resolve a Critical ticket."),
            ("SLA.High.Hours", "8", "Number", "Hours to resolve a High ticket."),
            ("SLA.Medium.Hours", "24", "Number", "Hours to resolve a Medium ticket."),
            ("SLA.Low.Hours", "72", "Number", "Hours to resolve a Low ticket."),
            ("AutoClose.Days", "5", "Number", "Days a Resolved ticket waits for the requester before it closes automatically."),
            ("Warranty.WarningDays", "45", "Number", "How far ahead the warranty watch looks."),
            ("Lockout.Threshold", "5", "Number", "Denied sign-ins that lock a portal account."),
            ("Lockout.WindowMinutes", "15", "Number", "Window for counting denied sign-ins."),
            ("Notifications.AllowedDomain", env("domain"), "Text", "Flows only email addresses in this domain, so test data never mails outsiders."),
            ("Escalation.Contact", env("esc"), "Email", "Who gets SLA and security alerts. Empty means the primary support contact.")]
a = try_catch("Try", {
    "Defaults": compose([{"key": k, "value": v, "type": t, "desc": d} for k, v, t, d in DEFAULTS]),
    "List_existing_settings": dv_list("itd_portalsettings", "itd_name", top=500, after=ok("Defaults")),
    "Existing_keys": {"type": "Select", "inputs": {"from": "@outputs('List_existing_settings')?['body/value']", "select": "@item()?['itd_name']"},
                      "runAfter": ok("List_existing_settings")},
    "Missing_settings": {"type": "Query", "inputs": {"from": "@outputs('Defaults')", "where": "@not(contains(body('Existing_keys'), item()?['key']))"},
                         "runAfter": ok("Existing_keys")},
    "Create_missing": foreach("@body('Missing_settings')", {
        "Create_setting": dv_create("itd_portalsettings", {"itd_name": "@items('Create_missing')?['key']", "itd_value": "@items('Create_missing')?['value']",
            "itd_valuetype": "@items('Create_missing')?['type']", "itd_description": "@items('Create_missing')?['desc']"}),
        "Audit_setting": audit("Default setting restored: @{items('Create_missing')?['key']}", "Setting.Restore", "itd_portalsetting",
            "@{items('Create_missing')?['key']}", "", "@{items('Create_missing')?['value']}", "Flow: Portal settings guard", after=ok("Create_setting")),
    }, ok("Missing_settings")),
}, "Portal settings guard")
add("ITSD - Portal settings guard",
    "Daily at 01:00 IST (and once when turned on): makes sure every configuration key the flows and admin agent rely on exists, restoring any missing default and auditing it.",
    "on", {"Daily_0100_IST": recurrence("Day", 1)}, a, envs=("domain", "esc"), connectors=(DV,))

if __name__ == "__main__":
    import admin_flows
    FLOWS.extend(admin_flows.build())
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.json"): f.unlink()
    for i, d in enumerate(FLOWS, 1):
        (OUT / f"{i:02d}-{''.join(c for c in d['_name'] if c.isalnum())}.json").write_text(json.dumps(d, indent=2))
    print(len(FLOWS), "flows")
