"""Create the SharePoint lists used by the IT Service Desk Portal (idempotent).

Lists (on the tenant root site unless --site is given):
  * IT Announcements    - news banner on the portal home page
  * IT Hardware Assets  - devices assigned to people, shown on the My Devices screen

Usage:
    python sharepoint/provision_sp.py [--site contoso.sharepoint.com:/sites/IT] [--owner-email you@company.com]
Auth: device-code sign-in with the Microsoft Graph public client (Sites.Manage.All, User.Read).
"""
import argparse
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dataverse"))
from dv_auth import get_token_for_scopes  # noqa: E402

GRAPH = "https://graph.microsoft.com/v1.0"
GRAPH_CLIENT = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph Command Line Tools (public client)
SCOPES = ["https://graph.microsoft.com/Sites.Manage.All", "https://graph.microsoft.com/User.Read"]


def text(name, multiline=False):
    return {"name": name, "text": {"allowMultipleLines": multiline, "linesForEditing": 6 if multiline else 0,
                                   "maxLength": 4000 if multiline else 255}}


def choice(name, choices):
    return {"name": name, "choice": {"allowTextEntry": False, "choices": choices, "displayAs": "dropDownMenu"}}


def dt(name):
    return {"name": name, "dateTime": {"displayAs": "default", "format": "dateOnly"}}


def boolean(name):
    return {"name": name, "boolean": {}}


LISTS = {
    "IT Announcements": {
        "description": "News and alerts shown on the IT Service Desk Portal home page.",
        "columns": [text("Body", True), choice("Severity", ["Info", "Advisory", "Critical"]),
                    dt("PublishOn"), dt("ExpiresOn"), boolean("IsPinned")],
    },
    "IT Hardware Assets": {
        "description": "Hardware owned by the IT department and who it is assigned to.",
        "columns": [choice("DeviceType", ["Laptop", "Desktop", "Monitor", "Phone", "Tablet", "Peripheral"]),
                    text("Model"), text("SerialNumber"), text("AssignedToEmail"),
                    choice("AssetStatus", ["In Use", "In Stock", "In Repair", "Retired"]),
                    dt("PurchaseDate"), dt("WarrantyExpires")],
    },
}


class Graph:
    def __init__(self):
        self.s = requests.Session()
        self.s.headers["Authorization"] = "Bearer " + get_token_for_scopes(SCOPES, GRAPH_CLIENT)

    def req(self, method, path, body=None):
        r = self.s.request(method, GRAPH + path, json=body)
        if r.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:800]}")
        return r.json() if r.text else None


def ensure_list(g, site_id, name, spec):
    found = g.req("GET", f"/sites/{site_id}/lists?$select=id,displayName,webUrl")["value"]
    for lst in found:
        if lst["displayName"] == name:
            print(f"list {name}: exists ({lst['webUrl']})")
            return lst["id"]
    lst = g.req("POST", f"/sites/{site_id}/lists", {"displayName": name, "description": spec["description"],
                                                     "columns": spec["columns"], "list": {"template": "genericList"}})
    print(f"list {name}: created ({lst['webUrl']})")
    return lst["id"]


def seed(g, site_id, list_ids, owner):
    today = date.today()
    ann = list_ids["IT Announcements"]
    if not g.req("GET", f"/sites/{site_id}/lists/{ann}/items?$top=1")["value"]:
        items = [
            {"Title": "Welcome to the IT Service Desk Portal",
             "Body": "Raise tickets, follow their progress, check service status, browse self-help articles and "
                     "see the devices assigned to you, all in one place.",
             "Severity": "Info", "IsPinned": True},
            {"Title": "Protect your account with multifactor authentication",
             "Body": "Every account must have the Microsoft Authenticator app registered. See the knowledge "
                     "article 'Set up multifactor authentication' for the steps.",
             "Severity": "Advisory", "IsPinned": False},
        ]
        for it in items:
            it.update(PublishOn=today.isoformat() + "T00:00:00Z",
                      ExpiresOn=(today + timedelta(days=180)).isoformat() + "T00:00:00Z")
            g.req("POST", f"/sites/{site_id}/lists/{ann}/items", {"fields": it})
        print(f"announcements: {len(items)} created")
    assets = list_ids["IT Hardware Assets"]
    if not g.req("GET", f"/sites/{site_id}/lists/{assets}/items?$top=1")["value"]:
        items = [
            ("LT-0001", "Laptop", "Surface Laptop 6", "SAMPLE-SL6-0001", owner, "In Use", 400, 695),
            ("MN-0001", "Monitor", "Dell UltraSharp U2724D", "SAMPLE-U27-0001", owner, "In Use", 400, 695),
            ("PH-0001", "Phone", "iPhone 15", "SAMPLE-IP15-0001", owner, "In Repair", 300, 60),
            ("LT-0002", "Laptop", "Surface Laptop 6", "SAMPLE-SL6-0002", "", "In Stock", 120, 975),
        ]
        for tag, kind, model, serial, who, status, age, warranty in items:
            g.req("POST", f"/sites/{site_id}/lists/{assets}/items", {"fields": {
                "Title": tag, "DeviceType": kind, "Model": model, "SerialNumber": serial, "AssignedToEmail": who,
                "AssetStatus": status, "PurchaseDate": (today - timedelta(days=age)).isoformat() + "T00:00:00Z",
                "WarrantyExpires": (today + timedelta(days=warranty)).isoformat() + "T00:00:00Z"}})
        print(f"hardware assets: {len(items)} sample items created")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", default="root", help="Graph site id or hostname:/path; default is the root site")
    ap.add_argument("--owner-email", help="Email to assign sample devices to (default: signed-in user)")
    ap.add_argument("--no-seed", action="store_true")
    args = ap.parse_args()
    g = Graph()
    me = g.req("GET", "/me?$select=mail,userPrincipalName")
    site = g.req("GET", f"/sites/{args.site}?$select=id,webUrl,displayName")
    print(f"site: {site['displayName']} {site['webUrl']}")
    ids = {name: ensure_list(g, site["id"], name, spec) for name, spec in LISTS.items()}
    if not args.no_seed:
        seed(g, site["id"], ids, args.owner_email or me.get("mail") or me["userPrincipalName"])
    print("done")


if __name__ == "__main__":
    main()
