# Napkin Runbook

## Curation Rules
- Re-prioritize on every read.
- Keep recurring, high-value notes only.
- Max 10 items per category.
- Each item includes date + "Do instead".

## Execution & Validation (Highest Priority)
1. **[2026-12-04] Stills can pass while framing is broken**
   Do instead: run `qc.py` on the final MP4 and view an every-12th-frame overview sheet before delivering.
2. **[2026-12-04] Camera, effects and hit-stop share one simulation**
   Do instead: preview with the same `measure_contacts()` track as the full render.

3. **[2026-12-06] v2.1 is human scale (Meruem 1.7 m, Beru 2.0 m, 64 px/m), not building size**
   Do instead: build on `Revision_v2_1/src`, run `qc21.py`, then zoom into contact and turn frames; checks alone miss ugly poses.

## Shell & Command Reliability
1. **[2026-12-04] A full Scene 2 render takes several minutes on 2 cores**
   Do instead: run it in the background with `nohup`, and set `PYTHONDONTWRITEBYTECODE=1`.

## Domain Behavior Guardrails
1. **[2026-12-04] Scene 1 design is the reference; its source code is missing**
   Do instead: compare against Scene 1 video frames, and get approval before rebuilding Scene 1.

## User Directives
1. **[2026-12-04] Do not remove working features or overwrite originals**
   Do instead: work in a new revision folder and save renders under new names; get test approval before full renders.
