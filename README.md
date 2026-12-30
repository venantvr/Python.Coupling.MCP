# Coupling detector

An MCP server that tells the agent **whether an import breaks the architecture, before the file is written**.

The agent needs a settlement in Sales and writes `from payment.domain.settlement import Settlement`. It works, and the two contexts are now welded together. CI will refuse it in ten minutes. The agent would rather know now.

## Start

```bash
./setup.sh                  # installs the server, no Docker here
.venv/bin/python demo.py    # plays the agent, scene by scene
```

You need Python 3.11 or later. Nothing to stop: the server only runs while your agent uses it.

Then open this folder with Claude Code (`.mcp.json`) or VS Code (`.vscode/mcp.json`) and ask:

- *May I import this class from Payment into Sales?*
- *Which violations already exist in our repositories?*
- *Which layers may `application` depend on?*

Excerpt of `demo.py`:

```text
May I write this import in the infra of Sales?
  call     : check_snippet({'context': 'sales', 'layer': 'infra', 'code': 'from payment.domain.settlement import Settlement\n'})
  {
    "compliant": false,
    "violations": [
      {
        "line": 1,
        "import": "payment.domain.settlement.Settlement",
        "rule": "sales must not read the inside of payment",
        "hint": "go through payment.contracts and translate it in an adapter (ACL)"
      }
    ]
  }
  remember : Refused BEFORE the file is written: that is the whole point of a short loop.
```

## How it works

```mermaid
flowchart LR
  contract["contract.toml<br/>reviewed by the teams"] --> rules["rules.py<br/>reads the code, never runs it"]
  rules --> mcp["MCP server<br/>advice, at once"] --> agent["Agent"]
  rules --> ci["check_ci.py<br/>blocks the merge"]
```

| Tool | Use |
| --- | --- |
| `read_contract` | The architecture contract: contexts, layers and allowed imports. |
| `check_snippet` | Checks a Python snippet BEFORE it is written to context/layer. The code is parsed, never executed. |
| `check_repositories` | Violations already present in the repositories (all of them, or a single context). |

Everything is in [`mcp_coupling_ro.py`](mcp_coupling_ro.py). The data is fictional: a small online shop.

## Who guarantees read-only access?

There is nothing to write to. The server reads files and parses the code it receives with `ast`. It never executes it.

A sentence such as “you must not write” in a prompt guarantees nothing. And read only does not mean harmless, because whatever is read is sent to an LLM:

| Risk | Here | Answer |
| --- | --- | --- |
| Elevation of privilege | A snippet sent by the agent gets executed | The code is parsed, never imported or run |
| Denial of service | A huge snippet blocks the server | 50,000 characters at most |
| Tampering | The agent edits `contract.toml` to allow its own import | Protect this file with `CODEOWNERS` |

## The gate stays in CI

```bash
.venv/bin/python check_ci.py            # code 1: two deliberate violations in repos/
.venv/bin/python check_ci.py payment    # code 0
```

Both call `rules.py`. The agent can therefore never be told “fine” about something CI would later refuse.

The MCP server **advises**, and an agent may ignore advice. `check_ci.py` **blocks**: run it in the CI of every repository.

## Use it for real

Replace `contract.toml` with your contexts and layers, and `repos/` with clones of your repositories.

**Most of the time, you do not need it.** This is the borderline case of the family: if everything is in one repository, the agent can run `check_ci.py` by itself, and import-linter or ArchUnit already do the job. MCP becomes useful when one contract covers several repositories, or when the agent cannot run commands.

## Limits

- Python only.
- An import whose name is computed at run time stays invisible.
- Two contexts can also be coupled by a shared table or a copied model. No import shows it.

---

Same family: [EventCatalog](https://github.com/venantvr/Python.EventCatalog.MCP) · [ReadModel](https://github.com/venantvr/Python.ReadModel.MCP) · [ContextMap](https://github.com/venantvr/Python.ContextMap.MCP) · [Ownership](https://github.com/venantvr/Python.Ownership.MCP) · [Glossary](https://github.com/venantvr/Python.Glossary.MCP) · [ADR](https://github.com/venantvr/Python.ADR.MCP)

Teaching code. Not production-ready.
