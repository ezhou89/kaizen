# Kaizen on Scanpy (scverse/scanpy)

A read-only worked example of the four Kaizen skills on a public open-source project with public data only, run on December 6, 2026 (America/Los_Angeles). It is not a maintainer request, nothing was changed upstream, and nobody was contacted. Observed behavior and inference are labeled. **First success was reached on the PBMC3k tutorial after one extra install; the current official tutorial could not be completed from this machine** because its data host refused the download.

## 1. Outcome (kaizen-establish-value)

A bioinformatician installs Scanpy and reproduces the documented preprocessing, clustering, and UMAP on public data, with no credentials. Success evidence is a finished run of the tutorial: QC, normalization, highly variable genes, PCA, neighbors, Leiden clusters, UMAP, and marker genes. The task named PBMC3k. The current "Preprocessing and clustering" tutorial uses a different dataset, so both were followed.

## 2. Journey and evidence (kaizen-observe-flow)

Environment: Python 3.13.5, isolated venv, `scanpy 1.13.0` (latest release, published Nov 13, 2026; PyPI `Requires-Python >=3.13`), `anndata 0.14.0`, `pooch 1.9.0`. Default branch checked: `7e77f17` (Dec 4, 2026). Tutorial notebooks were taken from `docs/tutorials/basics/` on `main` and their code cells run verbatim in order by a small script, with a non-interactive plotting backend. Figures were rendered but not visually inspected.

| Step | Observed |
| --- | --- |
| `pip install 'scanpy[leiden]'` (docs/installation.md) | Succeeded in 28.2 s. The README has no install section; the install page does. |
| Current tutorial ("Preprocessing and clustering", NeurIPS 2021 bone marrow), cell 1 | `FutureWarning: The method set_figure_params is deprecated … Use scanpy.set_figure_params`. The tutorial's own `sc.settings.set_figure_params` call triggers it. |
| Same tutorial, cell 2: `pooch` + `load_registry_from_doi()` for figshare DOI 22716739 | Failed in 1.5 s with `requests.exceptions.JSONDecodeError: Expecting value`. Cause: `GET api.figshare.com/v2/articles?doi=…` returned HTTP 403 (HTML) on two attempts here; `ndownloader.figshare.com` also returned 403. `GET …/articles/22716739/versions/1` returned 200 JSON. |
| PBMC3k tutorial ("3k PBMCs (legacy workflow)"), 10x download | `pbmc3k_filtered_gene_bc_matrices.tar.gz` (7.6 MB) downloaded; 2,700 cells read. |
| PBMC3k cell 17: `highly_variable_genes(..., flavor="seurat_v3")` | `ModuleNotFoundError: No module named 'skmisc'` ("Please install `scikit-misc` and try again"). |
| `pip install 'scanpy[leiden,skmisc]'` (extra named in the function docstring) and rerun | All 51 code cells passed in 69.4 s including first-use numba compilation. Result: 2,638 cells × 13,714 genes, 8 Leiden clusters (sizes 1,179 / 478 / 342 / 281 / 160 / 154 / 31 / 13). |
| `sc.datasets.pbmc3k()` | Returned 2,700 × 32,738 in 0.4 s from `exampledata.scverse.org`. |
| `sc.pp.scrublet(...)` (the call in the current tutorial, cell 9) on PBMC3k | `ValueError: … scrublet requires scikit-image. Please install scanpy[scrublet]`. |

Also observed: the PBMC3k tutorial emitted its own deprecation warnings (`inplace`, `layer`, `Import from scanpy.io`, `rename_categories`, matplotlib `vert`). `docs/installation.md` says nothing about a Python version.

## 3. Gaps (kaizen-investigate-gap)

| # | Gap | Where | Who | Evidence | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Install page names only `[leiden]`, yet tutorials need `[skmisc]` and `[scrublet]` | `docs/installation.md` vs both tutorials | New users following the docs, then a tutorial | Observed `ModuleNotFoundError` (skmisc) and `ValueError` (scrublet); both extras exist in package metadata | High |
| 2 | Current tutorial depends on a live figshare DOI lookup with no fallback; failure surfaces as a bare `JSONDecodeError` | Tutorial cell 2, `pooch` figshare resolver | Users on networks that figshare blocks | Observed 403 HTML on the API lookup from this machine | High for this machine; unknown for others |
| 3 | PBMC3k is now labeled the "legacy workflow" and listed second, while this run was asked to start from PBMC3k | `docs/tutorials/index.md` order | Anyone expecting PBMC3k first | Observed tutorial titles | Medium: naming, not a bug |
| 4 | Tutorials emit deprecation warnings from their own code | eight PBMC3k code cells; current tutorial cell 1 | Learners copying code | Observed `FutureWarning` list | High that they appear; impact unknown |
| 5 | `requires-python >=3.13` is not stated on the install page | `pyproject.toml` L33 vs installation.md | Users on Python 3.12 or older | Observed the metadata and the page text; install failure on older Python not run (inferred) | Medium |

## 4. Smallest fix and verification (kaizen-improve-verify; not applied)

- State the optional extras in one place on the install page: `[leiden]` for clustering, `[skmisc]` for `seurat_v3`, `[scrublet]` for `pp.scrublet`, plus the Python minimum. Verify: a fresh venv with only the documented command runs both tutorials end to end.
- Replace the tutorial's `sc.settings.set_figure_params` with `sc.set_figure_params`, and update the other deprecated arguments. Verify: no `FutureWarning` when the notebook runs with warnings set to error.
- Optionally catch a failed registry lookup in the current tutorial and point to a mirror or `sc.datasets`. Verify: the notebook's first data cell prints a readable message when the figshare API is blocked.

## 5. Limitations

- The current tutorial was not completed. Everything after its data step is unrun; only the `scrublet` extra need was checked, on PBMC3k with the same call. The 403 may come from this machine's network, not from figshare generally. I did not try to bypass it.
- One machine, one day (Dec 6, 2026 PT), one Python (3.13.5). Timings include first-run numba compilation. Cluster identity and biological correctness were not checked.
- Findings are about install-to-first-run, not method quality or maintainer practice. No credentials were used.
- No adoption or usage claims; unmeasured. Not a request to the Scanpy maintainers.
