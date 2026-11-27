import json, random
from app import App, ROUTES
from harness import run_matrix, audit_window

declared = {r: p for r, (p, _) in ROUTES.items()}
res = {}
res["baseline_all_enforced"] = run_matrix(App(), declared)
regressed = dict(ROUTES); regressed["PATCH /v1/project/settings"] = ("project:configure", False); regressed["POST /v1/keys"] = ("keys:manage", False)
r = run_matrix(App(regressed), declared); res["regression_two_routes_unenforced"] = {**r, "violations": len(r["violations"]), "violating_cases": r["violations"]}
r2 = run_matrix(App(regressed, deny_by_default=True), declared); res["regression_with_deny_by_default"] = {**r2, "violations": len(r2["violations"])}
undeclared = dict(ROUTES); undeclared["POST /v1/project/webhooks"] = ("project:configure", False)
r3 = run_matrix(App(undeclared), declared); res["new_route_not_in_policy"] = {**r3, "violations": len(r3["violations"]), "violating_cases": r3["violations"]}
# Incident-window review list over a synthetic 48h access log.
rng = random.Random(1115); bad, good = App(regressed), App(); log = []
for i in range(5000):
    route = rng.choice(list(ROUTES)); role = rng.choice(["tool_executor", "platform_manager", None])
    t = rng.uniform(0, 72); app = bad if 10.0 <= t < 58.0 else good   # regression live only inside the window
    log.append({"t": t, "route": route, "role": role, "key": f"k{rng.randint(1,40)}", "status": app.handle(route, role, "p1", "p1")})
flag = audit_window(log, declared, 10.0, 58.0)
res["incident_window_review"] = {"log_events": 5000, "flagged_for_review": len(flag), "distinct_keys": len({e["key"] for e in flag}),
                                 "flagged_outside_window": len(audit_window(log, declared, 0, 10)) + len(audit_window(log, declared, 58, 72))}
json.dump(res, open("results/measurements.json", "w"), indent=2)
print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != "violating_cases"}) for k, v in res.items()}, indent=2))
