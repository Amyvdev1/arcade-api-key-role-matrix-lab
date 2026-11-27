import unittest
from app import App, ROUTES
from harness import run_matrix, audit_window

DECLARED = {r: p for r, (p, _) in ROUTES.items()}


class RoleMatrix(unittest.TestCase):
    def test_negative_fully_enforced_app_has_zero_violations(self):
        self.assertEqual(run_matrix(App(), DECLARED)["violations"], [])

    def test_missing_middleware_is_caught_per_role(self):
        reg = dict(ROUTES); reg["POST /v1/keys"] = ("keys:manage", False)
        v = run_matrix(App(reg), DECLARED)["violations"]
        self.assertEqual(sorted(x["role"] for x in v), ["platform_manager", "tool_executor"])

    def test_undeclared_route_must_fail_closed(self):
        reg = dict(ROUTES); reg["POST /v1/new"] = ("project:configure", False)
        self.assertTrue(any(x["route"] == "POST /v1/new" for x in run_matrix(App(reg), DECLARED)["violations"]))

    def test_deny_by_default_closes_unenforced_routes(self):
        reg = dict(ROUTES)
        reg["PATCH /v1/project/settings"] = ("project:configure", False); reg["POST /v1/keys"] = ("keys:manage", False)
        self.assertGreater(len(run_matrix(App(reg), DECLARED)["violations"]), 0)
        self.assertEqual(run_matrix(App(reg, deny_by_default=True), DECLARED)["violations"], [])

    def test_cross_project_isolation_holds(self):
        self.assertEqual(run_matrix(App(), DECLARED)["cross_project_non_404"], 0)


class WindowAudit(unittest.TestCase):
    def test_negative_unrestricted_key_and_allowed_actions_not_flagged(self):
        log = [{"t": 1, "route": "POST /v1/keys", "role": None, "status": 200, "key": "a"},
               {"t": 1, "route": "POST /v1/tools/execute", "role": "tool_executor", "status": 200, "key": "b"}]
        self.assertEqual(audit_window(log, DECLARED, 0, 2), [])

    def test_restricted_key_overreach_in_window_flagged(self):
        log = [{"t": 1, "route": "POST /v1/keys", "role": "tool_executor", "status": 200, "key": "b"}]
        self.assertEqual(len(audit_window(log, DECLARED, 0, 2)), 1)


if __name__ == "__main__":
    unittest.main()
