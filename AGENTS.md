# Railway Track Planner

1. Read [project state](docs/project-state.md). Use [railway-git-scope](.agents/skills/railway-git-scope/SKILL.md) before editing, staging, opening or extending a pull request, merging, or syncing main. Check Git status, branch and revision.
2. Recover the named layout from its own tracked state and acceptance record. For a planning change, run `railway-plan recover` and read that layout's sources, rules, and decisions. Historical fixtures and previous chats never replace accepted layout data.
3. Pin the accepted hash, state the authorised scope, and fix every other element and interface. Keep stable IDs. Prefer the applicable skill under [.agents/skills](.agents/skills).
4. Produce a candidate in a separate output directory. Run the independent scope comparison and geometry checks. Generate paired drawings using one frame. Retain failed criteria with the proposal.
5. Run `./scripts/check.sh`. Review changed files. Work through a pull request. An owner decision tied to the exact candidate hash is required before changing the accepted pointer. Never self-approve or bypass protections.

Keep Maryport, Barrow, and examples independent. Keep nominal geometry separate from detailed track production. See [architecture](docs/architecture.md) for integration boundaries.
