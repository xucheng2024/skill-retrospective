#!/usr/bin/env python3
"""Stateless, privacy-preserving manual assessor for reuse suggestions."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


SIGNALS = {"code_change", "repeated_debugging", "uat", "repeated_command", "migration_repair"}
BENEFITS = {"error_reduction", "time_reduction", "consistency"}
STATUSES = {"new", "suggested", "approved", "created", "declined"}
TARGET_KINDS = {"skill", "project_skill", "script"}
TOP_LEVEL = {
    "schema_version", "completed", "material_output", "signals", "occurrence_keys",
    "deterministic", "project_specific", "portable", "cross_project_occurrences",
    "clear_benefit", "error_prone", "candidate", "discovery", "settings",
}


def _skip(*codes: str) -> dict[str, Any]:
    return {"decision": "skip", "reason_codes": list(codes), "scope": None, "evidence_summary": {}, "message_key": None, "next_step": "none"}


def _identifier(value: object, *, maximum: int = 128) -> bool:
    if not isinstance(value, str) or not value or len(value) > maximum or value.startswith(("/", ".")):
        return False
    if ".." in value or "\\" in value:
        return False
    return all(character.isalnum() or character in "-_.:/" for character in value)


def _validate(payload: object) -> dict[str, Any]:
    if not isinstance(payload, dict) or set(payload) - TOP_LEVEL or payload.get("schema_version") != 2:
        raise ValueError("invalid_schema")
    required_bools = ("completed", "material_output", "deterministic", "project_specific", "portable", "error_prone")
    if not all(isinstance(payload.get(name), bool) for name in required_bools):
        raise ValueError("invalid_boolean")
    if type(payload.get("cross_project_occurrences")) is not int or payload["cross_project_occurrences"] < 0:
        raise ValueError("invalid_count")
    signals = payload.get("signals")
    if not isinstance(signals, list) or not all(isinstance(item, dict) and set(item) == {"kind", "count", "confirmed"} and item["kind"] in SIGNALS and isinstance(item["count"], int) and item["count"] >= 0 and isinstance(item["confirmed"], bool) for item in signals):
        raise ValueError("invalid_signals")
    occurrence_keys = payload.get("occurrence_keys")
    if not isinstance(occurrence_keys, list) or not all(_identifier(item, maximum=64) for item in occurrence_keys):
        raise ValueError("invalid_occurrence_keys")
    if len(set(occurrence_keys)) != len(occurrence_keys):
        raise ValueError("duplicate_occurrence_keys")
    if any(item["count"] > len(occurrence_keys) for item in signals if item["confirmed"]):
        raise ValueError("inconsistent_repeat_evidence")
    if payload["cross_project_occurrences"] > len(occurrence_keys):
        raise ValueError("inconsistent_cross_project_evidence")
    benefits = payload.get("clear_benefit", [])
    if not isinstance(benefits, list) or not all(item in BENEFITS for item in benefits):
        raise ValueError("invalid_benefit")
    candidate = payload.get("candidate")
    if not isinstance(candidate, dict) or set(candidate) != {"key", "status"}:
        raise ValueError("invalid_candidate")
    if not _identifier(candidate.get("key")) or candidate.get("status") not in STATUSES:
        raise ValueError("invalid_candidate")
    discovery = payload.get("discovery")
    discovery_keys = {"performed", "equivalent_exists", "existing_target", "target_kind", "dependency_count", "touches_shared_config"}
    if not isinstance(discovery, dict) or set(discovery) != discovery_keys:
        raise ValueError("invalid_discovery")
    if not all(isinstance(discovery.get(name), bool) for name in ("performed", "equivalent_exists", "touches_shared_config")):
        raise ValueError("invalid_discovery")
    if type(discovery.get("dependency_count")) is not int or discovery["dependency_count"] < 0:
        raise ValueError("invalid_discovery")
    target = discovery.get("existing_target")
    target_kind = discovery.get("target_kind")
    if target is not None and not _identifier(target):
        raise ValueError("invalid_target")
    if target_kind is not None and target_kind not in TARGET_KINDS:
        raise ValueError("invalid_target_kind")
    if discovery["equivalent_exists"] != (target is not None):
        raise ValueError("inconsistent_discovery_target")
    if (target is None) != (target_kind is None):
        raise ValueError("inconsistent_discovery_target")
    if not discovery["performed"] and (target is not None or discovery["dependency_count"] != 0 or discovery["touches_shared_config"]):
        raise ValueError("discovery_not_performed")
    settings = payload.get("settings", {})
    if not isinstance(settings, dict) or set(settings) - {"suggestions_enabled", "project_only"} or not all(isinstance(value, bool) for value in settings.values()):
        raise ValueError("invalid_settings")
    return payload


def assess(payload: dict[str, Any]) -> dict[str, Any]:
    settings = payload.get("settings", {})
    if not settings.get("suggestions_enabled", True):
        return _skip("suggestions_disabled")
    if not payload["completed"] or not payload["material_output"]:
        return _skip("not_completed_material_work")
    status = payload["candidate"]["status"]
    if status in {"suggested", "created", "declined"}:
        return _skip(f"candidate_{status}")
    confirmed = {item["kind"] for item in payload["signals"] if item["confirmed"] and item["count"] > 0}
    if not confirmed:
        return _skip("no_supported_signal")
    independent_occurrences = len(payload["occurrence_keys"])
    repeated = independent_occurrences >= 2
    clear_benefit = bool(payload.get("clear_benefit"))
    if not clear_benefit:
        return _skip("no_clear_benefit")
    if not repeated and not (payload["deterministic"] and payload["error_prone"]):
        return _skip("insufficient_repeat_evidence")
    evidence = {"signals": sorted(confirmed), "independent_occurrences": independent_occurrences, "clear_benefit": sorted(payload.get("clear_benefit", []))}
    discovery = payload["discovery"]
    if not discovery["performed"]:
        return {"decision": "inspect-existing", "reason_codes": ["bounded_discovery_required"], "scope": None, "evidence_summary": evidence, "message_key": "retro.inspect_existing", "next_step": "bounded_discovery"}
    next_step = "create_without_reasking" if status == "approved" else "ask_for_approval"
    implementation_scope = {"dependency_count": discovery["dependency_count"], "touches_shared_config": discovery["touches_shared_config"]}
    target = discovery["existing_target"]
    if target:
        return {"decision": "optimize-existing", "reason_codes": ["existing_target_confirmed"], "scope": "existing", "target": target, "target_kind": discovery["target_kind"], "implementation_scope": implementation_scope, "evidence_summary": evidence, "message_key": "retro.optimize_existing", "next_step": next_step}
    if payload["deterministic"] and ("repeated_command" in confirmed or "migration_repair" in confirmed):
        return {"decision": "propose-script", "reason_codes": ["deterministic_repeated_operation"], "scope": "project" if payload["project_specific"] else "global", "implementation_scope": implementation_scope, "evidence_summary": evidence, "message_key": "retro.propose_script", "next_step": next_step}
    if not payload["project_specific"] and payload["portable"] and payload["cross_project_occurrences"] >= 2 and not settings.get("project_only", False):
        return {"decision": "propose-global-skill", "reason_codes": ["portable_cross_project_evidence"], "scope": "global", "implementation_scope": implementation_scope, "evidence_summary": evidence, "message_key": "retro.propose_global_skill", "next_step": next_step}
    if payload["project_specific"]:
        return {"decision": "propose-project-skill", "reason_codes": ["project_specific_reuse"], "scope": "project", "implementation_scope": implementation_scope, "evidence_summary": evidence, "message_key": "retro.propose_project_skill", "next_step": next_step}
    return _skip("scope_not_reliable")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=argparse.FileType("r"), required=True)
    args = parser.parse_args()
    try:
        payload = _validate(json.load(args.input))
        result = assess(payload)
    except (ValueError, json.JSONDecodeError) as error:
        print(json.dumps(_skip(str(error))), file=sys.stdout)
        return 2
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
