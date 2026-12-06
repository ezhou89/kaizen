# Agent notes

## Code quality

- README skill descriptions must paraphrase each skill's `description` frontmatter.
- When the version changes, bump it in all three `plugin.json` files together (`plugins/kaizen/plugin.json`, `plugins/kaizen/.claude-plugin/plugin.json`, and `plugins/kaizen/.codex-plugin/plugin.json`).
- Skill text changes need a version bump or a CHANGELOG/README note.
- The README `Experimental vX.Y.Z` status line must match the three `plugin.json` versions, and skill names in `plugins/kaizen/README.md` must match the skill directories.
