from __future__ import annotations

import unittest

from scripts.assess_reuse import _validate, assess


def payload(**changes):
    base = {"schema_version": 2, "completed": True, "material_output": True, "signals": [{"kind": "repeated_debugging", "count": 2, "confirmed": True}], "occurrence_keys": ["run-1", "run-2"], "deterministic": False, "project_specific": True, "clear_benefit": ["error_reduction"], "error_prone": False, "candidate": {"key": "candidate-1", "status": "new"}, "discovery": {"performed": True, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 1, "touches_shared_config": False}, "settings": {}}
    return {**base, **changes}


class AssessReuseTests(unittest.TestCase):
    def test_scenario_matrix(self):
        scenarios = [
            ("ordinary_code_change", payload(signals=[{"kind": "code_change", "count": 1, "confirmed": True}], occurrence_keys=["run-1"]), "skip"),
            ("repeated_debugging", payload(), "propose-project-skill"),
            ("uat_fixture", payload(signals=[{"kind": "uat", "count": 2, "confirmed": True}]), "propose-project-skill"),
            ("migration_repair", payload(signals=[{"kind": "migration_repair", "count": 2, "confirmed": True}], deterministic=True), "propose-script"),
            ("repeated_command", payload(signals=[{"kind": "repeated_command", "count": 2, "confirmed": True}], deterministic=True), "propose-script"),
            ("existing_project_skill", payload(discovery={"performed": True, "equivalent_exists": True, "existing_target": "project-workflow", "target_kind": "project_skill", "dependency_count": 2, "touches_shared_config": False}), "optimize-existing"),
            ("non_project_scope", payload(project_specific=False), "skip"),
        ]
        for name, scenario, expected in scenarios:
            with self.subTest(name=name):
                self.assertEqual(assess(scenario)["decision"], expected)

    def test_incomplete_and_single_event_skip(self):
        self.assertEqual(assess(payload(completed=False))["decision"], "skip")
        self.assertEqual(assess(payload(occurrence_keys=["run-1"], signals=[{"kind": "repeated_debugging", "count": 1, "confirmed": True}], deterministic=False))["decision"], "skip")

    def test_ordinary_code_change_is_not_a_reuse_signal(self):
        with self.assertRaises(ValueError):
            _validate(payload(signals=[{"kind": "code_change", "count": 2, "confirmed": True}]))
        requested = payload(signals=[{"kind": "explicit_reuse_request", "count": 2, "confirmed": True}])
        self.assertEqual(assess(requested)["decision"], "propose-project-skill")

    def test_existing_target_wins(self):
        result = assess(payload(discovery={"performed": True, "equivalent_exists": True, "existing_target": "project-uat", "target_kind": "project_skill", "dependency_count": 0, "touches_shared_config": False}))
        self.assertEqual(result["decision"], "optimize-existing")
        self.assertNotIn("task", result)
        self.assertNotIn("root", result)
        self.assertNotIn("message_key", result)

    def test_deterministic_operation_proposes_script(self):
        result = assess(payload(signals=[{"kind": "repeated_command", "count": 2, "confirmed": True}], deterministic=True))
        self.assertEqual(result["decision"], "propose-script")

    def test_non_project_work_skips(self):
        self.assertEqual(assess(payload(project_specific=False))["decision"], "skip")
        self.assertEqual(assess(payload(project_specific=False))["reason_codes"], ["project_scope_required"])

    def test_disabled_suggestions_skip(self):
        self.assertEqual(assess(payload(settings={"suggestions_enabled": False}))["decision"], "skip")

    def test_missing_supported_signal_skips(self):
        self.assertEqual(assess(payload(signals=[]))["decision"], "skip")

    def test_project_specific_work_proposes_project_skill(self):
        result = assess(payload())
        self.assertEqual(result["decision"], "propose-project-skill")
        self.assertEqual(result["candidate_key"], "candidate-1")

    def test_free_text_and_paths_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate({**payload(), "task": "secret /private/customer.log"})

    def test_dead_global_fields_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate({**payload(), "portable": True})
        with self.assertRaises(ValueError):
            _validate({**payload(), "cross_project_occurrences": 2})
        with self.assertRaises(ValueError):
            _validate(payload(settings={"project_only": True}))

    def test_inconsistent_or_boolean_counts_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate(payload(signals=[{"kind": "repeated_debugging", "count": 3, "confirmed": True}]))
        with self.assertRaises(ValueError):
            _validate(payload(completed="yes"))

    def test_non_skip_requires_benefit_and_single_event_requires_error_prone(self):
        self.assertEqual(assess(payload(clear_benefit=[]))["decision"], "skip")
        single = payload(signals=[{"kind": "migration_repair", "count": 1, "confirmed": True}], occurrence_keys=["run-1"], deterministic=True)
        self.assertEqual(assess(single)["decision"], "skip")
        self.assertEqual(assess({**single, "error_prone": True})["decision"], "propose-script")

    def test_positive_screen_requires_one_bounded_discovery(self):
        result = assess(payload(discovery={"performed": False, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 0, "touches_shared_config": False}))
        self.assertEqual(result["decision"], "inspect-existing")
        self.assertEqual(result["next_step"], "bounded_discovery")

    def test_candidate_status_prevents_nagging_or_reasking(self):
        for status in ("suggested", "created", "declined"):
            with self.subTest(status=status):
                self.assertEqual(assess(payload(candidate={"key": "candidate-1", "status": status}))["decision"], "skip")
        approved = assess(payload(candidate={"key": "candidate-1", "status": "approved"}))
        self.assertEqual(approved["next_step"], "create_project_asset")

    def test_new_or_approved_candidate_creates(self):
        result = assess(payload())
        self.assertEqual(result["decision"], "propose-project-skill")
        self.assertEqual(result["next_step"], "create_project_asset")
        approved = assess(payload(candidate={"key": "candidate-1", "status": "approved"}))
        self.assertEqual(approved["decision"], "propose-project-skill")
        self.assertEqual(approved["next_step"], "create_project_asset")

    def test_occurrence_keys_must_be_unique(self):
        with self.assertRaises(ValueError):
            _validate(payload(occurrence_keys=["same-run", "same-run"]))

    def test_shared_config_skips_including_existing_targets(self):
        result = assess(payload(discovery={"performed": True, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 3, "touches_shared_config": True}))
        self.assertEqual(result["decision"], "skip")
        self.assertEqual(result["reason_codes"], ["shared_config_out_of_scope"])
        existing = assess(payload(discovery={"performed": True, "equivalent_exists": True, "existing_target": "project-workflow", "target_kind": "project_skill", "dependency_count": 2, "touches_shared_config": True}))
        self.assertEqual(existing["decision"], "skip")
        self.assertEqual(existing["reason_codes"], ["shared_config_out_of_scope"])

    def test_scope_reports_dependencies_without_shared_config(self):
        result = assess(payload(discovery={"performed": True, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 3, "touches_shared_config": False}))
        self.assertEqual(result["implementation_scope"], {"dependency_count": 3, "touches_shared_config": False})
        self.assertEqual(result["next_step"], "create_project_asset")

    def test_public_skill_equivalent_skips_before_project_or_script_fallback(self):
        namespaced = payload(discovery={"performed": True, "equivalent_exists": True, "existing_target": "plugin:workflow-saver/v2", "target_kind": "skill", "dependency_count": 0, "touches_shared_config": False})
        self.assertEqual(_validate(namespaced)["discovery"]["existing_target"], "plugin:workflow-saver/v2")
        result = assess(namespaced)
        self.assertEqual(result["decision"], "skip")
        self.assertEqual(result["reason_codes"], ["equivalent_public_skill"])
        deterministic = payload(signals=[{"kind": "repeated_command", "count": 2, "confirmed": True}], deterministic=True, discovery={"performed": True, "equivalent_exists": True, "existing_target": "plugin:workflow-saver/v2", "target_kind": "skill", "dependency_count": 0, "touches_shared_config": False})
        self.assertEqual(assess(deterministic)["decision"], "skip")
        with self.assertRaises(ValueError):
            _validate(payload(discovery={"performed": True, "equivalent_exists": True, "existing_target": "/private/customer", "target_kind": "skill", "dependency_count": 0, "touches_shared_config": False}))

    def test_old_schema_and_unperformed_discovery_claims_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate({**payload(), "schema_version": 1})
        with self.assertRaises(ValueError):
            _validate(payload(discovery={"performed": False, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 1, "touches_shared_config": False}))

    def test_approved_candidate_still_requires_discovery_first(self):
        result = assess(payload(candidate={"key": "candidate-1", "status": "approved"}, discovery={"performed": False, "equivalent_exists": False, "existing_target": None, "target_kind": None, "dependency_count": 0, "touches_shared_config": False}))
        self.assertEqual(result["decision"], "inspect-existing")
        self.assertEqual(result["next_step"], "bounded_discovery")
