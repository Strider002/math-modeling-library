"""Resolve the minimum reading set for a modeling route and stage."""

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import sys


CATEGORIES = ("required", "optional", "deferred", "forbidden")
DIMENSIONS = ("intent", "data_structure", "response_support", "task_goal", "risk")
MANIFEST = Path(__file__).resolve().parents[1] / "routing-manifest.yaml"


def index_records(items, name):
    result = {}
    for item in items:
        key = item["id"]
        if not key or key.casefold() in result:
            raise ValueError(f"Missing or duplicate {name} ID: {key}")
        result[key.casefold()] = item
    if not result:
        raise ValueError(f"Manifest has no {name} entries")
    return result


def open_manifest(path):
    data = path.read_bytes()
    manifest = json.loads(data)
    if not manifest.get("schema_version"):
        raise ValueError("Missing manifest schema_version")
    stages = index_records(manifest["stages"], "stage")
    routes = index_records(manifest["routes"], "route")
    for route in routes.values():
        scopes = route["resource_stages"]
        if not scopes or len(set(scopes)) != len(scopes):
            raise ValueError(f"Missing or duplicate resource stages: {route['id']}")
        if scopes != ["any"] and set(scopes) - stages.keys():
            raise ValueError(f"Unknown resource stage: {route['id']}")
        if set(route["default_stages"] + route["deferred_stages"]) - stages.keys():
            raise ValueError(f"Unknown default or deferred stage: {route['id']}")
        for dimension in DIMENSIONS:
            configured = route["dimensions"][dimension]
            allowed = manifest["controlled_vocabulary"][dimension]
            if not configured or len(set(configured)) != len(configured) or not set(configured) <= set(allowed):
                raise ValueError(f"Invalid {dimension} for {route['id']}")
    return manifest, stages, routes, sha256(data).hexdigest()


def locate(root, relative):
    path = PurePosixPath(relative)
    if not path.parts or path.is_absolute() or ".." in path.parts or ":" in relative or "\\" in relative:
        raise ValueError(f"Resource must stay in the Skill directory: {relative}")
    full = (root / path).resolve(strict=True)
    if not full.is_relative_to(root):
        raise ValueError(f"Resource is outside the Skill directory: {relative}")
    if relative.endswith("/") != full.is_dir():
        raise ValueError(f"Resource type does not match the declared path: {relative}")


def resolve(manifest_path, route_ids, stage_ids=None):
    manifest_path = manifest_path.resolve()
    manifest, stages, route_index, digest = open_manifest(manifest_path)
    if not route_ids and not stage_ids:
        raise ValueError("Specify --route, --stage or --list")
    routes = [route_index[route.casefold()] for route in dict.fromkeys(route_ids)]
    if stage_ids is None:
        stage_ids = [name for route in routes for name in route["default_stages"]]
    active = {name.casefold() for name in stage_ids}
    deferred = {name for route in routes for name in route["deferred_stages"]} - active
    buckets = {category: {} for category in CATEGORIES}

    def add(entries, category, origin):
        for entry in entries:
            relative, reason = entry["path"].strip(), entry["reason"].strip()
            if not relative or not reason:
                raise ValueError("Every resource needs a path and reason")
            locate(manifest_path.parent, relative)
            bucket = buckets[category]
            bucket.setdefault(relative, set()).add(f"{origin}：{reason}")

    add(manifest["default_forbidden"], "forbidden", "默认边界")
    add(manifest["permanent"]["required"], "required", "永久门禁")
    route_scopes = []
    for route in routes:
        scope = route["resource_stages"]
        enabled = scope == ["any"] or bool(active.intersection(scope))
        title = f"路由 {route['id']}"
        route_scopes.append(dict(id=route["id"], resource_stages=scope, resource_active=enabled))
        for category in CATEGORIES:
            if not enabled and category in {"required", "optional"}:
                add(route.get(category, []), "deferred", f"{title}（当前阶段不在资源作用域）")
            else:
                add(route.get(category, []), category, title)
    for set_of_stages, postponing in ((active, False), (deferred, True)):
        for stage in sorted(set_of_stages):
            for category in ("required", "optional"):
                source = ("后续阶段 " if postponing else "阶段 ") + stage
                add(stages[stage].get(category, []), "deferred" if postponing else category, source)

    covered = set()
    output = {}
    for category in CATEGORIES:
        bucket = buckets[category]
        output[category] = [
            dict(path=path, reasons=sorted(bucket[path]), exists=True) for path in sorted(bucket.keys() - covered)
        ]
        covered.update(bucket)
    return {
        "manifest": dict(schema_version=manifest["schema_version"], sha256=digest),
        "selected_routes": sorted(route["id"] for route in routes),
        "active_stages": sorted(active),
        "route_scopes": sorted(route_scopes, key=lambda entry: entry["id"]),
        "dimensions": {
            dimension: sorted({value for route in routes for value in route["dimensions"][dimension]})
            for dimension in DIMENSIONS
        },
        **output,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--route", nargs="+", default=[])
    parser.add_argument("--stage", nargs="+")
    parser.add_argument("--list", action="store_true", help="List available route IDs")
    parser.add_argument("--json", action="store_true", help="Write a JSON result")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.list:
            if args.route or args.stage:
                parser.error("--list cannot be combined with a route or stage")
            _, _, routes, _ = open_manifest(args.manifest)
            if args.json:
                print(json.dumps([routes[key] for key in sorted(routes)], ensure_ascii=False, indent=2))
            else:
                for key, route in sorted(routes.items()):
                    print(f"{key} | {route['label']} | {', '.join(route['default_stages'])}")
            return
        result = resolve(args.manifest, args.route, args.stage)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("ROUTES=" + ", ".join(result["selected_routes"]))
        print("STAGES=" + ", ".join(result["active_stages"]))
        for category in CATEGORIES:
            print(f"\n[{category.upper()}]")
            for item in result[category]:
                print("- " + item["path"])
                for reason in item["reasons"]:
                    print("  " + reason)


if __name__ == "__main__":
    main()
