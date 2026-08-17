from __future__ import annotations

import unittest

from scripts.assess_reuse import _validate, assess


def payload(**changes):
    base = {"schema_version": 1, "completed": True, "material_output": True, "signals": [{"kind": "repeated_debugging", "count": 2, "confirmed": True}], "independent_occurrences": 2, "deterministic": False, "project_specific": True, "portable": False, "cross_project_occurrences": 0, "clear_benefit": ["error_reduction"], "error_prone": False, "existing_target": None, "settings": {}}
    return {**base, **changes}


class AssessReuseTests(unittest.TestCase):
    def test_scenario_matrix(self):
        scenarios = [
            ("ordinary_code_change", payload(signals=[{"kind": "code_change", "count": 1, "confirmed": True}], independent_occurrences=1), "skip"),
            ("repeated_debugging", payload(), "propose-project-skill"),
            ("uat_fixture", payload(signals=[{"kind": "uat", "count": 2, "confirmed": True}]), "propose-project-skill"),
            ("migration_repair", payload(signals=[{"kind": "migration_repair", "count": 2, "confirmed": True}], deterministic=True), "propose-script"),
            ("repeated_command", payload(signals=[{"kind": "repeated_command", "count": 2, "confirmed": True}], deterministic=True), "propose-script"),
            ("existing_skill", payload(existing_target="workflow-saver"), "optimize-existing"),
            ("portable_cross_project", payload(project_specific=False, portable=True, cross_project_occurrences=2), "propose-global-skill"),
            ("project_only_blocks_global", payload(project_specific=False, portable=True, cross_project_occurrences=2, settings={"project_only": True}), "skip"),
        ]
        for name, scenario, expected in scenarios:
            with self.subTest(name=name):
                self.assertEqual(assess(scenario)["decision"], expected)

    def test_incomplete_and_single_event_skip(self):
        self.assertEqual(assess(payload(completed=False))["decision"], "skip")
        self.assertEqual(assess(payload(independent_occurrences=1, deterministic=False))["decision"], "skip")

    def test_existing_target_wins(self):
        result = assess(payload(existing_target="uat-browser"))
        self.assertEqual(result["decision"], "optimize-existing")
        self.assertNotIn("task", result)
        self.assertNotIn("root", result)

    def test_deterministic_operation_proposes_script(self):
        result = assess(payload(signals=[{"kind": "repeated_command", "count": 2, "confirmed": True}], deterministic=True))
        self.assertEqual(result["decision"], "propose-script")

    def test_global_requires_cross_project_evidence(self):
        result = assess(payload(project_specific=False, portable=True, cross_project_occurrences=2))
        self.assertEqual(result["decision"], "propose-global-skill")
        self.assertEqual(assess(payload(project_specific=False, portable=True, cross_project_occurrences=2, settings={"project_only": True}))["decision"], "skip")

    def test_disabled_suggestions_skip(self):
        self.assertEqual(assess(payload(settings={"suggestions_enabled": False}))["decision"], "skip")

    def test_missing_supported_signal_skips(self):
        self.assertEqual(assess(payload(signals=[]))["decision"], "skip")

    def test_project_specific_work_proposes_project_skill(self):
        self.assertEqual(assess(payload())["decision"], "propose-project-skill")

    def test_free_text_and_paths_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate({**payload(), "task": "secret /private/customer.log"})

    def test_project_specific_portable_work_never_becomes_global(self):
        result = assess(payload(portable=True, cross_project_occurrences=2))
        self.assertEqual(result["decision"], "propose-project-skill")

    def test_inconsistent_or_boolean_counts_are_rejected(self):
        with self.assertRaises(ValueError):
            _validate(payload(independent_occurrences=3))
        with self.assertRaises(ValueError):
            _validate(payload(independent_occurrences=True))

    def test_non_skip_requires_benefit_and_single_event_requires_error_prone(self):
        self.assertEqual(assess(payload(clear_benefit=[]))["decision"], "skip")
        single = payload(signals=[{"kind": "migration_repair", "count": 1, "confirmed": True}], independent_occurrences=1, deterministic=True)
        self.assertEqual(assess(single)["decision"], "skip")
        self.assertEqual(assess({**single, "error_prone": True})["decision"], "propose-script")
