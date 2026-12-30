"""The gate: exits with code 1 if a repository breaks the contract. Run it in the CI of every repository.

    .venv/bin/python check_ci.py            # every repository
    .venv/bin/python check_ci.py payment    # a single one
"""
import sys

from rules import CONTEXTS, check_repos

context = sys.argv[1] if len(sys.argv) > 1 else None
if context and context not in CONTEXTS:
    sys.exit(f"Unknown context: {context}. Known: {', '.join(CONTEXTS)}")

violations = check_repos(context)
for v in violations:
    print(f"REJECTED  {v['repo']}/{v['file']}:{v['line']}  {v['rule']}\n          -> {v['hint']}")
print(f"{len(violations)} violation(s)")
sys.exit(1 if violations else 0)
