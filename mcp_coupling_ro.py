from typing import Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from rules import CONTRACT, check, check_repos

mcp = MCPServer("store-coupling-ro", instructions=(
    "Before writing an import between two contexts, call check_snippet. "
    "These answers are advice: only CI (check_ci.py) allows a merge."))

Context = Literal["sales", "payment", "shipping"]
Layer = Literal["domain", "contracts", "application", "infra"]


@mcp.tool()
def read_contract() -> dict:
    """The architecture contract: contexts, layers and allowed imports."""
    return CONTRACT


@mcp.tool()
def check_snippet(context: Context, layer: Layer, code: str) -> dict:
    """Checks a Python snippet BEFORE it is written to context/layer. The code is parsed, never executed."""
    if len(code) > 50_000:
        raise ToolError("Snippet too long (50,000 characters at most).")
    try:
        violations = check(code, context, layer)
    except (SyntaxError, ValueError) as error:
        raise ToolError(f"Unreadable snippet: {error}") from None
    return {"compliant": not violations, "violations": violations}


@mcp.tool()
def check_repositories(context: Context | None = None) -> dict:
    """Violations already present in the repositories (all of them, or a single context)."""
    violations = check_repos(context)
    return {"compliant": not violations, "violations": violations}


if __name__ == "__main__":
    mcp.run()
