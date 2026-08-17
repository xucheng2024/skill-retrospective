#!/usr/bin/env python3
"""Stateless, privacy-preserving manual assessor for reuse suggestions."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


SIGNALS = {"code_change", "repeated_debugging", "uat", "repeated_command", "migration_repair"}
BENEFITS = {"error_reduction", "time_reduction", "consistency"}
TOP_LEVEL = {
    "schema_version", "completed", "material_output", "signals",
    "independent_occurrences", "deterministic", "project_specific", "portable",
    "cross_project_occurrences", "clear_benefit", "error_prone", "existing_target", "settings",
}


def _skip(*codes: str) -> dict[str, Any]:
    return {"decision": "skip", "reason_codes": list(codes), "scope": None, "evidence_summary": {}, "message_key": None, "next_step": "none"}


def _validate(payload: object) -> dict[str, Any]:
    if not isinstance(payload, dict) or set(payload) - TOP_LEVEL or payload.get("schema_version") != 1:
        raise ValueError("invalid_schema")
    required_bools = ("completed", "material_output", "deterministic", "project_specific", "portable", "error_prone")
    if not all(isinstance(payload.get(name), bool) for name in required_bools):
        raise ValueError("invalid_boolean")
    counts = ("independent_occurrences", "cross_project_occurrences")
    if not all(type(payload.get(name)) is int and payload[name] >= 0 for name in counts):
        raise ValueError("invalid_count")
    signals = payload.get("signals")
    if not isinstance(signals, list) or not all(isinstance(item, dict) and set(item) == {"kind", "count", "confirmed"} and item["kind"] in SIGNALS and isinstance(item["count"], int) and item["count"] >= 0 and isinstance(item["confirmed"], bool) for item in signals):
        raise ValueError("invalid_signals")
    confirmed_counts = [item["count"] for item in signals if item["confirmed"]]
    if payload["independent_occurrences"] > (max(confirmed_counts) if confirmed_counts else 0):
        raise ValueError("inconsistent_repeat_evidence")
    benefits = payload.get("clear_benefit", [])
    if not isinstance(benefits, list) or not all(item in BENEFITS for item in benefits):
        raise ValueError("invalid_benefit")
    target = payload.get("existing_target")
    if target is not None and (not isinstance(target, str) or not target.replace("-", "").isalnum() or len(target) > 64):
        raise ValueError("invalid_target")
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
    confirmed = {item["kind"] for item in payload["signals"] if item["confirmed"] and item["count"] > 0}
    if not confirmed:
        return _skip("no_supported_signal")
    repeated = payload["independent_occurrences"] >= 2
    clear_benefit = bool(payload.get("clear_benefit"))
    if not clear_benefit:
        return _skip("no_clear_benefit")
    if not repeated and not (payload["deterministic"] and payload["error_prone"]):
        return _skip("insufficient_repeat_evidence")
    evidence = {"signals": sorted(confirmed), "independent_occurrences": payload["independent_occurrences"], "clear_benefit": sorted(payload.get("clear_benefit", []))}
    target = payload.get("existing_target")
    if target:
        return {"decision": "optimize-existing", "reason_codes": ["existing_target_confirmed"], "scope": "existing", "target": target, "evidence_summary": evidence, "message_key": "retro.optimize_existing", "next_step": "ask_for_approval"}
    if payload["deterministic"] and ("repeated_command" in confirmed or "migration_repair" in confirmed):
        return {"decision": "propose-script", "reason_codes": ["deterministic_repeated_operation"], "scope": "project" if payload["project_specific"] else "global", "evidence_summary": evidence, "message_key": "retro.propose_script", "next_step": "ask_for_approval"}
    if not payload["project_specific"] and payload["portable"] and payload["cross_project_occurrences"] >= 2 and not settings.get("project_only", False):
        return {"decision": "propose-global-skill", "reason_codes": ["portable_cross_project_evidence"], "scope": "global", "evidence_summary": evidence, "message_key": "retro.propose_global_skill", "next_step": "ask_for_approval"}
    if payload["project_specific"]:
        return {"decision": "propose-project-skill", "reason_codes": ["project_specific_reuse"], "scope": "project", "evidence_summary": evidence, "message_key": "retro.propose_project_skill", "next_step": "ask_for_approval"}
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
