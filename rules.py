"""The coupling rules, written once.

The MCP server (advice given to the agent) and check_ci.py (blocking gate) both call this file,
so the agent can never be told "fine" about something CI would later reject.
"""
import ast
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTRACT = tomllib.loads((HERE / "contract.toml").read_text(encoding="utf-8"))
CONTEXTS = CONTRACT["contexts"]
LAYERS = CONTRACT["layers"]


def imports(code: str, context: str, layer: str):
    """Yields (line, imported module) for every import, including relative ones and import_module("...")."""
    for node in ast.walk(ast.parse(code)):
        if isinstance(node, ast.Import):
            for name in node.names:
                yield node.lineno, name.name
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:  # from . / from .. : climb up from context.layer
                prefix = [context, layer][: max(0, 3 - node.level)]
                base = ".".join(prefix + ([base] if base else []))
            for name in node.names:
                yield node.lineno, f"{base}.{name.name}"
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            function = getattr(node.func, "attr", getattr(node.func, "id", ""))
            if function in ("import_module", "__import__") and isinstance(node.args[0].value, str):
                yield node.lineno, node.args[0].value


def check(code: str, context: str, layer: str) -> list[dict]:
    """Contract violations in a file located in context/layer."""
    violations = {}

    def report(line, module, rule, hint):
        violations.setdefault((line, rule), {"line": line, "import": module, "rule": rule, "hint": hint})

    for line, module in imports(code, context, layer):
        parts = module.split(".")
        target, target_layer = parts[0], parts[1] if len(parts) > 1 else ""
        if target in CONTEXTS and target != context:
            if target_layer != CONTRACT["public_door"]:
                report(line, module, f"{context} must not read the inside of {target}",
                       f"go through {target}.{CONTRACT['public_door']} and translate it in an adapter (ACL)")
            elif layer == "domain":
                report(line, module, "the domain knows nothing about other contexts",
                       "import this contract from infra/ or application/, not from domain/")
        elif target == context:
            if target_layer in LAYERS and target_layer != layer and target_layer not in LAYERS[layer]:
                report(line, module, f"layer {layer} must not depend on {target_layer}",
                       "declare an interface in domain/ and implement it in infra/")
        elif layer == "domain" and target in CONTRACT["forbidden_in_domain"]:
            report(line, module, f"the domain knows nothing about technology ({target})", "move this call to infra/")
    return list(violations.values())


def check_repos(context: str | None = None) -> list[dict]:
    """Violations in every repository, or in a single one."""
    found = []
    for name in [context] if context else CONTEXTS:
        for file in sorted((HERE / "repos" / name).rglob("*.py")):
            relative = file.relative_to(HERE / "repos" / name)
            if relative.parts[0] not in LAYERS:
                continue
            for violation in check(file.read_text(encoding="utf-8"), name, relative.parts[0]):
                found.append({"repo": name, "file": str(relative), **violation})
    return found
