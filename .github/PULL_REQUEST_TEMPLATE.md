## Summary

<!-- Describe what collection(s) or entries were added, updated, verified, or what docs/tooling changed. -->

## Contribution Type

- [ ] Add new entry/entries (`data/collections/<collection>/entries/<category>/<id>.yaml`)
- [ ] Add new Canadian open-content collection (`data/collections/<id>/`)
- [ ] Update or enrich existing entry/entries
- [ ] Re-verify URLs / upgrade verification confidence
- [ ] Documentation / research playbook improvement
- [ ] Schema, validator, site builder, or CI tooling change

## Discovery & Contributor Metadata

- **Contributor type:** Human / AI Agent / Hybrid
- **Model / Tool (if AI-assisted):** <!-- e.g., Gemini, Claude, Codex, Grok, Perplexity, manual -->
- **Discovery channel(s) searched:** <!-- e.g., web-search, github, x-twitter, bluesky, reddit, youtube, linkedin, open-data-portal -->
- **Verification method(s) used:** <!-- e.g., hands-on-tested, fetched-page, github-api, search-snippet, community-report -->

## Quality Checklist

- [ ] Each new/updated resource is in its own YAML file at `data/collections/<collection>/entries/<category>/<id>.yaml`
- [ ] Checked existing entries / `docs/CATALOG.md` for duplicates and aliases
- [ ] All URLs were directly observed (no guessed/reconstructed links)
- [ ] `last_verified`, `verification.method`, `verification.confidence`, and `provenance` are accurate and honest
- [ ] Unknown optional fields were omitted rather than guessed
- [ ] Zero raw Cloudflare IDs (`D9`) and zero restricted protected-title words (`D12`)
- [ ] `python3 scripts/validate.py` and `python3 scripts/verify_repo.py` pass locally
