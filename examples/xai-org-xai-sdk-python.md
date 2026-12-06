# Kaizen on xai-sdk-python (xai-org/xai-sdk-python)

A read-only worked example of the four Kaizen skills on a public project, run on December 6, 2026 (America/Los_Angeles). It is not a maintainer request, nothing was changed upstream, and nobody was contacted. Observed behavior and inference are labeled. **The README path reached first success**: install, authenticate, chat, stream, and a tool call all worked. The gaps are small.

## 1. Outcome (kaizen-establish-value)

A developer installs the xAI Python SDK, authenticates with an API key, gets one Grok reply, then tries streaming and one tool call from the documented examples. Success evidence is a model reply from each, with no code changes beyond the README. Constraint: one valid key in `XAI_API_KEY`, never printed or written, and a budget of about six calls.

## 2. Journey and evidence (kaizen-observe-flow)

Environment: Python 3.13.5, isolated venv, `xai-sdk 1.21.0` (latest release `v1.21.0`, published Oct 23, 2026), `grpcio 1.86.0`. Default branch checked: `884ba42` (Oct 30, 2026). README snippets were cut verbatim from the README (L84-100 and L137-152) with stdin piped to answer their `input()` loops. Calls were counted by hand.

| Step | Observed |
| --- | --- |
| `pip install xai-sdk` (README L30-38) | Succeeded in 5.1 s. `xai_sdk.__version__` printed `1.21.0`, matching the README's Versioning section. |
| `Client()` with no `XAI_API_KEY` | `ValueError: Trying to read the xAI API key from the XAI_API_KEY environment variable but it doesn't exist.` Clear and names the variable. |
| README multi-turn chat snippet, `grok-4.6` (call 1) | Reply received, 14.5 s wall time including interpreter start. |
| README streaming snippet, `chat.stream()` (call 2) | Streamed "1 2 3 4 5", 4.1 s. |
| `examples/sync/function_calling.py` after `pip install xai-sdk` | `ModuleNotFoundError: No module named 'absl'` at line 4. |
| Same example after `pip install absl-py` (calls 3-4) | Model called `get_weather`, then answered "The weather in Paris is sunny at 20°C." Two samples. |
| `client.auth.get_api_key_info()` (call 5; booleans only printed) | `api_key_blocked`, `team_blocked`, `disabled` all `False`. |
| Placeholder key `not-a-real-key-placeholder` (call 6, rejected) | `StatusCode.INVALID_ARGUMENT`: "Incorrect API key provided. You can obtain an API key from https://console.x.ai." |

Also observed: `pip list` shows no `absl-py` after install; `absl-py>=2.2.2` is in the repo's `[dependency-groups] dev` only. The `examples/` folder has no README.

## 3. Gaps (kaizen-investigate-gap)

| # | Gap | Where | Who | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Documented examples fail on a fresh install | README L262-277 links to `examples/sync/*.py`; `function_calling.py` imports `absl` | Anyone running an example after `pip install xai-sdk` | Observed `ModuleNotFoundError`; `absl-py` only in the dev group | High |
| 2 | README error table says an invalid key gives `UNAUTHENTICATED` | README Error Codes, L538 ("missing, invalid, or expired") vs L534 | Anyone handling auth errors by status code | Observed `INVALID_ARGUMENT` for a placeholder key | Medium: the placeholder was not shaped like a real key, so a well-formed wrong key may differ (not run) |
| 3 | README says per-method timeouts are impossible | README L391 | Readers tuning timeouts | `video.generate(...)` exposes `timeout` (observed in the signature, not run); likely a polling timeout rather than an RPC deadline (inferred) | Low |
| 4 | README chat snippets are interactive `while True: input()` loops | README L84-100, L137-152 | CI or scripted users | Needed piped stdin to run unattended | Low |

## 4. Smallest fix and verification (kaizen-improve-verify; not applied)

- Add one README line before the examples links: "The examples need `pip install absl-py`" (or inline the `absl` use). Verify: in a fresh venv, `pip install xai-sdk absl-py && python examples/sync/function_calling.py` starts, and `pip install xai-sdk` alone matches the documented line.
- In the error table, note that a malformed key can return `INVALID_ARGUMENT`, or confirm `UNAUTHENTICATED` for a well-formed wrong key. Verify with one rejected call per case.
- Reword L391 to say "timeouts on `video.generate` are polling timeouts" if that is accurate. Verify against the `video` module source.
- Optional: add a one-shot `chat.sample()` snippet next to the loops. Verify: it runs with no stdin.

## 5. Limitations

- Six SDK calls, one machine, one key, one day (Dec 6, 2026 PT). Models used: `grok-4.6` (calls 1-2) and `grok-4.20-non-reasoning` (calls 3-4, the example's default); not tested: async client, images, video, structured output, server-side tools, retries.
- The 14.5 s first reply is one sample, wall clock, with no cause established.
- Findings are about install-to-first-success, not API quality, pricing, or maintainer practice. The key was referenced by name only and does not appear in this file.
- No adoption or usage claims; unmeasured. Not a request to the SDK maintainers.
