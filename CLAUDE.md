# CLAUDE.md

Read [`AGENTS.md`](AGENTS.md) first for mandatory invariants (`D1`–`D12`), anti-hallucination verification rules, and contributor workflow.

Key references:
- Multi-collection taxonomy & scopes: [`docs/TAXONOMY.md`](docs/TAXONOMY.md)
- Schema reference: [`docs/SCHEMA_REFERENCE.md`](docs/SCHEMA_REFERENCE.md) (`schema/collection.schema.json`, `schema/entry.schema.json`)
- Research playbook by AI channel: [`docs/AI_RESEARCH_PLAYBOOK.md`](docs/AI_RESEARCH_PLAYBOOK.md)
- PR workflow: [`docs/PR_WORKFLOW.md`](docs/PR_WORKFLOW.md)
- Discovery roadmap: [`docs/ROADMAP.md`](docs/ROADMAP.md)

Run before opening a PR:
```bash
python3 scripts/validate.py
python3 scripts/verify_repo.py
```
