"""Role-matrix regression harness. Generates every (route x role) case from the declared policy and
checks the live answer. Read-only against the app: it only sends requests and compares."""
from app import ROLES


def expected(route_perm, role):
    return 200 if route_perm in ROLES[role] else 403


def run_matrix(app, declared):
    """declared: route -> required permission (the source of truth reviewed by a human)."""
    results, violations = [], []
    for route in sorted(set(app.routes) | set(declared)):
        for role in ROLES:
            exp = expected(declared[route], role) if route in declared else 403
            got = app.handle(route, role, "p1", "p1")
            row = {"route": route, "role": role or "no_role", "expected": exp, "got": got}
            results.append(row)
            if got != exp:
                violations.append(row)
    cross = [app.handle(r, None, "p1", "p2") for r in app.routes]
    return {"cases": len(results), "violations": violations, "cross_project_non_404": sum(c != 404 for c in cross)}


def audit_window(log, declared, start, end):
    """Read-only review list: actions by restricted-role keys inside the incident window that the role does not allow."""
    out = []
    for e in log:
        if start <= e["t"] < end and e["role"] is not None and e["status"] == 200:
            if declared[e["route"]] not in ROLES[e["role"]]:
                out.append(e)
    return out
