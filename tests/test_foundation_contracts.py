"""Phase 1 foundation drift guards.

Pins the contracts frozen in docs/groovebox-service-contracts.md:
- backend/mcp/mcp-groovebox-manifest.json parses and lists exactly the
  MCP tools named in docs/groovebox-skills-catalog.md (both directions);
- every catalog endpoint exists as a route in app/main.py;
- GET /api/mcp/tools (TestClient) serves the manifest verbatim;
- .tasker.dev-flow.yaml is internally consistent (structural only —
  historical sprint status is not asserted).

Spool event shape itself is covered by tests/test_spool_adapter.py
and scripts/check-spool-schema.sh; not duplicated here.
"""

import json
import re
import unittest
from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from app.main import app, REPO_ROOT

CATALOG_PATH = REPO_ROOT / "docs" / "groovebox-skills-catalog.md"
MANIFEST_PATH = REPO_ROOT / "backend" / "mcp" / "mcp-groovebox-manifest.json"
TASKER_PATH = REPO_ROOT / ".tasker.dev-flow.yaml"
MAIN_PATH = REPO_ROOT / "app" / "main.py"

# Catalog rows: | `skill.id` | `groovebox_tool` | `METHOD /path` | ... |
CATALOG_ROW = re.compile(
    r"\| `[^`]+` \| `(groovebox_[^`]+)` \| `((?:GET|POST|PUT|DELETE) [^`]+)`"
)
ROUTE_DECL = re.compile(r'@app\.(get|post|put|delete|api_route)\("([^"]+)"')


def catalog_tools_and_endpoints() -> list[tuple[str, str]]:
    text = CATALOG_PATH.read_text(encoding="utf-8")
    return CATALOG_ROW.findall(text)


def manifest_tools() -> list[str]:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))["tools"]


def declared_routes() -> set[tuple[str, str]]:
    routes = set()
    for method, path in ROUTE_DECL.findall(MAIN_PATH.read_text(encoding="utf-8")):
        routes.add((method.upper(), path))
        if method == "api_route":
            # Catch-all proxy; any method on this path counts.
            for any_method in ("GET", "POST", "PUT", "DELETE"):
                routes.add((any_method, path))
    return routes


def normalize_catalog_path(path: str) -> str:
    # Catalog writes /api/patterns/{id}; the route is /{pattern_id}.
    return path.replace("{id}", "{pattern_id}")


class ManifestCatalogParityTest(unittest.TestCase):
    def test_manifest_parses_and_has_no_duplicates(self) -> None:
        tools = manifest_tools()
        self.assertEqual(len(tools), len(set(tools)))

    def test_manifest_matches_catalog_both_directions(self) -> None:
        catalog = {tool for tool, _ in catalog_tools_and_endpoints()}
        manifest = set(manifest_tools())
        self.assertEqual(catalog - manifest, set(), "in catalog, missing from manifest")
        self.assertEqual(manifest - catalog, set(), "in manifest, missing from catalog")

    def test_every_catalog_endpoint_is_a_route(self) -> None:
        routes = declared_routes()
        for tool, endpoint in catalog_tools_and_endpoints():
            method, path = endpoint.split(" ", 1)
            normalized = normalize_catalog_path(path)
            self.assertIn(
                (method, normalized),
                routes,
                f"{tool}: {endpoint} has no route in app/main.py",
            )

    def test_mcp_tools_endpoint_serves_manifest(self) -> None:
        response = TestClient(app).get("/api/mcp/tools")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), json.loads(MANIFEST_PATH.read_text(encoding="utf-8")))


class TaskerFlowConsistencyTest(unittest.TestCase):
    def setUp(self) -> None:
        self.flow = yaml.safe_load(TASKER_PATH.read_text(encoding="utf-8"))

    def test_counts_agree(self) -> None:
        tasks = self.flow["tasks"]
        self.assertEqual(len(tasks), self.flow["task_count"])
        self.assertEqual(len(tasks), self.flow["sprint"]["total_tasks"])
        self.assertEqual(
            sum(lane["count"] for lane in self.flow["lanes"].values()),
            self.flow["task_count"],
        )

    def test_uids_unique_and_lanes_consistent(self) -> None:
        uids = [task["uid"] for task in self.flow["tasks"]]
        self.assertEqual(len(uids), len(set(uids)))
        lane_tasks: dict[str, list[str]] = {}
        for lane, info in self.flow["lanes"].items():
            self.assertEqual(info["count"], len(info["tasks"]), lane)
            for uid in info["tasks"]:
                self.assertIn(uid, uids, f"{lane}: unknown uid {uid}")
            lane_tasks[lane] = info["tasks"]
        for task in self.flow["tasks"]:
            self.assertIn(task["lane"], self.flow["lanes"])
            self.assertIn(task["uid"], lane_tasks[task["lane"]])


if __name__ == "__main__":
    unittest.main()
