"""Deploy the IT Service Desk semantic model and report into a Fabric workspace.

Run it in a Fabric notebook that lives in the target workspace (Fabric or Fabric Trial
capacity). It reads the public repo, so no Git connection or token is needed:

    import requests
    exec(requests.get("https://raw.githubusercontent.com/soumyathinking-ux/IT-Dept-Canvas/main/powerbi/src/deploy_fabric.py").text)

It creates the items the first time and updates their definitions on later runs.
"""
import base64, io, json, time, zipfile
import requests
import sempy.fabric as fabric

REPO_ZIP = "https://codeload.github.com/soumyathinking-ux/IT-Dept-Canvas/zip/refs/heads/main"
NAME = "IT Service Desk"
ws = fabric.get_workspace_id()
client = fabric.FabricRestClient()

def wait(resp):
    """Follow a Fabric long-running operation (HTTP 202) until it finishes."""
    if resp.status_code in (200, 201):
        return
    if resp.status_code != 202:
        raise RuntimeError(f"{resp.status_code}: {resp.text}")
    loc = resp.headers["Location"]
    while True:
        time.sleep(int(resp.headers.get("Retry-After", 3)))
        resp = client.get(loc)
        status = (resp.json() if resp.content else {}).get("status")
        if status == "Succeeded":
            return
        if status in ("Failed", "Undefined"):
            raise RuntimeError(resp.text)

def parts(z, root, skip=()):
    out = []
    for n in z.namelist():
        if not n.startswith(root) or n.endswith("/"):
            continue
        rel = n[len(root):]
        if rel in skip or rel == ".platform":
            continue
        out.append({"path": rel, "payload": base64.b64encode(z.read(n)).decode(), "payloadType": "InlineBase64"})
    return out

def find(kind):
    items = client.get(f"/v1/workspaces/{ws}/items?type={kind}").json().get("value", [])
    return next((i["id"] for i in items if i["displayName"] == NAME), None)

def upsert(kind, path, definition):
    existing = find(kind)
    if existing:
        wait(client.post(f"/v1/workspaces/{ws}/{path}/{existing}/updateDefinition", json={"definition": definition}))
        print(f"Updated {kind} {existing}")
        return existing
    wait(client.post(f"/v1/workspaces/{ws}/{path}", json={"displayName": NAME, "definition": definition}))
    created = find(kind)
    print(f"Created {kind} {created}")
    return created

z = zipfile.ZipFile(io.BytesIO(requests.get(REPO_ZIP, timeout=120).content))
top = z.namelist()[0].split("/")[0] + "/powerbi/"

model_id = upsert("SemanticModel", "semanticModels",
                  {"format": "TMDL", "parts": parts(z, top + "ITServiceDesk.SemanticModel/")})

pbir = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byConnection": {"connectionString": f"semanticmodelid={model_id}"}}}
report_parts = parts(z, top + "ITServiceDesk.Report/", skip=("definition.pbir",))
report_parts.append({"path": "definition.pbir", "payload": base64.b64encode(json.dumps(pbir).encode()).decode(), "payloadType": "InlineBase64"})
report_id = upsert("Report", "reports", {"format": "PBIR", "parts": report_parts})

print(json.dumps({"workspace": ws, "semanticModel": model_id, "report": report_id}))
