"""Flows the Copilot Studio admin agent calls. Each re-checks the caller is an IT Administrator and audits."""
from flowlib import *

TB = "triggerBody()?['{}']"
ADMIN_ROLE, ACTIVE = 174400002, 174400000

def admin_lookup(after=None):
    return dv_list("itd_portalusers", "itd_name,itd_email",
                   f"itd_email eq '@{{replace(toLower(trim({TB.format('actorEmail')})), '''', '''''')}}' and itd_portalrole eq {ADMIN_ROLE} and itd_accessstatus eq {ACTIVE}",
                   top=1, after=after)

def result(msg, old="", new="", outcome="Succeeded", table=None, after=None, prefix=""):
    acts = {f"{prefix}Set_result": setvar("Result", msg, after),
            f"{prefix}Set_old": setvar("Old", old, ok(f"{prefix}Set_result")),
            f"{prefix}Set_new": setvar("New", new, ok(f"{prefix}Set_old")),
            f"{prefix}Set_outcome": setvar("Outcome", outcome, ok(f"{prefix}Set_new"))}
    last = f"{prefix}Set_outcome"
    if table:
        acts[f"{prefix}Set_table"] = setvar("Table", table, ok(last)); last = f"{prefix}Set_table"
    return acts, last

def found(list_action, yes, not_found_msg, prefix):
    nf, _ = result(not_found_msg, outcome="Failed", prefix=prefix + "NF_")
    return cond({"greater": [f"@length(outputs('{list_action}')?['body/value'])", 0]}, yes, nf, ok(list_action))

def build():
    flows = []
    # A --------------------------------------------------------- verify admin
    acts = {"Find_admin": admin_lookup(),
            "Respond": skills_response({"isAdmin": "@{if(greater(length(outputs('Find_admin')?['body/value']), 0), 'true', 'false')}",
                                        "displayName": "@{coalesce(first(outputs('Find_admin')?['body/value'])?['itd_name'], '')}"}, ok("Find_admin"))}
    d = definition({"manual": skills_trigger({"actorEmail": ("Actor email", "Email of the signed-in agent user")})}, acts)
    d.update(_name="ITSD Admin - Verify administrator", _state="on",
             _description="Called by the IT admin agent at the start of every admin conversation: returns whether the signed-in user is an active IT Administrator in Portal Users.")
    flows.append(d)

    # B --------------------------------------------------------- apply change
    tgt, val, note = TB.format("target"), TB.format("value"), TB.format("note")
    tgtq = f"replace(trim({tgt}), '''', '''''')"
    cases = {}

    def ticket_case(code, label, field, mapping_name, mapping):
        acts, last = result(f"@{{concat('{label} for ', outputs('Find_ticket_{code}')?['body/value'][0]?['itd_ticketnumber'], ' changed to ', {val}, '.')}}",
                            f"@{{first(outputs('Find_ticket_{code}')?['body/value'])?['{field}@OData.Community.Display.V1.FormattedValue']}}",
                            f"@{{{val}}}", prefix=f"{code}_")
        yes = {f"{mapping_name}_{code}": compose(mapping),
               f"Valid_{code}": cond({"not": {"equals": [f"@outputs('{mapping_name}_{code}')?[toLower(trim({val}))]", None]}}, {
                   f"Update_{code}": dv_update("itd_tickets", f"@first(outputs('Find_ticket_{code}')?['body/value'])?['itd_ticketid']",
                                               {field: f"@outputs('{mapping_name}_{code}')?[toLower(trim({val}))]"}), **{k: v for k, v in acts.items()}},
                   result(f"@{{concat('\"', {val}, '\" is not a valid {label.lower()}. Use: {', '.join(mapping)}.')}}", outcome="Failed", prefix=f"{code}_BAD_")[0],
                   ok(f"{mapping_name}_{code}"))}
        acts[f"{code}_Set_result"]["runAfter"] = ok(f"Update_{code}")
        cases[code] = {"case": code, "actions": {
            f"Find_ticket_{code}": dv_list("itd_tickets", f"itd_ticketid,itd_ticketnumber,{field}", f"itd_ticketnumber eq '@{{{tgtq}}}'", top=1),
            f"Found_{code}": found(f"Find_ticket_{code}", yes, f"@{{concat('No ticket numbered ', {tgt}, ' was found.')}}", code)}}

    ticket_case("TicketPriority", "Priority", "itd_priority", "Map", {k.lower(): v for k, v in P.items()})
    ticket_case("TicketStatus", "Status", "itd_ticketstatus", "Map", {k.lower(): v for k, v in S.items()})

    # reassign = change owner to a Dataverse user
    acts, _ = result(f"@{{concat(outputs('Find_ticket_R')?['body/value'][0]?['itd_ticketnumber'], ' reassigned to ', first(outputs('Find_agent')?['body/value'])?['fullname'], '.')}}",
                     "@{first(outputs('Find_ticket_R')?['body/value'])?['_ownerid_value@OData.Community.Display.V1.FormattedValue']}",
                     "@{first(outputs('Find_agent')?['body/value'])?['fullname']}", prefix="R_")
    acts["R_Set_result"]["runAfter"] = ok("Reassign_owner")
    cases["TicketReassign"] = {"case": "TicketReassign", "actions": {
        "Find_ticket_R": dv_list("itd_tickets", "itd_ticketid,itd_ticketnumber,_ownerid_value", f"itd_ticketnumber eq '@{{{tgtq}}}'", top=1),
        "Find_agent": dv_list("systemusers", "systemuserid,fullname", f"internalemailaddress eq '@{{replace(trim({val}), '''', '''''')}}' and isdisabled eq false", top=1,
                              after=ok("Find_ticket_R")),
        "Both_found": cond({"and": [{"greater": ["@length(outputs('Find_ticket_R')?['body/value'])", 0]}, {"greater": ["@length(outputs('Find_agent')?['body/value'])", 0]}]}, {
            "Reassign_owner": dv_update("itd_tickets", "@first(outputs('Find_ticket_R')?['body/value'])?['itd_ticketid']",
                                        {"ownerid@odata.bind": "/systemusers(@{first(outputs('Find_agent')?['body/value'])?['systemuserid']})"}), **acts},
            result(f"@{{concat('Could not reassign: check the ticket number ', {tgt}, ' and that ', {val}, ' is an active user.')}}", outcome="Failed", prefix="R_NF_")[0],
            ok("Find_agent"))}}

    # bulk close resolved
    acts, _ = result("@{concat('Closed ', string(length(outputs('List_resolved')?['body/value'])), ' resolved ticket(s).')}", "Resolved", "Closed", prefix="BC_",
                     after=ok("Close_each"))
    cases["TicketBulkCloseResolved"] = {"case": "TicketBulkCloseResolved", "actions": {
        "List_resolved": dv_list("itd_tickets", "itd_ticketid", f"itd_ticketstatus eq {S['Resolved']}", top=500),
        "Close_each": foreach("@outputs('List_resolved')?['body/value']", {
            "Close_one": dv_update("itd_tickets", "@items('Close_each')?['itd_ticketid']", {"itd_ticketstatus": S["Closed"]})}, ok("List_resolved"), concurrency=10),
        **acts}}

    # service state (the outage sync flow posts or expires the banner)
    acts, _ = result(f"@{{concat(outputs('Find_service')?['body/value'][0]?['itd_name'], ' is now ', {val}, '. The announcement banner updates automatically.')}}",
                     "@{first(outputs('Find_service')?['body/value'])?['itd_servicestate@OData.Community.Display.V1.FormattedValue']}", f"@{{{val}}}", prefix="SV_")
    acts["SV_Set_result"]["runAfter"] = ok("Update_service")
    cases["ServiceState"] = {"case": "ServiceState", "actions": {
        "Find_service": dv_list("itd_itservices", "itd_itserviceid,itd_name,itd_servicestate", f"itd_name eq '@{{{tgtq}}}'", top=1),
        "Found_service": found("Find_service", {
            "State_map": compose({k.lower(): v for k, v in SVC.items()}),
            "Valid_state": cond({"not": {"equals": [f"@outputs('State_map')?[toLower(trim({val}))]", None]}}, {
                "Update_service": dv_update("itd_itservices", "@first(outputs('Find_service')?['body/value'])?['itd_itserviceid']",
                    {"itd_servicestate": f"@outputs('State_map')?[toLower(trim({val}))]", "itd_statusmessage": f"@{{{note}}}"}), **acts},
                result(f"@{{concat('\"', {val}, '\" is not a service state. Use: {', '.join(SVC)}.')}}", outcome="Failed", prefix="SV_BAD_")[0], ok("State_map"))},
            f"@{{concat('No service named ', {tgt}, ' is on the status board.')}}", "SV")}}

    # knowledge base
    for code, fields, msg in [("KBPublish", {"itd_ispublished": True}, "published"), ("KBRetire", {"itd_ispublished": False}, "retired (hidden from the portal, kept for history)"),
                              ("KBUpdateSummary", {"itd_summary": f"@{{{val}}}"}, "summary updated")]:
        acts, _ = result(f"@{{concat('Article \"', outputs('Find_article_{code}')?['body/value'][0]?['itd_name'], '\" {msg}.')}}",
                         f"@{{string(first(outputs('Find_article_{code}')?['body/value'])?['{list(fields)[0]}'])}}", f"@{{string({list(fields.values())[0] if code != 'KBUpdateSummary' else val})}}".replace("True", "true").replace("False", "false"),
                         prefix=f"{code}_")
        acts[f"{code}_Set_result"]["runAfter"] = ok(f"Update_{code}")
        cases[code] = {"case": code, "actions": {
            f"Find_article_{code}": dv_list("itd_knowledgearticles", "itd_knowledgearticleid,itd_name,itd_ispublished,itd_summary", f"itd_name eq '@{{{tgtq}}}'", top=1),
            f"Found_{code}": found(f"Find_article_{code}", {
                f"Update_{code}": dv_update("itd_knowledgearticles", f"@first(outputs('Find_article_{code}')?['body/value'])?['itd_knowledgearticleid']", fields), **acts},
                f"@{{concat('No knowledge article titled ', {tgt}, ' was found.')}}", code)}}

    # devices (SharePoint)
    for code, email, status, msg in [("DeviceAssign", f"@{{trim({val})}}", "In Use", f"' assigned to ', {val}"), ("DeviceReturn", "", "In Stock", "' returned to stock'")]:
        acts, _ = result(f"@{{concat('Device ', {tgt}, {msg}, '.')}}", f"@{{first(outputs('Find_device_{code}')?['body/value'])?['AssignedToEmail']}}",
                         email or "In Stock", prefix=f"{code}_")
        acts[f"{code}_Set_result"]["runAfter"] = ok(f"Update_{code}")
        cases[code] = {"case": code, "actions": {
            f"Find_device_{code}": op(SP, "GetItems", {"dataset": env("site"), "table": env("hw"), "$filter": f"SerialNumber eq '@{{{tgtq}}}'", "$top": 1}),
            f"Found_{code}": found(f"Find_device_{code}", {
                f"Update_{code}": op(SP, "PatchItem", {"dataset": env("site"), "table": env("hw"), "id": f"@first(outputs('Find_device_{code}')?['body/value'])?['ID']",
                                                       "item/Title": f"@first(outputs('Find_device_{code}')?['body/value'])?['Title']",
                                                       "item/AssignedToEmail": email, "item/AssetStatus/Value": status}), **acts},
                f"@{{concat('No device with serial ', {tgt}, ' is in IT Hardware Assets.')}}", code)}}

    # settings
    digits = f"trim({val})"
    for d in "0123456789.":
        digits = f"replace({digits}, '{d}', '')"
    acts, _ = result(f"@{{concat('Setting ', {tgt}, ' changed to ', {val}, '.')}}", "@{first(outputs('Find_setting')?['body/value'])?['itd_value']}", f"@{{trim({val})}}", prefix="ST_")
    acts["ST_Set_result"]["runAfter"] = ok("Update_setting")
    cases["SettingUpdate"] = {"case": "SettingUpdate", "actions": {
        "Find_setting": dv_list("itd_portalsettings", "itd_portalsettingid,itd_value,itd_valuetype", f"itd_name eq '@{{{tgtq}}}'", top=1),
        "Found_setting": found("Find_setting", {
            "Value_is_valid": cond({"or": [{"not": {"equals": ["@first(outputs('Find_setting')?['body/value'])?['itd_valuetype']", "Number"]}},
                                           {"and": [{"equals": [f"@empty({digits})", True]}, {"greater": [f"@length(trim({val}))", 0]}]}]}, {
                "Update_setting": dv_update("itd_portalsettings", "@first(outputs('Find_setting')?['body/value'])?['itd_portalsettingid']", {"itd_value": f"@{{trim({val})}}"}),
                **acts}, result(f"@{{concat(tgt_label, ' needs a number.')}}".replace("tgt_label", tgt), outcome="Failed", prefix="ST_BAD_")[0])},
            f"@{{concat('No setting called ', {tgt}, '. Ask for the settings summary to see the keys.')}}", "ST")}}

    denied, _ = result("Denied: only active IT Administrators can make changes through this agent.", outcome="Denied", prefix="DN_")
    acts = {
        "Init_result": init_var("Result", "string", ""),
        "Init_old": init_var("Old", "string", "", ok("Init_result")),
        "Init_new": init_var("New", "string", "", ok("Init_old")),
        "Init_outcome": init_var("Outcome", "string", "Failed", ok("Init_new")),
        "Init_table": init_var("Table", "string", "", ok("Init_outcome")),
        "Find_admin": admin_lookup(ok("Init_table")),
        "Caller_is_admin": cond({"greater": ["@length(outputs('Find_admin')?['body/value'])", 0]}, {
            "Route_action": {"type": "Switch", "expression": f"@{TB.format('action')}", "cases": cases, "default": {"actions": result(
                f"@{{concat('Unknown action ', {TB.format('action')}, '.')}}", outcome="Failed", prefix="UNK_")[0]}, "runAfter": {}}}, denied, ok("Find_admin")),
        "Write_audit_record": audit(f"@{{concat({TB.format('action')}, ' on ', {tgt}, ': ', variables('Outcome'))}}", f"@{{{TB.format('action')}}}",
                                    f"@{{{TB.format('action')}}}", f"@{{{tgt}}}", "@{variables('Old')}", f"@{{concat(variables('New'), if(empty({note}), '', concat(' | note: ', {note})))}}",
                                    "Copilot Studio: IT Admin Agent", "@{variables('Outcome')}", actor=f"@{{{TB.format('actorEmail')}}}",
                                    after={"Caller_is_admin": ["Succeeded", "Failed"]}),
        "Respond": skills_response({"result": "@{variables('Result')}", "outcome": "@{variables('Outcome')}"},
                                   {"Write_audit_record": ["Succeeded", "Failed"]}),
    }
    props = {"actorEmail": ("Actor email", "Signed-in user's email"),
             "action": ("Action", "TicketPriority, TicketStatus, TicketReassign, TicketBulkCloseResolved, ServiceState, KBPublish, KBRetire, KBUpdateSummary, DeviceAssign, DeviceReturn or SettingUpdate"),
             "target": ("Target", "Ticket number, service name, article title, device serial or setting key"),
             "value": ("Value", "New value"), "note": ("Note", "Optional reason or status message")}
    d = definition({"manual": skills_trigger(props)}, acts, envs=("site", "hw"), connectors=(DV, SP))
    d.update(_name="ITSD Admin - Apply change", _state="on",
             _description="Called by the IT admin agent after the admin confirms: re-checks the caller is an IT Administrator, applies one allowed change (tickets, service status, knowledge base, devices, settings), never deletes, and writes an Audit Log record either way.")
    flows.append(d)

    # C --------------------------------------------------------- summaries
    open_f = f"itd_ticketstatus eq {S['New']} or itd_ticketstatus eq {S['In Progress']} or itd_ticketstatus eq {S['On Hold']}"
    o = "outputs('List_open')?['body/value']"
    cnt = lambda p: f"length(body('Filter_{p}'))"
    acts = {"Find_admin": admin_lookup(),
            "Init_summary": init_var("Summary", "string", "", ok("Find_admin")),
            "Is_admin": cond({"greater": ["@length(outputs('Find_admin')?['body/value'])", 0]}, {
                "List_open": dv_list("itd_tickets", "itd_ticketnumber,itd_name,itd_priority,itd_sladueon,createdon,_ownerid_value", open_f, "createdon asc", 500),
                **{f"Filter_{p}": {"type": "Query", "inputs": {"from": f"@{o}", "where": f"@equals(item()?['itd_priority'], {v})"}, "runAfter": ok("List_open")} for p, v in P.items()},
                "Filter_breached": {"type": "Query", "inputs": {"from": f"@{o}", "where": "@and(not(empty(item()?['itd_sladueon'])), less(item()?['itd_sladueon'], utcNow()))"},
                                    "runAfter": ok("List_open")},
                "Owners": compose(f"@union(body('Select_owners'), body('Select_owners'))", ok("Select_owners")),
                "Select_owners": {"type": "Select", "inputs": {"from": f"@{o}", "select": "@item()?['_ownerid_value@OData.Community.Display.V1.FormattedValue']"},
                                  "runAfter": ok("List_open")},
                "Pick_summary": {"type": "Switch", "expression": f"@toLower({TB.format('summaryType')})",
                                 "runAfter": {**{f"Filter_{p}": ["Succeeded"] for p in P}, "Filter_breached": ["Succeeded"], "Owners": ["Succeeded"]},
                                 "cases": {
                    "open": {"case": "open", "actions": {"Open_text": setvar("Summary",
                        f"@{{concat('Open tickets: ', string(length({o})), ' (Critical ', string({cnt('Critical')}), ', High ', string({cnt('High')}), ', Medium ', string({cnt('Medium')}), ', Low ', string({cnt('Low')}), '). Oldest: ', if(empty({o}), 'none', concat(first({o})?['itd_ticketnumber'], ' ', first({o})?['itd_name'])), '.')}}")}},
                    "breaches": {"case": "breaches", "actions": {"Breach_numbers": {"type": "Select", "inputs": {"from": "@body('Filter_breached')",
                        "select": "@concat(item()?['itd_ticketnumber'], ' (', item()?['itd_priority@OData.Community.Display.V1.FormattedValue'], ')')"}},
                        "Breach_text": setvar("Summary", "@{concat('SLA breaches: ', string(length(body('Filter_breached'))), if(empty(body('Filter_breached')), '. Nothing is overdue.', concat('. ', join(take(body('Breach_numbers'), 10), ', '), '.')))}",
                                              ok("Breach_numbers"))}},
                    "workload": {"case": "workload", "actions": {"Each_owner": foreach("@outputs('Owners')", {
                        "Owner_tickets": {"type": "Query", "inputs": {"from": f"@{o}", "where": "@equals(item()?['_ownerid_value@OData.Community.Display.V1.FormattedValue'], items('Each_owner'))"}},
                        "Add_owner_line": append_var("Summary", "@{items('Each_owner')}: @{length(body('Owner_tickets'))} open\n", ok("Owner_tickets"))}, concurrency=1),
                        "Workload_header": compose("@{concat('Workload across ', string(length(outputs('Owners'))), ' owner(s):\n', variables('Summary'))}", ok("Each_owner")),
                        "Workload_text": setvar("Summary", "@outputs('Workload_header')", ok("Workload_header"))}},
                    "settings": {"case": "settings", "actions": {"List_settings": dv_list("itd_portalsettings", "itd_name,itd_value", "statecode eq 0", "itd_name asc", 200),
                        "Setting_lines": {"type": "Select", "inputs": {"from": "@outputs('List_settings')?['body/value']", "select": "@concat(item()?['itd_name'], ' = ', coalesce(item()?['itd_value'], '(empty)'))"},
                                          "runAfter": ok("List_settings")},
                        "Settings_text": setvar("Summary", "@{join(body('Setting_lines'), '\n')}", ok("Setting_lines"))}},
                 }, "default": {"actions": {"Unknown_text": setvar("Summary", "Ask for open tickets, SLA breaches, workload or settings.")}}},
            }, {"Not_admin_text": setvar("Summary", "Only active IT Administrators can use admin summaries.")}, ok("Init_summary")),
            "Respond": skills_response({"summary": "@{variables('Summary')}"}, {"Is_admin": ["Succeeded", "Failed"]})}
    d = definition({"manual": skills_trigger({"actorEmail": ("Actor email", "Signed-in user's email"),
                                              "summaryType": ("Summary type", "open, breaches, workload or settings")})}, acts)
    d.update(_name="ITSD Admin - Get summary", _state="on",
             _description="Called by the IT admin agent: returns a plain-text snapshot of open tickets by priority, current SLA breaches, workload per owner or the portal settings. Read-only.")
    flows.append(d)
    return flows
