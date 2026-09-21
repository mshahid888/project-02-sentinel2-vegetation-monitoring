# PROGRESS.md — Project 2: Sentinel-2 Based Agricultural Vegetation Monitoring

Study area: Sahiwal District, Punjab, Pakistan (GADM 4.1 L3, NAME_3='Sahiwal', GID_3 PAK.7.6.5_1)
Started: 2026-09-21 | Chat: Project 2 side chat | Executor: Muse (autonomous)

## Milestones
- [ ] M1 — Scenes verified, data accessed/downloaded
- [ ] M2 — Clipping, SCL alignment, masking done
- [ ] M3 — March + June NDVI rasters generated and validated
- [ ] M4 — Difference map + statistics done
- [ ] M5 — README, methodology, limitations, interview doc, CV entry done

## Log

### 2026-09-21 ~21:00 — Setup
- Project structure created under ~/workspace/agritech-portfolio/project-02-sentinel-agriculture/.
- Python venv created at ~/workspace/agritech-portfolio/.venv with rasterio 1.5.1, geopandas 1.1.4, pystac-client.
- No QGIS/GDAL binaries on system PATH; proceeding with Python geospatial stack (documented; no QGIS claim).

### 2026-09-21 ~21:05 — MILESTONE 1 complete
- STAC manifest saved: data/stac_manifest.json — 8 items verified:
  - 2025-03-27 S2A L2A: 43RBP, 43RBQ, 43RCP, 43RCQ (cloud 0.00–0.01%)
  - 2025-06-08 S2B L2A: 43RBP, 43RBQ, 43RCP, 43RCQ (cloud 0.00–0.01%)
- All red/nir/scl asset URLs resolve. Sahiwal boundary saved: data/sahiwal_boundary.geojson (GID_3 PAK.7.6.5_1).
- Next: windowed band reads + NDVI processing.

### 2026-09-21 ~21:15 — Data-access strategy change (documented decision)
- Windowed vsicurl reads through the sandbox egress proxy proved impractically
  slow and flaky (truncated range responses; TLS verify fails in the rasterio
  wheel's libcurl though system curl verifies fine with the platform CA bundle).
- Switched to full-file download via curl (platform-verified TLS, retry) into
  data/raw/, then fast local processing. ~3.8 GB total, local-only, regenerable.
- Per-tile script updated to read local files. Mosaic script drafted.

## 2026-09-21 ~22:02 CEST — download worker SIGTERM'd (cleanup)
- Background download worker proc_8c2356f1c41b (download_half.py, dl_half1.tsv) was killed by SIGTERM mid-run.
- Before kill it completed: 2025-03-27_43RBQ_B08.tif (241,232,293 bytes) and skipped existing 2025-03-27_43RBP_SCL.tif.
- Left partial: 2025-03-27_43RCP_B08.tif at 0 bytes. Safe to resume: download_half.py skip rule requires >200MB for B04/B08, so the 0-byte file will be re-fetched from scratch via curl -C -.
- The six previously validated files (RBP/RBQ × B04/B08/SCL) remain byte-identical. Downloads remain paused per user interruption — resume only on user cue.

## 2026-09-21 ~22:02 CEST — second download worker SIGTERM'd
- Background worker proc_6e1b810a14d7 (chunked_download.py, dl_half2.tsv) also killed by SIGTERM; produced no output, wrote no files.
- Raw-dir state unchanged: 6 validated files byte-identical; only partial is the 0-byte 2025-03-27_43RCP_B08.tif (from proc_8c2356f1c41b), which is safe to re-fetch on resume.
- Reminder: chunked_download.py still has the unfixed HTTP 200-on-nonzero-resume corruption path — fix before any resumed download.

## 2026-09-21 ~22:02 CEST — third download worker SIGTERM'd
- Background worker proc_a365031156b3 (chunked_download.py, dl_half1.tsv) also killed by SIGTERM; no output, no new files. All three pre-interruption download workers are now dead; raw-dir state unchanged (6 validated files + one 0-byte 43RCP_B08 partial). Downloads paused until user resumes.

## 2026-09-21 ~22:02 CEST — fourth download worker SIGTERM'd (duplicate)
- Background worker proc_4590df2856f9 (chunked_download.py, dl_half1.tsv — appears to be a duplicate of proc_a365031156b3) also killed by SIGTERM; no output, no new files. Raw-dir state unchanged. All download workers dead; work paused until user resumes.

## 2026-09-21 ~22:02 CEST — fifth download worker SIGTERM'd (duplicate)
- Background worker proc_94a1cdbbfc0d (chunked_download.py, dl_half2.tsv — duplicate of proc_6e1b810a14d7) also killed by SIGTERM; no output, no new files. Raw-dir state unchanged. All download workers dead; work paused until user resumes.

## 2026-09-21 ~22:02 CEST — sixth download worker SIGTERM'd
- Background worker proc_4cf807c7de9a (chunked_download.py, dl_half2.tsv, tee variant) killed by SIGTERM. Its only output: "resuming: 2025-03-27_43RBQ_B04.tif at 232MB of 0MB" — remote size unknown (0MB) at that point, and it was killed before writing anything. No files changed. Raw-dir state unchanged. All download workers dead; work paused until user resumes.

## 2026-09-21 ~22:03 CEST — chunked_download.py HTTP 200 corruption bug FIXED
- Root cause: when the server ignored a nonzero Range request and returned HTTP 200, the old code appended the full body to the partial file (partial + full = corrupt oversize).
- Fix: on HTTP 200 with pos > 0, the partial handle is closed and the file is restarted in write mode with the full body (body length verified against the known remote size first). HTTP 200 at pos == 0 is unchanged (correct). 206 chunk-length check unchanged.
- This was the blocking bug flagged before any resumed download; the downloader is now safe to resume on user cue.

## 2026-09-21 22:16 CEST — downloads RESUMED (user cue)
- Verified raw-dir state: 6 files validated & byte-identical; 0-byte 2025-03-27_43RCP_B08.tif partial (safe refetch).
- Half-lists cover all 22 remaining files; the 2 already-complete March RBP files are not in the lists (script would skip them anyway).
- Launched 2 parallel chunked_download.py workers (fixed HTTP-200 resume bug): proc_6f1a64e9fe3f (half1, 11 files) + proc_6801bb657bee (half2, 11 files). Logs: data/raw/dl_half{1,2}.log.

## 2026-09-21 22:49 CEST — half1 worker finished, half2 still running
- proc_6f1a64e9fe3f (half1): exit 0, all 11 entries done (2 skipped-existing, 9 downloaded, sizes plausible: B04/B08 ~200-250MB, SCL 2-5MB).
- proc_6801bb657bee (half2): still running; so far 2 skipped-existing + 4 downloaded (43RCP_B08 209MB refetched cleanly, 43RCQ_B04/SCL, 2025-06-08_43RBP_B08). 5 entries remain, incl. 2025-06-08_43RBQ_B04 currently 63MB partial.
- On disk now: 20 files. Milestone 1 (24 validated files) not yet complete — awaiting half2.

## 2026-09-21 22:54 CEST — all 24 downloads complete
- proc_6801bb657bee (half2): exit 0, all 11 entries done (2 skipped-existing, 9 downloaded).
- 24/24 files on disk. Running full validation (manifest name match + rasterio strip-read of every TIFF) in proc_42ebe62e8682.

## 2026-09-21 22:55 CEST — MILESTONE 1 COMPLETE
- Name check: 24/24 filenames match download_list.tsv manifest.
- validate_raw.py: all 24 TIFFs open, full strip-read OK, single-band, CRS present. Zero corrupt files (incl. refetched 43RCP B04/B08).
- M1 (all validated downloads) complete. Proceeding to M2 per-tile NDVI.

## 2026-09-21 22:56 CEST — MILESTONE 2 COMPLETE, M3 started
- Fixed stray GDAL_ENV.__enter__() line (leftover from TLS-workaround removal); process_ndvi.py now runs clean.
- 8/8 per-tile NDVI GeoTIFFs written to data/tiles/ (exit 0, 0 failed).
- Tile means: March NDVI ~0.50-0.54; June NDVI ~0.30-0.32. All scl_kept_pct=100% (scenes essentially cloud-free per metadata).
- mosaic_ndvi.py running (proc_9d32aa1000b8).

## 2026-09-21 22:58 CEST — MILESTONE 3 COMPLETE, M4 in progress
- Mosaics: ndvi_2025-03-27_sahiwal.tif (mean 0.5139, median 0.5575, std 0.2453) and ndvi_2025-06-08_sahiwal.tif (mean 0.3099, median 0.275, std 0.174). Valid area 100% of district polygon both dates (3,340 km2, n=33.4M pixels).
- Difference (June-March): mean -0.204, median -0.2237, std 0.30; 68.19% decrease, 14.97% stable (|d|<=0.05), 16.83% increase.
- Class distribution (real data): March high 32.34% + very high 11.74%; June bare/very-low 35.14%, high 7.23%, very high ~0%.
- Map rendering running (proc_7a6206fc5a62).

## 2026-09-21 22:59 CEST — matplotlib installed, maps re-rendering
- matplotlib was listed in requirements.txt but missing from the venv (env drift); installed matplotlib 3.11.2 via project venv pip.
- render_maps.py re-running (proc_34c4ef2b5f8e).

## 2026-09-21 23:05 CEST — MILESTONE 4 + MILESTONE 5 COMPLETE — PROJECT DONE
- Maps: 3 PNGs rendered with titles, legends, units, CRS, attribution; QC-checked visually, one caption-overlap defect found and fixed, re-rendered clean.
- Stats (real data): March mean 0.5139 / June mean 0.3099; diff mean -0.204, median -0.2237; 68.19% decrease, 14.97% stable, 16.83% increase; high+very-high veg 44.08% -> 7.23%.
- methodology.md QC: rewrote §5 (actual chunked-download + validate_raw approach, fixed HTTP-200 resume bug) and §7 (exact-grid reproject nearest-neighbour, not manual 2x replication); district area 3,339.9 km2.
- data_sources.md: fixed fetch script filename (fetch_manifest.py); limitations.md verified accurate as written.
- .gitignore: fixed fetch script name.
- Docs delivered: README.md, docs/interview-understanding.md, docs/cv-entry.md, notebooks/01_ndvi_overview.ipynb (executed end-to-end; recomputed means match summary.json exactly).
- All key outputs verified present and non-empty.
