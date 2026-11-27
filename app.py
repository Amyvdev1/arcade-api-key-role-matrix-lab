"""A miniature project-scoped API with role-restricted API keys, modelled on the failure in Arcade's
public incident 'API key roles not enforced on some project routes' (status.arcade.dev, Nov 2026).
Not Arcade code. Route names and roles here are illustrative; the two role names come from the incident text."""

ROLES = {"tool_executor": {"tools:execute"},
         "platform_manager": {"tools:execute", "project:read", "project:configure"},
         None: {"tools:execute", "project:read", "project:configure", "keys:manage"}}   # key without a role = full project access

# route -> (method, required permission). 'enforced' simulates whether the role middleware is attached.
ROUTES = {
    "POST /v1/tools/execute":        ("tools:execute", True),
    "GET /v1/project":               ("project:read", True),
    "PATCH /v1/project/settings":    ("project:configure", True),
    "POST /v1/project/secrets":      ("project:configure", True),
    "POST /v1/keys":                 ("keys:manage", True),
    "DELETE /v1/keys/{id}":          ("keys:manage", True),
}


class App:
    def __init__(self, routes=None, deny_by_default=False):
        self.routes = dict(routes or ROUTES); self.deny_by_default = deny_by_default

    def handle(self, route, key_role, key_project, target_project):
        if key_project != target_project:
            return 404                                   # cross-project isolation (held during the incident)
        spec = self.routes.get(route)
        if spec is None:
            return 404
        perm, enforced = spec
        if not enforced and not self.deny_by_default:
            return 200                                   # middleware missing: any project key passes
        return 200 if perm in ROLES[key_role] else 403
