"""Provision the Dataverse schema, security roles and starter data for the IT Service Desk Portal.

Idempotent: every step checks what already exists and skips it, so the script can be re-run
safely against the same environment or run once against a new environment.

Usage:
    python dataverse/provision.py --url https://<org>.crm.dynamics.com [--admin-email you@company.com]
    python dataverse/provision.py --url ... --no-seed      # schema + roles only

Auth: device-code sign-in via dv_auth.py (token cache in .dataverse/, gitignored).
"""
import argparse
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv_auth import get_token  # noqa: E402

PUBLISHER = {"uniquename": "itdept", "friendlyname": "IT Department", "customizationprefix": "itd",
             "customizationoptionvalueprefix": 17440,
             "description": "Publisher for IT Department Power Platform solutions"}
SOLUTION = {"uniquename": "ITServiceDeskPortal", "friendlyname": "IT Service Desk Portal", "version": "1.0.0.0",
            "description": "IT Service Desk Portal canvas app, Dataverse tables and security roles"}
OPT = 174400000  # first option value for the itd publisher prefix (17440 * 10000)
LANG = 1033


# --------------------------------------------------------------------------- helpers
def label(text):
    return {"@odata.type": "Microsoft.Dynamics.CRM.Label",
            "LocalizedLabels": [{"@odata.type": "Microsoft.Dynamics.CRM.LocalizedLabel",
                                 "Label": text, "LanguageCode": LANG}]}


def options(names):
    return [{"Value": OPT + i, "Label": label(n)} for i, n in enumerate(names)]


class Dv:
    def __init__(self, url):
        self.url = url.rstrip("/")
        self.api = self.url + "/api/data/v9.2/"
        self.s = requests.Session()
        self._auth()

    def _auth(self):
        self.s.headers.update({"Authorization": "Bearer " + get_token(self.url), "Accept": "application/json",
                               "OData-MaxVersion": "4.0", "OData-Version": "4.0",
                               "Content-Type": "application/json; charset=utf-8"})

    def req(self, method, path, body=None, solution=True, ok404=False):
        headers = {"MSCRM.SolutionUniqueName": SOLUTION["uniquename"]} if solution and method != "GET" else {}
        for attempt in range(6):
            r = self.s.request(method, self.api + path, json=body, headers=headers)
            if r.status_code == 401:
                self._auth()
                continue
            text = r.text.lower()
            if r.status_code >= 400 and ("another" in text and "running" in text or "metadatacache" in text
                                         or r.status_code in (429, 503)):
                wait = 10 * (attempt + 1)
                print(f"    busy ({r.status_code}), retrying in {wait}s")
                time.sleep(wait)
                continue
            if ok404 and r.status_code == 404:
                return None
            if r.status_code >= 400:
                raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:800]}")
            if r.status_code == 204:
                return r.headers.get("OData-EntityId")
            return r.json() if r.text else None
        raise RuntimeError(f"{method} {path} kept failing with lock contention")

    def get_all(self, path):
        return self.req("GET", path)["value"]


# --------------------------------------------------------------------------- schema
GLOBAL_CHOICES = {
    "itd_itcategory": ("IT Category", ["Hardware", "Software", "Network & Wi-Fi", "Accounts & Access", "Email & Calendar",
                                       "Printing", "Security", "Other"]),
}


def s_col(schema, name, max_len=100, fmt="Text", required=False, auto=None):
    col = {"@odata.type": "Microsoft.Dynamics.CRM.StringAttributeMetadata", "SchemaName": schema,
           "DisplayName": label(name), "RequiredLevel": {"Value": "ApplicationRequired" if required else "None"},
           "MaxLength": max_len, "FormatName": {"Value": fmt}}
    if auto:
        col["AutoNumberFormat"] = auto
    return col


def memo_col(schema, name, max_len=4000):
    return {"@odata.type": "Microsoft.Dynamics.CRM.MemoAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "None"}, "MaxLength": max_len,
            "Format": "TextArea"}


def choice_col(schema, name, names, default_index=0, required=False):
    return {"@odata.type": "Microsoft.Dynamics.CRM.PicklistAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "ApplicationRequired" if required else "None"},
            "DefaultFormValue": OPT + default_index,
            "OptionSet": {"@odata.type": "Microsoft.Dynamics.CRM.OptionSetMetadata", "IsGlobal": False,
                          "OptionSetType": "Picklist", "Options": options(names)}}


def global_choice_col(schema, name, global_name):
    return {"@odata.type": "Microsoft.Dynamics.CRM.PicklistAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "None"},
            "_global": global_name}


def bool_col(schema, name, default=True, true="Yes", false="No"):
    return {"@odata.type": "Microsoft.Dynamics.CRM.BooleanAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "None"}, "DefaultValue": default,
            "OptionSet": {"@odata.type": "Microsoft.Dynamics.CRM.BooleanOptionSetMetadata",
                          "TrueOption": {"Value": 1, "Label": label(true)},
                          "FalseOption": {"Value": 0, "Label": label(false)}}}


def date_col(schema, name):
    return {"@odata.type": "Microsoft.Dynamics.CRM.DateTimeAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "None"}, "Format": "DateAndTime",
            "DateTimeBehavior": {"Value": "UserLocal"}}


def int_col(schema, name):
    return {"@odata.type": "Microsoft.Dynamics.CRM.IntegerAttributeMetadata", "SchemaName": schema,
            "DisplayName": label(name), "RequiredLevel": {"Value": "None"}, "MinValue": 0, "MaxValue": 100000,
            "Format": "None"}


TABLES = [
    {"schema": "itd_PortalUser", "name": "IT Portal User", "plural": "IT Portal Users",
     "desc": "People allowed to sign in to the IT Service Desk Portal, with their role and access status.",
     "primary": ("itd_Name", "Full Name", 200),
     "columns": [
         s_col("itd_Email", "Email", 320, "Email", required=True),
         choice_col("itd_PortalRole", "Portal Role", ["Employee", "Service Desk Agent", "IT Administrator"]),
         choice_col("itd_AccessStatus", "Access Status", ["Active", "Disabled", "Locked"]),
         s_col("itd_Department", "Department", 100),
         s_col("itd_JobTitle", "Job Title", 100),
     ],
     "key": ("itd_PortalUserEmailKey", "Portal User Email", ["itd_email"])},
    {"schema": "itd_SignInLog", "name": "Sign-in Log", "plural": "Sign-in Logs",
     "desc": "Audit record of every sign-in attempt to the IT Service Desk Portal.",
     "primary": ("itd_Name", "Summary", 200),
     "columns": [
         s_col("itd_Email", "Email", 320, "Email"),
         choice_col("itd_Outcome", "Outcome", ["Granted", "Denied"]),
         s_col("itd_Reason", "Reason", 300),
         date_col("itd_AttemptedOn", "Attempted On"),
     ]},
    {"schema": "itd_Ticket", "name": "IT Ticket", "plural": "IT Tickets",
     "desc": "Incidents and service requests raised through the IT Service Desk Portal.",
     "primary": ("itd_Name", "Title", 200),
     "columns": [
         s_col("itd_TicketNumber", "Ticket Number", 20, auto="INC-{SEQNUM:6}"),
         memo_col("itd_Description", "Description", 4000),
         global_choice_col("itd_Category", "Category", "itd_itcategory"),
         choice_col("itd_Priority", "Priority", ["Low", "Medium", "High", "Critical"], default_index=1),
         choice_col("itd_TicketStatus", "Ticket Status", ["New", "In Progress", "On Hold", "Resolved", "Closed"]),
         s_col("itd_RequesterEmail", "Requester Email", 320, "Email"),
         s_col("itd_RequesterName", "Requester Name", 200),
         memo_col("itd_Resolution", "Resolution", 4000),
     ]},
    {"schema": "itd_KnowledgeArticle", "name": "Knowledge Article", "plural": "Knowledge Articles",
     "desc": "Self-help articles published by the IT department.",
     "primary": ("itd_Name", "Title", 200),
     "columns": [
         global_choice_col("itd_Category", "Category", "itd_itcategory"),
         s_col("itd_Summary", "Summary", 500),
         memo_col("itd_Content", "Content", 20000),
         bool_col("itd_IsPublished", "Is Published", default=True),
     ]},
    {"schema": "itd_ITService", "name": "IT Service", "plural": "IT Services",
     "desc": "IT services and their current operational status.",
     "primary": ("itd_Name", "Service Name", 200),
     "columns": [
         choice_col("itd_ServiceState", "Service State",
                    ["Operational", "Degraded Performance", "Partial Outage", "Major Outage", "Under Maintenance"]),
         s_col("itd_StatusMessage", "Status Message", 500),
         int_col("itd_SortOrder", "Sort Order"),
     ]},
    {"schema": "itd_SupportContact", "name": "Support Contact", "plural": "Support Contacts",
     "desc": "How people can reach the IT Service Desk (phone, email, hours).",
     "primary": ("itd_Name", "Channel Name", 200),
     "columns": [
         s_col("itd_Phone", "Phone", 50, "Phone"),
         s_col("itd_Email", "Email", 320, "Email"),
         s_col("itd_Hours", "Support Hours", 200),
         bool_col("itd_IsPrimary", "Is Primary", default=False),
     ]},
]


def ensure_publisher(dv):
    rows = dv.get_all(f"publishers?$select=publisherid,customizationprefix&$filter=uniquename eq '{PUBLISHER['uniquename']}'")
    if rows:
        print(f"publisher {PUBLISHER['uniquename']}: exists (prefix {rows[0]['customizationprefix']})")
        return rows[0]["publisherid"]
    ref = dv.req("POST", "publishers", PUBLISHER, solution=False)
    print(f"publisher {PUBLISHER['uniquename']}: created")
    return ref.split("(")[-1].rstrip(")")


def ensure_solution(dv, publisher_id):
    rows = dv.get_all(f"solutions?$select=solutionid&$filter=uniquename eq '{SOLUTION['uniquename']}'")
    if rows:
        print(f"solution {SOLUTION['uniquename']}: exists")
        return rows[0]["solutionid"]
    body = dict(SOLUTION, **{"publisherid@odata.bind": f"/publishers({publisher_id})"})
    ref = dv.req("POST", "solutions", body, solution=False)
    print(f"solution {SOLUTION['uniquename']}: created")
    return ref.split("(")[-1].rstrip(")")


def ensure_global_choices(dv):
    ids = {}
    for name, (display, names) in GLOBAL_CHOICES.items():
        existing = dv.req("GET", f"GlobalOptionSetDefinitions(Name='{name}')?$select=MetadataId", ok404=True)
        if existing:
            ids[name] = existing["MetadataId"]
            print(f"global choice {name}: exists")
            continue
        dv.req("POST", "GlobalOptionSetDefinitions", {
            "@odata.type": "Microsoft.Dynamics.CRM.OptionSetMetadata", "Name": name, "DisplayName": label(display),
            "IsGlobal": True, "OptionSetType": "Picklist", "Options": options(names)})
        ids[name] = dv.req("GET", f"GlobalOptionSetDefinitions(Name='{name}')?$select=MetadataId")["MetadataId"]
        print(f"global choice {name}: created")
    return ids


def ensure_tables(dv, choice_ids):
    for t in TABLES:
        logical = t["schema"].lower()
        existing = dv.req("GET", f"EntityDefinitions(LogicalName='{logical}')?$select=MetadataId", ok404=True)
        if existing:
            print(f"table {logical}: exists")
        else:
            p_schema, p_name, p_len = t["primary"]
            primary = s_col(p_schema, p_name, p_len, required=True)
            primary["IsPrimaryName"] = True
            dv.req("POST", "EntityDefinitions", {
                "@odata.type": "Microsoft.Dynamics.CRM.EntityMetadata", "SchemaName": t["schema"],
                "DisplayName": label(t["name"]), "DisplayCollectionName": label(t["plural"]),
                "Description": label(t["desc"]), "OwnershipType": "UserOwned", "IsActivity": False,
                "HasActivities": False, "HasNotes": False, "Attributes": [primary]})
            print(f"table {logical}: created")
            time.sleep(8)
        attrs = {a["LogicalName"] for a in dv.get_all(f"EntityDefinitions(LogicalName='{logical}')/Attributes?$select=LogicalName")}
        for col in t["columns"]:
            col = dict(col)
            if col["SchemaName"].lower() in attrs:
                continue
            g = col.pop("_global", None)
            if g:
                col["GlobalOptionSet@odata.bind"] = f"/GlobalOptionSetDefinitions({choice_ids[g]})"
            dv.req("POST", f"EntityDefinitions(LogicalName='{logical}')/Attributes", col)
            print(f"  column {col['SchemaName'].lower()}: created")
            time.sleep(2)
    time.sleep(15)
    for t in TABLES:
        if "key" not in t:
            continue
        logical = t["schema"].lower()
        k_schema, k_name, k_attrs = t["key"]
        keys = {k["LogicalName"] for k in dv.get_all(f"EntityDefinitions(LogicalName='{logical}')/Keys?$select=LogicalName")}
        if k_schema.lower() in keys:
            continue
        dv.req("POST", f"EntityDefinitions(LogicalName='{logical}')/Keys",
               {"SchemaName": k_schema, "DisplayName": label(k_name), "KeyAttributes": k_attrs})
        print(f"  key {k_schema.lower()}: created")


# --------------------------------------------------------------------------- security roles
ROLES = {
    # Everyone who uses the portal: check their own access, log sign-ins, raise and track their own tickets,
    # read articles, service status and support contacts.
    "IT Portal User": {
        "itd_portaluser": {"Read": "Global"},
        "itd_signinlog": {"Create": "Basic", "Read": "Basic"},
        "itd_ticket": {"Create": "Basic", "Read": "Basic", "Write": "Basic", "Append": "Basic", "AppendTo": "Basic"},
        "itd_knowledgearticle": {"Read": "Global"},
        "itd_itservice": {"Read": "Global"},
        "itd_supportcontact": {"Read": "Global"},
    },
    # IT staff who manage the portal's data.
    "IT Portal Administrator": {t["schema"].lower(): {p: "Global" for p in
                                                      ["Create", "Read", "Write", "Delete", "Append", "AppendTo",
                                                       "Assign", "Share"]} for t in TABLES},
}


def ensure_roles(dv):
    root_bu = dv.get_all("businessunits?$select=businessunitid&$filter=_parentbusinessunitid_value eq null")[0]["businessunitid"]
    for role_name, perms in ROLES.items():
        rows = dv.get_all(f"roles?$select=roleid&$filter=name eq '{role_name}' and _businessunitid_value eq {root_bu}")
        if rows:
            role_id = rows[0]["roleid"]
            print(f"role {role_name}: exists")
        else:
            ref = dv.req("POST", "roles", {"name": role_name, "businessunitid@odata.bind": f"/businessunits({root_bu})"})
            role_id = ref.split("(")[-1].rstrip(")")
            print(f"role {role_name}: created")
        privileges = []
        for entity, access in perms.items():
            for action, depth in access.items():
                pname = f"prv{action}{entity}"
                found = dv.get_all(f"privileges?$select=privilegeid,name&$filter=name eq '{pname}'")
                if not found:
                    raise RuntimeError(f"privilege {pname} not found")
                privileges.append({"PrivilegeId": found[0]["privilegeid"], "Depth": depth,
                                   "BusinessUnitId": root_bu, "PrivilegeName": found[0]["name"]})
        dv.req("POST", f"roles({role_id})/Microsoft.Dynamics.CRM.AddPrivilegesRole", {"Privileges": privileges},
               solution=False)
        dv.req("POST", "AddSolutionComponent", {"ComponentId": role_id, "ComponentType": 20,
                                                "SolutionUniqueName": SOLUTION["uniquename"],
                                                "AddRequiredComponents": False}, solution=False)
        print(f"  {len(privileges)} privileges set, role in solution")


# --------------------------------------------------------------------------- starter data
SERVICES = [
    ("Email & Calendar", 1), ("Microsoft Teams", 2), ("VPN & Remote Access", 3), ("Wi-Fi & Network", 4),
    ("Printing", 5), ("File Shares & OneDrive", 6), ("IT Service Desk Portal", 7),
]

CAT = {n: OPT + i for i, n in enumerate(GLOBAL_CHOICES["itd_itcategory"][1])}

ARTICLES = [
    ("Reset your password", "Accounts & Access",
     "Change a forgotten or expired password yourself in a few minutes.",
     "1. Go to https://aka.ms/sspr from any browser.\n2. Enter your work email address and the characters shown.\n"
     "3. Verify your identity with the method you registered (authenticator app, text message or phone call).\n"
     "4. Choose a new password: at least 12 characters, not used before.\n"
     "5. Sign out of Outlook, Teams and your laptop and sign back in with the new password.\n\n"
     "If you have not registered verification methods, raise a ticket in the Accounts & Access category."),
    ("Set up multifactor authentication", "Security",
     "Register the Microsoft Authenticator app so you can sign in securely.",
     "1. Install Microsoft Authenticator on your phone from the App Store or Google Play.\n"
     "2. On a computer, open https://aka.ms/mysecurityinfo and sign in.\n"
     "3. Select Add sign-in method > Authenticator app and follow the prompts to scan the QR code.\n"
     "4. Approve the test notification on your phone.\n\n"
     "Add a second method (phone number) as a backup in case you lose your phone."),
    ("Report a suspicious email", "Security",
     "What to do when you receive a phishing or suspicious email.",
     "1. Do not click links, open attachments or reply.\n"
     "2. In Outlook, select the message and choose Report > Report phishing.\n"
     "3. If you already clicked a link or entered your password, reset your password immediately and raise a "
     "Critical ticket in the Security category.\n4. Delete the message after reporting it."),
    ("Connect to the office Wi-Fi", "Network & Wi-Fi",
     "Join the corporate wireless network on a laptop or phone.",
     "1. Open your device's Wi-Fi settings and choose the corporate network.\n"
     "2. Sign in with your work email and password when prompted.\n"
     "3. Accept the certificate if your device asks.\n\n"
     "Guests should use the guest network. If you cannot connect, raise a ticket in the Network & Wi-Fi category "
     "with your device type and location."),
    ("Request new software", "Software",
     "How to get software installed on your work device.",
     "1. Check the Company Portal app first: approved software can be installed from there without a ticket.\n"
     "2. If the software is not listed, raise a ticket in the Software category with the product name, version, "
     "business reason and whether a licence is already available.\n"
     "3. IT will review licensing and security and update the ticket when it is approved."),
    ("Fix a printer that will not print", "Printing",
     "Quick checks before raising a printing ticket.",
     "1. Check the printer for paper, toner and error messages on its display.\n"
     "2. On your computer, open Printers & scanners, select the printer and clear any stuck jobs.\n"
     "3. Restart your computer and try again.\n"
     "4. If the printer is still not working, raise a ticket in the Printing category with the printer name "
     "and location."),
]


def ensure_row(dv, entity_set, name, body):
    safe = quote(name.replace("'", "''"), safe="")
    rows = dv.get_all(f"{entity_set}?$select=itd_name&$filter=itd_name eq '{safe}'")
    if rows:
        return False
    dv.req("POST", entity_set, dict(body, itd_name=name), solution=False)
    return True


def seed(dv, admin_email):
    who = dv.req("GET", "WhoAmI")
    me = dv.req("GET", f"systemusers({who['UserId']})?$select=fullname,internalemailaddress,domainname")
    email = admin_email or me.get("internalemailaddress") or me.get("domainname")
    rows = dv.get_all(f"itd_portalusers?$select=itd_email&$filter=itd_email eq '{quote(email, safe='@')}'")
    if not rows:
        dv.req("POST", "itd_portalusers", {"itd_name": me.get("fullname") or email, "itd_email": email,
                                           "itd_portalrole": OPT + 2, "itd_accessstatus": OPT,
                                           "itd_department": "Information Technology"}, solution=False)
        print(f"portal user {email}: created as IT Administrator")
    created = sum(ensure_row(dv, "itd_itservices", n, {"itd_servicestate": OPT, "itd_sortorder": o,
                                                       "itd_statusmessage": "Running normally."})
                  for n, o in SERVICES)
    print(f"IT services: {created} created")
    created = sum(ensure_row(dv, "itd_knowledgearticles", t, {"itd_category": CAT[c], "itd_summary": s,
                                                              "itd_content": body, "itd_ispublished": True})
                  for t, c, s, body in ARTICLES)
    print(f"knowledge articles: {created} created")
    if ensure_row(dv, "itd_supportcontacts", "IT Service Desk",
                  {"itd_email": email, "itd_hours": "Monday to Friday, 08:00 to 18:00", "itd_isprimary": True}):
        print("support contact: created (review phone, email and hours)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="Dataverse org URL, e.g. https://org.crm.dynamics.com")
    ap.add_argument("--admin-email", help="Email of the first IT Administrator (defaults to the signed-in user)")
    ap.add_argument("--no-seed", action="store_true")
    args = ap.parse_args()
    dv = Dv(args.url)
    pub = ensure_publisher(dv)
    ensure_solution(dv, pub)
    ids = ensure_global_choices(dv)
    ensure_tables(dv, ids)
    dv.req("POST", "PublishAllXml", {}, solution=False)
    print("customizations published")
    ensure_roles(dv)
    if not args.no_seed:
        seed(dv, args.admin_email)
    print("done")


if __name__ == "__main__":
    main()
