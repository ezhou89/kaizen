# Kaizen on PaperQA2 (Future-House/paper-qa)

A read-only worked example of the four Kaizen skills on a public project, run on December 5, 2026 (America/Los_Angeles). It is not a maintainer request, nothing was changed upstream, and nobody was contacted. Observed behavior and inference are labeled. **Grok (`xai/grok-4.3`) did produce a cited answer**, but only after leaving the documented CLI path for the README's no-agent library API.

## 1. Outcome (kaizen-establish-value)

A researcher installs PaperQA2, points it at two or three open-access papers, and gets one cited answer using Grok rather than the default OpenAI models. Success evidence is an answer with in-text citations to the supplied papers. Constraint: no OpenAI or Anthropic key. Public arXiv PDFs only.

## 2. Journey and evidence (kaizen-observe-flow)

Environment: Python 3.13.5, pip 25.1.1, isolated venv, `paper-qa 2026.8.12` (latest PyPI release `v2026.08.12`, published Aug 12, 2026), `litellm 1.84.1`. Default branch checked: `c692d0d` (Oct 26, 2026, 2 commits ahead of the release). Papers: arXiv 2409.13740 (PaperQA2), 1706.03762 (Attention), 2005.11401 (RAG). xAI model list (GET `/v1/models`, HTTP 200) included `grok-4.3`; no embedding model was listed, so the documented `sparse` embedding was used. Grok calls were counted by wrapping `litellm.acompletion`.

| Step | Observed |
| --- | --- |
| `pip install paper-qa` (README Quickstart) | Succeeded in 28.8 s, installed 2026.8.12. |
| Quickstart `pqa ask 'What is PaperQA2?'` with no LLM key | Exit 1 after 12.6 s, 2,423 lines, 63 tracebacks. The "set the `OPENAI_API_KEY`" hint is inside the traceback. |
| `pip install paper-qa>=5` (README Installation) in bash | Exit 0, created a file named `=5`, installed nothing pinned. |
| `pqa --llm xai/grok-4.3 --summary_llm xai/grok-4.3 --agent.agent_llm xai/grok-4.3 --embedding sparse ask 'What is PaperQA2 and how does it produce cited answers?'` | Config accepted, then failed. First, `attention.pdf` died on `ImportError: pillow is required to do image extraction. It can be installed via 'pip install pypdf[image]'`. After installing Pillow 13.0.0, the same command hit Semantic Scholar HTTP 429 while fetching metadata, skipped `rag.pdf`, and still called `gpt-4o-2024-11-20` (missing OpenAI credentials). Installed `Settings().parsing.enrichment_llm` stays `gpt-4o-2024-11-20` even when `--llm` is set to Grok. |
| `pqa` with the same Grok flags plus `--parsing.enrichment_llm xai/grok-4.3 --parsing.multimodal OFF --parsing.use_doc_details false --answer.evidence_k 4 --answer.answer_max_sources 3` | All three PDFs indexed (`Complete`, ~6 s), then the CLI crashed: `AttributeError: 'LiteLLMModel' object has no attribute 'get_router'` in `Settings.make_aviary_tool_selector` (release `settings.py`). Default-branch `main` already builds a `litellm.Router` directly (inferred from reading `main`; not run). |
| README "Manual (No Agent)" `Docs.aadd` + `Docs.aquery` with the same Grok/sparse settings | Succeeded in 34.0 s, **8** completions all on `xai/grok-4.3`. |

Answer excerpt (observed):

> PaperQA2 is a RAG-based agent system that decomposes retrieval and answer generation into multi-step tools for scientific literature synthesis. […] It produces cited answers by feeding top evidence summaries, which include injected metadata such as citations and DOIs, into an LLM prompt via the generate answer tool. […] (Skarlinski2024 pages 2-3, Skarlinski2024 pages 3-5, Skarlinski2024 pages 1-2).

References were all to Skarlinski et al., arXiv:2409.13740. The Attention and RAG PDFs were indexed but not cited. The numbers from LitQA2 in the answer were not independently checked.

## 3. Gaps (kaizen-investigate-gap)

| # | Gap | Where | Who | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Latest-release CLI `pqa ask` crashes after indexing | `make_aviary_tool_selector` in 2026.8.12 | Anyone using `pqa ask` with this lmi/litellm stack | Observed `AttributeError` on `'LiteLLMModel'`; `main` already differs | High for this release |
| 2 | `--llm` does not move `parsing.enrichment_llm` off OpenAI | CLI flags vs `Settings()` | Anyone avoiding OpenAI | Observed: enrichment stayed `gpt-4o-2024-11-20`; indexing called that model | High |
| 3 | Default install cannot parse some PDFs | `pip install paper-qa`; README never mentions Pillow | Users with image-bearing PDFs | Observed `ImportError` on `attention.pdf`; extra `paper-qa[image]` exists but is undocumented in the README | High |
| 4 | Unquoted `>=` in the install command | README L251 | Anyone copy-pasting in bash | Observed file `=5` | High |
| 5 | Quickstart never mentions an LLM key | README L76-82 vs L258 | New users | Observed no-key failure | High |
| 6 | README on `main` documents `gpt-6*` defaults; the release uses `gpt-4o-2024-11-20` | README L519-520 vs installed `Settings()` | PyPI users | Observed | High for this release |
| 7 | Metadata lookups can fail a 3-paper run | Semantic Scholar 429, despite README saying keys matter at 100+ papers | Users without S2/Crossref keys | Observed skip of `rag.pdf` | High |
| 8 | Top-level `await` in embedding snippets | README L687, L713 | Script users | Observed `SyntaxError` on an equivalent snippet | Medium |

## 4. Smallest fix and verification (kaizen-improve-verify; not applied)

- Ship a release with the `main` `ToolSelector` wiring (`litellm.Router` instead of `.get_router()`). Verify: `pqa ask` on 2026.8.12's extras, with a non-OpenAI `--llm`, exits 0 after indexing.
- When `--llm` is set, default `parsing.enrichment_llm` to the same model, or fail early if enrichment still points at a missing provider. Verify: `Settings(llm="xai/grok-4.3").parsing.enrichment_llm` is not an OpenAI id.
- Add Pillow (or `pypdf[image]`) to the default PDF extra, and mention it in the Quickstart. Verify: `attention.pdf` indexes after a fresh `pip install paper-qa`.
- Quote `pip install "paper-qa>=5"` and `pip install "paper-qa[local]"`; add a Quickstart line about setting a key. Verify: bash does not create `=5`, and a no-key run prints under ten lines.

## 5. Limitations

- Grok end to end worked only on the no-agent library path, with `sparse` embeddings, `use_doc_details=false`, multimodal off, `evidence_k=4`, and `answer_max_sources=3`. The documented CLI `pqa ask` path did not complete.
- Model: `xai/grok-4.3`. Eight Grok completions, no other LLM provider. Answer quality was not scored against a gold standard; only one question, three papers, one machine, one day (Dec 5, 2026 PT).
- Findings are about install-to-first-cited-answer, not retrieval benchmarks or maintainer practice.
- No adoption or usage claims; unmeasured. Not a request to the PaperQA maintainers.
