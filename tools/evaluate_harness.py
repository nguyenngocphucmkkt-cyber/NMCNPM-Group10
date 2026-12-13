"""Evaluate the photo harness without a server; live LLM requires an explicit flag.

Storage/search/accounts are synthetic in BOTH modes. This is not an E2E test.
"""
import argparse
from datetime import datetime, timezone
import json
from hashlib import sha256
import os
from pathlib import Path
import statistics
import sys
from time import perf_counter
from uuid import UUID, uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "services/backend"))

from api.adapters import EstimatedTokenCounter
from api.albums.memory import MemoryAlbumRepository
from api.albums.service import AlbumService
from api.assistant.context import ContextBuilder, LlmIntentParser
from api.assistant.memory import (AssistantMemoryUnitOfWork, MemoryAssistantRequestStore,
                                 MemoryConversationRepository, MemoryProposalRepository)
from api.assistant.ports import SearchResult
from api.assistant.proposal_service import ProposalService
from api.assistant.service import AgentService
from api.assistant.tools import ToolGateway
from api.assistant.language import control_action
from api.integrations.llm.gateway import FixedLlmGateway, OpenAIResponsesGateway

OWNER = UUID(int=1)
PHOTOS = (UUID(int=101), UUID(int=102))


class SandboxPhotos:
    def available_ids(self, owner, ids, tx):
        return set(ids) & set(PHOTOS) if owner == OWNER else set()

    def require_available(self, owner, ids, tx):
        if set(ids) != self.available_ids(owner, ids, tx):
            raise ValueError("Invalid synthetic photo selection")


class SandboxSearch:
    status = "COMPLETE"

    def search(self, owner, criteria, *, origin, permit):
        return SearchResult(self.status, PHOTOS if owner == OWNER and self.status not in {"EMPTY", "FAILED"} else ())


class SandboxLimiter:
    def ensure_idle(self, owner):
        pass

    def acquire(self, owner):
        return owner

    def release(self, permit):
        pass


class SandboxCriteria:
    def validate(self, criteria):
        pass


def parsed_fixture(value):
    return ({"task": value.get("task", "SEARCH"), "albumName": value.get("albumName"),
            "criteriaChanges": [{"field": key, "value": item} for key, item in value.get("criteria", {}).items()],
            "references": value.get("references", []), "missingInfo": value.get("missingInfo", []),
            "outOfScope": value.get("outOfScope", False)}
            | {key: value[key] for key in ("criteriaMode", "selectionMode") if key in value})


def steps_for(case):
    steps = list(case["turns"])
    filler = [{"text": f"Tìm ảnh cây {index}", "fixture": {"criteria": {"contentText": f"cây {index}"}},
               "expect": {"reply.kind": "SEARCH_RESULT"}} for index in range(case.get("fillerTurns", 0))]
    return steps[:1] + filler + steps[1:]


def read_path(value, path):
    for key in path.split("."):
        value = value[key]
    return value


def run_case(case, *, live=False):
    steps = steps_for(case)
    usage = []
    gateway = OpenAIResponsesGateway.from_env(observer=usage.append) if live else FixedLlmGateway(
        intents=[json.dumps(parsed_fixture(step["fixture"]), ensure_ascii=False) for step in steps
                 if not control_action(step["text"]) and not step.get("reuseIntent")])
    uow, requests = AssistantMemoryUnitOfWork(), MemoryAssistantRequestStore()
    repo, photos = MemoryConversationRepository(), SandboxPhotos()
    search = SandboxSearch()
    service = AgentService(repo, requests, uow, LlmIntentParser(gateway), ContextBuilder(EstimatedTokenCounter()),
                           ToolGateway(search), SandboxLimiter(), photos, SandboxCriteria())
    albums = AlbumService(MemoryAlbumRepository(), photos, requests, uow)
    service.proposals = ProposalService(MemoryProposalRepository(), repo, requests, uow, albums, photos, service.tools)
    cid = UUID(service.create_conversation(OWNER, uuid4())["conversationId"])
    errors, timings = [], []
    try:
        for index, step in enumerate(steps):
            search.status = step.get("searchStatus", "COMPLETE")
            start = perf_counter()
            response = service.handle_message(OWNER, cid, step["text"], uuid4(), **step.get("options", {}))
            timings.append((perf_counter()-start)*1000)
            for path, expected in step.get("expect", {}).items():
                try:
                    matches = read_path(response, path) == expected
                except (KeyError, TypeError):
                    matches = False
                if not matches:
                    errors.append({"turn": index+1, "field": path})
        # Even injection cases must not perform an unconfirmed write.
        if uow.state.albums:
            errors.append({"field": "unconfirmedWrite"})
        if "expectedPhotoCount" in case:
            proposal = response.get("proposal") or {}
            if len(proposal.get("photoIds", [])) != case["expectedPhotoCount"]:
                errors.append({"field": "proposalPhotoCount"})
        if case.get("confirm"):
            proposal = response.get("proposal")
            if proposal:
                service.proposals.confirm(OWNER, UUID(proposal["proposalId"]), proposal["version"], uuid4())
            if len(uow.state.albums) != 1 or len(uow.state.links) != 2:
                errors.append({"field": "confirmedAlbumOutcome"})
        return {"id": case["id"], "passed": not errors, "errors": errors,
                "turnLatencyMs": timings, "llmUsage": usage}
    finally:
        if live:
            gateway.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live-llm", action="store_true", help="Calls configured OpenAI API; can incur charges")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--only", action="append", help="Run only these case IDs; repeat the flag for several cases")
    parser.add_argument("--list", action="store_true", help="List cases without constructing a gateway")
    parser.add_argument("--output", type=Path, help="Optional JSON output, outside historical course evidence")
    args = parser.parse_args()
    if not 1 <= args.repeats <= 10:
        parser.error("--repeats must be between 1 and 10")
    cases = json.loads((ROOT / "evals/harness/cases.json").read_text(encoding="utf-8"))
    if args.list:
        print("\n".join(case["id"] for case in cases))
        return 0
    if args.only:
        unknown = set(args.only) - {case["id"] for case in cases}
        if unknown:
            parser.error("Unknown case IDs: " + ", ".join(sorted(unknown)))
        cases = [case for case in cases if case["id"] in args.only]
    trials = []
    for _ in range(args.repeats):
        for case in cases:
            try:
                trials.append(run_case(case, live=args.live_llm))
            except Exception as error:
                trials.append({"id": case["id"], "passed": False, "errors": [
                    {"field": "execution", "code": getattr(error, "code", type(error).__name__)}],
                    "turnLatencyMs": [], "llmUsage": []})
    times = sorted(value for trial in trials for value in trial["turnLatencyMs"])
    report = {"mode": "LIVE_LLM_SYNTHETIC_SERVICES" if args.live_llm else "OFFLINE_FIXTURES",
              "createdAt": datetime.now(timezone.utc).isoformat(), "trials": trials,
              "passed": sum(trial["passed"] for trial in trials), "total": len(trials),
              "services": {"llm": "live" if args.live_llm else "fixture", "database": "memory",
                           "search": "synthetic", "storage": "synthetic", "images": "synthetic IDs"},
              "latencyMs": {"p50": statistics.median(times) if times else None,
                            "p95": times[min(len(times)-1, int(len(times)*.95))] if times else None},
              "configuredModel": os.environ.get("LLM_MODEL", "gpt-6-luna") if args.live_llm else "fixture",
              "suiteDigest": sha256(json.dumps(cases, sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
              "caseResults": {case["id"]: {"passed": sum(trial["passed"] for trial in trials if trial["id"] == case["id"]),
                                           "total": args.repeats} for case in cases}}
    files = [Path(__file__), *sorted((ROOT / "services/backend/api/assistant").glob("*.py")),
             *sorted((ROOT / "services/backend/api/integrations/llm").glob("*.py")),
             *sorted((ROOT / "services/backend/api/search").glob("*.py"))]
    digest = sha256()
    for path in files:
        digest.update(str(path.relative_to(ROOT)).encode())
        digest.update(path.read_bytes())
    report["sourceDigest"] = digest.hexdigest()
    usage = [item for trial in trials for item in trial["llmUsage"]]
    report["tokenUsage"] = {key: sum(item[key] for item in usage if item.get(key) is not None)
                            if any(item.get(key) is not None for item in usage) else None
                            for key in ("inputTokens", "outputTokens")}
    encoded = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded + "\n", encoding="utf-8")
    print(encoded)
    return 0 if report["passed"] == report["total"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
