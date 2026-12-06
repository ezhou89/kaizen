# Kaizen on PaperQA2 (Future-House/paper-qa)

A read-only worked example of the four Kaizen skills on a public project, run in December 2026. It is not a maintainer request, nothing was changed upstream, and nobody was contacted. Observed behavior and inference are labeled. **The Grok run did not complete: the supplied xAI credential was rejected, so no cited answer was produced.**

## 1. Outcome (kaizen-establish-value)

A researcher installs PaperQA2, points it at two or three open-access papers, and gets one cited answer, on a non-default LLM (Grok). Success evidence would be an answer with in-text citations to the supplied papers. Constraint: no OpenAI or Anthropic key. Unknown: whether xAI works end to end (see gap 5).

## 2. Journey and evidence (kaizen-observe-flow)

Environment: Python 3.13.5, pip 25.1.1, isolated venv, `paper-qa 2026.8.12` (latest release `v2026.08.12`, published Aug 12, 2026), `litellm 1.84.1`, `fhlmi 1.11.1`, `fhaviary 0.37.0`. Default branch checked: `c692d0d` (Oct 26, 2026, 2 commits ahead of the release). Papers: arXiv 2409.13740, 1706.03762, 2005.11401.

| Step | Observed |
| --- | --- |
| `pip install paper-qa` (README Quickstart) | Succeeded in 28.8 s. |
| Quickstart `pqa ask 'What is PaperQA2?'` with no LLM key | Exit 1 after 12.6 s, 2,423 lines of output, 63 tracebacks. The actionable text ("set the `OPENAI_API_KEY`…") is inside the traceback chain. |
| `pip install paper-qa>=5` (README Installation) run in bash | Exit 0, but created a file named `=5` containing the pip output. Nothing was pinned. |
| `pqa --llm xai/grok-4.3 --summary_llm xai/grok-4.3 --agent.agent_llm xai/grok-4.3 --embedding sparse ask …` | Config accepted. Reached `https://api.x.ai/v1/chat/completions` after 7.9 s, then HTTP 400 `Incorrect API key provided`. Exit 1, 1,712 lines. |
| `GET https://api.x.ai/v1/models` with the same credential | HTTP 400, same message. This indicates the credential is invalid, not a PaperQA2 fault. |

xAI's docs list text models (e.g. `grok-4.3`, `grok-4.7`) and no embedding model, so `sparse` (documented keyword embedding) was the no-key choice. `xai/` is LiteLLM's provider prefix (inference from the accepted config and the xAI endpoint contact).

## 3. Gaps (kaizen-investigate-gap)

| # | Gap | Where | Who | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Unquoted `>=` in an install command silently creates a file and installs nothing pinned | README L251 | Anyone copy-pasting in bash | Observed: file `=5` created | High |
| 2 | Quickstart never mentions an LLM key; it first appears at L258 | README L76-82 vs L244-260 | New users | Observed: Quickstart failed with no key | High |
| 3 | Default-branch README documents `gpt-6*` defaults; the release uses `gpt-4o-2024-11-20` | README L519-520, L981-983, L1034 vs installed `Settings()` | Users who install from PyPI | Observed: installed `Settings().llm` is `gpt-4o-2024-11-20` | High for this release; may change at the next release |
| 4 | Missing-key failure is a multi-thousand-line traceback | `pqa ask` | New users | Observed: 2,423 lines, exit 1 | High |
| 5 | No xAI/Grok example; the only non-OpenAI examples are Anthropic, Gemini, local | README L542-580 | Grok users | Observed: config reaches xAI; end to end **not verified** | Medium |
| 6 | Embedding snippets use top-level `await`, which fails as a plain script | README L687, L713 | Script users | Observed on an equivalent snippet: `SyntaxError: 'await' outside function` | Medium (equivalent snippet, not their exact file) |

Inferred, not observed: `pip install paper-qa[local]` (README L544, L726) needs quoting in zsh. zsh was not available here.

## 4. Smallest fix and verification (kaizen-improve-verify; not applied)

- Quote both commands: `pip install "paper-qa>=5"` and `pip install "paper-qa[local]"`. Verify: run in an empty directory; no `=5` file appears. Rule: shellcheck on README `sh` blocks in CI.
- Add one Quickstart line: set a key first or see "Choosing Model". Verify: a new user following only the Quickstart succeeds or sees that line.
- Gate README defaults on release: either generate the Settings table from `Settings()` or add a CI test that README defaults equal `Settings()` defaults. Verify: the test fails on the current drift.
- Catch missing credentials at `pqa ask` start and print one line. Verify: the no-key run prints under ten lines and exits non-zero.
- Add a short Grok/xAI snippet with `--embedding sparse`. Verify: a valid key returns a cited answer in a fresh venv.

## 5. Limitations

- Grok end to end was **not** achieved. The one provided credential was rejected by xAI. No cited answer exists, and answer quality is untested.
- Model intended: `xai/grok-4.3`. No Grok completion succeeded. No other key was used.
- Single run per command, one machine, one day (Dec 5, 2026 PT), three papers.
- Findings are about install-to-first-answer only, not retrieval accuracy, security, or maintainer practice.
- No adoption or usage claims; unmeasured. To re-run with a valid key, use the command in section 2 with `XAI_API_KEY` set.
