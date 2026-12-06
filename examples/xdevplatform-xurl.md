# Kaizen on xurl (xdevplatform/xurl)

A read-only worked example of the four Kaizen skills on a public project, run on December 6, 2026 (America/Los_Angeles). Nothing was changed upstream and nobody was contacted. Observed behavior and inference are labeled. **The run stopped at authentication, by design:** no X API credentials were used, no X account was logged in to, and no authenticated request was made. Installation and the unauthenticated surface were fully exercised.

## 1. Outcome (kaizen-establish-value)

A developer installs xurl and gets as far as a first authenticated call to the X API. Success evidence would be `xurl /2/users/me` returning a user. That needs an X developer app, so it is out of reach here. The reachable outcome: install, find the right commands, and get clear errors until credentials exist.

## 2. Journey and evidence (kaizen-observe-flow)

Environment: Linux x86_64, `HOME` redirected to a scratch directory so nothing touched a real `~/.xurl`, `xurl 1.3.4` (latest release `v1.3.4`, published Sep 29, 2026). Default branch checked: `dde1388` (Dec 2, 2026). `install.sh` was read before it was run. Placeholder values `PLACEHOLDER_ID` and `PLACEHOLDER_SECRET` were the only "credentials".

| Step | Observed |
| --- | --- |
| README "Shell script" install (`install.sh`) | Finished in 0.6 s, binary in `$HOME/.local/bin`. It printed "Installation complete! You can now run 'xurl' from anywhere" and, in the next line, that the directory "is not in your PATH". |
| `xurl version` and `xurl --version` | Both print `xurl 1.3.4`. |
| `go install github.com/xdevplatform/xurl@latest` (README "Go") | Succeeded in 12.4 s. `xurl version` prints `xurl v1.3.4` (note the `v`). `xurl chat --help` works in both builds. |
| `xurl --help` | Grouped command list with a quick start. |
| `xurl auth status` on a fresh home | "No apps registered. Use 'xurl auth apps add' to register one." |
| `xurl /2/users/me`, `xurl whoami`, `xurl post hello`, `xurl chat keys status` (no credentials) | Exit 1: `Auth Error: NoAuthMethod (cause: no authentication method available)`. Consistent, but none says which command to run next. `xurl token` does: "Run: xurl auth oauth2". |
| `xurl auth apps add my-app --client-id PLACEHOLDER_ID --client-secret PLACEHOLDER_SECRET` | "App "my-app" registered!". `auth.yml` created with mode 600. `auth status` also lists an app named `default` with "(no credentials)" that was never registered by hand. |
| `xurl auth oauth2 --app my-app --headless` (stdin empty) | Printed an authorization URL with `client_id=PLACEHOLDER_ID` and a 24-scope list including `tweet.write`, `follows.write`, `dm.write`, then `failed to read pasted code: EOF`. **Stopped here.** |
| `xurl auth oauth2 --app does-not-exist --headless` | Same URL with `client_id=` empty. No "unknown app" error. |
| `xurl auth oauth2 --app my-app` (default, browser flow) with an app that has no registered credentials | No output at all for the 20 s observed; exit 124 under `timeout`. While it ran, `127.0.0.1:8080` and `[::1]:8080` were listening. |

## 3. Gaps (kaizen-investigate-gap)

| # | Gap | Where | Who | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | `auth oauth2` does not validate the app before starting a login | Browser flow and `--headless` | New users and scripts, especially on machines with no browser | Observed silent listener on 8080 with no URL printed; observed an empty `client_id=` URL for an unknown app | High |
| 2 | OAuth scopes are fixed and broad, with no flag to narrow them | `auth oauth2 --help` lists only `--headless` | Users who only want read access | Observed a 24-scope URL including write and DM scopes; whether X would grant fewer scopes was not tested | High that no flag exists; the risk is inference |
| 3 | `install.sh` does not verify the release checksum, though a checksums file is published | `install.sh`, release `xurl_1.3.4_checksums.txt` | Anyone using the README one-liner | Observed by reading the script (no checksum step); the install itself worked | High |
| 4 | Install message contradicts itself | `install.sh` | New users | Observed "run 'xurl' from anywhere" then "not in your PATH" | High, minor |
| 5 | A failed no-credentials call hides the fix | `NoAuthMethod` errors | New users | Observed four commands with no next step | Medium |
| 6 | README order | The "▸ = default app" legend at L203 sits after the "Enrollment Troubleshooting" section, away from the status example at L183-197 | README readers | Observed in the README text | Medium, minor |

## 4. Smallest fix and verification (kaizen-improve-verify; not applied)

- Fail fast in `auth oauth2` when the chosen app is missing or has no client ID, before opening a listener or printing a URL. Verify: with an empty home, `xurl auth oauth2 --app nope` exits 1 in under a second with a message naming `xurl auth apps add`; with a registered app it behaves as before.
- Have `NoAuthMethod` append "Run: xurl auth oauth2" like `xurl token` does. Verify: all four commands above print the hint.
- Verify the SHA-256 in `install.sh` against the published checksums file; change the PATH message so it does not claim success from anywhere. Verify: a corrupted tarball aborts the install.
- Optionally add `--scopes`. Verify: the printed URL carries only those scopes.
- Move the README legend next to the status example.

## 5. Limitations

- **Stopped at authentication.** No token was ever issued, so the request paths, posting, media upload, MCP bridge (`xurl mcp`), webhook, and XChat flows were not run. Claims about them are not made.
- One machine, one day (Dec 6, 2026 PT), a redirected `HOME`. The silent wait was observed for 20 s only, and this machine has no browser, so a desktop user's experience is inferred.
- Findings are about install-to-auth, not API behavior or maintainer practice. Placeholder values only; nothing secret exists in this file.
- No adoption or usage claims; unmeasured. Not a request to the xurl maintainers.
