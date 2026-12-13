---
name: railway-layout-context
description: Recover the active Railway Track Planner layout, accepted revision and owner decisions after a new session, compaction, handoff or unfamiliar checkout.
---

# Recover layout context

1. Read the applicable `AGENTS.md` and identify the named layout and revision in the request. Check Git branch, exact HEAD, remotes and dirty paths.
2. Resolve the accepted revision from that layout's authoritative record. Read the layout constraints, decision entries and known limits that apply to the request.
3. Verify the source path and content hash. Resolve a candidate against its input revision and accepted lineage.
4. Recover exact IDs, units, owner decisions, failed checks and permitted change boundaries. Treat summaries, screenshots and historical candidates as navigation or evidence.
5. Report conflicts and missing source records. Keep layouts independent and leave unverified assumptions provisional.
