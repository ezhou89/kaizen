# Kaizen

**Passing tests is not the same as delivering useful software.**

Kaizen is a lightweight, experimental plugin inspired by continuous-improvement ideas from the Toyota Production System for improving software and agent workflows. It asks what the user is trying to accomplish, where the real flow falls short, what causes the gap, and whether a proportionate change actually helps.

## Four skills

| Skill | Use it when |
| --- | --- |
| `kaizen-establish-value` | The intended outcome is missing, conflicting, or drifting. |
| `kaizen-observe-flow` | The actual journey is clunky or incomplete, even if tests pass. |
| `kaizen-investigate-gap` | A failure needs evidence-backed diagnosis before intervention. |
| `kaizen-improve-verify` | A change needs success criteria, guardrails, and verification. |

Use one or several. A spelling correction should remain a spelling correction. An audit starts read-only unless changes are authorized. Diagnosis does not grant permission to edit or deploy.

Kaizen actively considers removing unnecessary code, tests, instructions, and steps. It also asks what protection would be lost: rare security, accessibility, reliability, and integrity failures still matter. It reviews relevant README and agent instruction files (such as AGENTS.md or CLAUDE.md) without silently overriding valid constraints.

## Install with Claude Code

```sh
claude plugin marketplace add ezhou89/kaizen
claude plugin install kaizen@kaizen
```

Or, inside Claude Code: `/plugin install kaizen --marketplace ezhou89/kaizen`. Start a new session afterwards. The skills appear as `/kaizen:kaizen-establish-value`, `/kaizen:kaizen-observe-flow`, `/kaizen:kaizen-investigate-gap`, and `/kaizen:kaizen-improve-verify`, and Claude may also invoke them when a description matches. To try a local clone without installing, run `claude --plugin-dir ./plugins/kaizen`.

## Install with Codex

Prerequisite: a Codex version with `codex plugin` commands. Download or clone this repository, then run from its root:

```sh
codex plugin marketplace add "$(pwd)"
codex plugin add kaizen@kaizen-local
codex plugin list
```

Keep the directory in place: this is a local marketplace source. Repeat installation on each computer where needed. This does not automatically synchronize installations or publish the plugin to a public directory. Existing installations using `kaizen-local` should inspect their current source before adding a different copy.

To use it, ask your agent to use the relevant named skill, for example:

> Use Kaizen to review why this green test suite misses a frustrating onboarding journey. Keep the review read-only.

> Use kaizen-improve-verify to assess whether removing this step would improve the workflow without losing safeguards.

The package has no service, hooks, or credentials. The only script is the CI consistency check (`scripts/check_consistency.py`). The agent still uses its own tools and permissions. Installation is not proof that every host automatically invokes these skills. Codex CLI installation and discovery have been tested. For Claude Code, the plugin and marketplace manifests pass `claude plugin validate`. The author reports the Claude Code install works; it has not been re-run for v0.2.1. Desktop UI invocation and other agent hosts have not been established by this project.

## Grok Bot

**Grok Bot.** The four `SKILL.md` files use standard `name` + `description` frontmatter, the same format Grok Bot skills use. Works in Grok Bot as user skills (copy the four `SKILL.md` folders into the skill library); loading verified Dec 5, 2026; usage unmeasured.

## Status and evidence

**Experimental v0.2.1.** Skill formatting and isolated CLI installation were checked. Independent model reviews and simulated tasks informed revisions. v0.2.0 added Claude Code packaging and small host-neutral wording changes: naming CLAUDE.md alongside AGENTS.md, preferring to run a journey directly when a browser, simulator, or CLI is available, and asking for a brief report. These changes have not been re-reviewed with the process described below. Skill wording was revised after v0.2.0 (commit 387c735); those revisions were not re-reviewed. v0.2.1 updates the README so the improve-verify row matches the skill, notes those unreviewed revisions, and documents Grok Bot skill format with unmeasured invocation and outcomes. These exercises do not demonstrate improved real-user outcomes or superiority to a competent agent without Kaizen; baseline agents handled some scenarios well without it.

[Kaizen reviewing itself](examples/self-review.md) describes a small, real design-review loop, including its limitations. A read-only [worked example on PaperQA2](examples/future-house-paper-qa.md) records a cited Grok answer and the friction on the documented CLI path. A read-only [worked example on the xAI Python SDK](examples/xai-org-xai-sdk-python.md) records a first Grok chat, stream, and tool call from the README and the small gaps found. A read-only [worked example on Scanpy](examples/scverse-scanpy.md) records an install-to-first-run of the PBMC3k tutorial and the extras the docs leave out. A read-only [worked example on xurl](examples/xdevplatform-xurl.md) records install and the unauthenticated surface of the X API CLI, and stops honestly at auth. The next useful evidence is whether people complete real tasks more effectively, not whether the project accumulates more rules or tests.

Created by [Eugene Zhou (@ezhou89)](https://github.com/ezhou89). See [contributing](CONTRIBUTING.md) for useful reports. Licensed under the [MIT License](LICENSE).
