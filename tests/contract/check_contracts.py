"""Validate domain contracts/examples, optionally using immutable Git snapshots in a temp directory."""

import argparse
import json
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote
from zoneinfo import ZoneInfo

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError
from openapi_spec_validator import validate

ROOT = Path(__file__).resolve().parents[2]
METHODS = {"get", "post", "put", "patch", "delete", "head", "options"}
SNAPSHOTS = {
    "library": {
        "documents": {"contracts/openapi/library.yaml"},
        "examples": {"library"},
    },
    "search": {
        "documents": {"contracts/openapi/search.yaml", "contracts/model.yaml"},
        "examples": {"search", "model"},
    },
    "assistant": {
        "documents": {
            "contracts/openapi/albums.yaml",
            "contracts/openapi/assistant.yaml",
        },
        "examples": {"albums", "assistant"},
    },
}


class ContractReader:
    def __init__(self, contracts: Path):
        self.contracts = contracts.resolve()
        self.cache = {}

    def load(self, path):
        path = path.resolve()
        if not path.is_relative_to(self.contracts):
            raise ValueError("Reference escapes contracts/.")
        if path not in self.cache:
            self.cache[path] = yaml.safe_load(path.read_text(encoding="utf-8"))
        return self.cache[path]

    def resolve(self, node, source, active=frozenset()):
        if isinstance(node, list):
            return [self.resolve(child, source, active) for child in node]
        if not isinstance(node, dict):
            return node
        if "externalValue" in node:
            return {"value": self.load(source.parent / node["externalValue"])}
        if "$ref" in node:
            filename, _, pointer = node["$ref"].partition("#")
            target = (
                (source.parent / unquote(filename)).resolve() if filename else source
            )
            key = (target, pointer)
            if key in active:
                raise ValueError(
                    "Recursive reference requires a schema-aware resolver."
                )
            value = self.load(target)
            for part in pointer.lstrip("/").split("/") if pointer else []:
                value = value[unquote(part).replace("~1", "/").replace("~0", "~")]
            result = self.resolve(value, target, active | {key})
            return {
                **result,
                **{
                    name: self.resolve(child, source, active)
                    for name, child in node.items()
                    if name != "$ref"
                },
            }
        return {
            name: self.resolve(child, source, active) for name, child in node.items()
        }


def examples(media):
    if "example" in media:
        yield "example", media["example"]
    for name, example in media.get("examples", {}).items():
        if isinstance(example, dict) and "value" in example:
            yield name, example["value"]


def check_document(path, reader):
    summary = {
        "document": str(path.relative_to(reader.contracts.parent)),
        "operations": 0,
        "examples": 0,
        "issues": [],
    }
    try:
        raw = reader.load(path)
        if not isinstance(raw, dict) or "openapi" not in raw:
            return None
        document = reader.resolve(raw, path)
        validate(raw, base_uri=path.as_uri())
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        RecursionError,
        SchemaError,
        ValidationError,
    ) as error:
        summary["issues"].append({"location": "document", "detail": str(error)[:1200]})
        return summary

    def check_media(media, location):
        seen = 0
        for media_type, body in media.items():
            for name, value in examples(body):
                seen += 1
                summary["examples"] += 1
                if "schema" not in body:
                    summary["issues"].append(
                        {
                            "location": location + "/" + name,
                            "detail": "Example has no schema.",
                        }
                    )
                    continue
                errors = list(
                    Draft202012Validator(
                        body["schema"], format_checker=FormatChecker()
                    ).iter_errors(value)
                )
                for error in errors:
                    pointer = "/".join(str(part) for part in error.absolute_path)
                    summary["issues"].append(
                        {
                            "location": f"{location}/{media_type}/{name}/{pointer}",
                            "detail": error.message[:500],
                        }
                    )
        return seen

    for endpoint, item in document.get("paths", {}).items():
        for method, operation in item.items():
            if method not in METHODS:
                continue
            summary["operations"] += 1
            location = method.upper() + " " + endpoint
            success = error = False
            for status, response in operation["responses"].items():
                seen = check_media(
                    response.get("content", {}), location + "/response/" + str(status)
                )
                success |= bool(seen and str(status).startswith("2"))
                error |= bool(seen and str(status).startswith(("4", "5")))
            if not success or not error:
                summary["issues"].append(
                    {
                        "location": location,
                        "detail": "Missing success or error response example.",
                    }
                )
            if "requestBody" in operation:
                check_media(
                    operation["requestBody"].get("content", {}), location + "/request"
                )
    return summary


def add_snapshot(root, owner, ref):
    policy = SNAPSHOTS[owner]
    sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", ref + "^{commit}"], cwd=ROOT, text=True
    ).strip()
    files = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", sha, "contracts/"], cwd=ROOT, text=True
    ).splitlines()
    selected = []
    for name in files:
        parts = Path(name).parts
        is_example = (
            len(parts) >= 4
            and parts[:2] == ("contracts", "examples")
            and parts[2] in policy["examples"]
        )
        if name not in policy["documents"] and not is_example:
            continue
        target = root / name
        if not target.resolve().is_relative_to((root / "contracts").resolve()):
            raise ValueError("Snapshot path escapes contracts/.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(
            subprocess.check_output(["git", "show", sha + ":" + name], cwd=ROOT)
        )
        selected.append(name)
    if not policy["documents"].issubset(selected):
        raise ValueError("Snapshot is missing a domain contract: " + owner)
    return {"owner": owner, "ref": ref, "commit": sha, "files": len(selected)}


def assemble_preview(root):
    """Check a combined API root without changing the tracked root or importing module code."""
    source = root / "contracts/openapi/root.yaml"
    document = yaml.safe_load(source.read_text(encoding="utf-8"))
    for filename in ["library.yaml", "search.yaml", "albums.yaml", "assistant.yaml"]:
        path = source.parent / filename
        if not path.exists():
            continue
        domain = yaml.safe_load(path.read_text(encoding="utf-8"))
        for endpoint in domain.get("paths", {}):
            if endpoint in document["paths"]:
                raise ValueError("Multiple domain owners define API path: " + endpoint)
            pointer = endpoint.replace("~", "~0").replace("/", "~1")
            document["paths"][endpoint] = {
                "$ref": "./" + filename + "#/paths/" + pointer
            }
        schemes = document.setdefault("components", {}).setdefault(
            "securitySchemes", {}
        )
        for name in domain.get("components", {}).get("securitySchemes", {}):
            schemes.setdefault(
                name, {"$ref": "./" + filename + "#/components/securitySchemes/" + name}
            )
    target = source.parent / "root-preview.yaml"
    target.write_text(yaml.safe_dump(document, allow_unicode=True, sort_keys=False))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", action="append", default=[], metavar="OWNER=REF")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = {
        "recordedAt": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).isoformat(),
        "snapshots": [],
        "documents": [],
        "scope": "OpenAPI/schema/example checks only; no module code executed or merged",
        "baseCommit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "workingTreeDirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT)
        ),
    }
    with tempfile.TemporaryDirectory(prefix="group10-contracts-") as directory:
        root = Path(directory)
        shutil.copytree(ROOT / "contracts", root / "contracts")
        seen = set()
        for selection in args.snapshot:
            owner, separator, ref = selection.partition("=")
            if not separator or owner not in SNAPSHOTS or owner in seen:
                parser.error(
                    "Use each owner once: library=REF, search=REF, assistant=REF."
                )
            seen.add(owner)
            report["snapshots"].append(add_snapshot(root, owner, ref))
        reader = ContractReader(root / "contracts")
        assemble_preview(root)
        paths = sorted((root / "contracts/openapi").glob("*.yaml"))
        model = root / "contracts/model.yaml"
        if model.exists():
            paths.append(model)
        for path in paths:
            summary = check_document(path, reader)
            if summary is not None:
                report["documents"].append(summary)
                print(
                    f"{summary['document']}: {summary['operations']} operations, {summary['examples']} examples, {len(summary['issues'])} issues"
                )
                for issue in summary["issues"]:
                    print("  " + issue["location"] + ": " + issue["detail"])
    report["passed"] = all(not item["issues"] for item in report["documents"])
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
