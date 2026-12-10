"""Export the ITServiceDeskPortal solution (tables, choices, security roles, canvas app) as a zip.

Usage:
    python dataverse/export_solution.py --url https://<org>.crm.dynamics.com [--managed] [--out solution/]

Save and publish the canvas app in Power Apps Studio first: the export packages the last
published version of the app.
"""
import argparse
import base64
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dv_auth import get_token  # noqa: E402

SOLUTION = "ITServiceDeskPortal"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", required=True, help="Dataverse org URL, e.g. https://contoso.crm.dynamics.com")
    parser.add_argument("--managed", action="store_true", help="Export as managed (for test/production)")
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "solution"))
    args = parser.parse_args()

    url = args.url.rstrip("/")
    headers = {
        "Authorization": "Bearer " + get_token(url),
        "Accept": "application/json",
        "Content-Type": "application/json",
        "OData-Version": "4.0",
        "OData-MaxVersion": "4.0",
    }

    # Publish customizations so the export reflects the latest table and form changes.
    requests.post(f"{url}/api/data/v9.2/PublishAllXml", headers=headers, timeout=600).raise_for_status()

    response = requests.post(
        f"{url}/api/data/v9.2/ExportSolution",
        headers=headers,
        json={"SolutionName": SOLUTION, "Managed": args.managed},
        timeout=600,
    )
    if not response.ok:
        sys.exit(f"ExportSolution failed ({response.status_code}): {response.text[:500]}")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_managed" if args.managed else ""
    target = out_dir / f"{SOLUTION}{suffix}.zip"
    target.write_bytes(base64.b64decode(response.json()["ExportSolutionFile"]))
    print(f"Exported {SOLUTION} ({'managed' if args.managed else 'unmanaged'}) to {target}")


if __name__ == "__main__":
    main()
