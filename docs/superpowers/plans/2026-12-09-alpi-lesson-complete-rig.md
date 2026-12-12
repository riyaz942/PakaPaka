# Alpi Lesson Complete puppet rig — implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Replace the four sliding whole drawings in `alpi-lesson-complete.json` with a jointed puppet that moves like Daily Welcome.

**Architecture:** Reuse `docs/design/alpi-daily-welcome/trace_parts.py` (parts-sheet cuts and traces). A new `build_lesson.py` poses the parts against landmarks measured on the Lesson Complete storyboard. A new `trace_faces.py` cuts eyes, brows and mouths from the four storyboard panels.

**Tech Stack:** Python 3 + Pillow, fonttools, vtracer 1.0.0, numpy (tools env in `/tmp/alpi-lesson-tools`); lottie-web + playwright-core for rendering.

**Spec:** approved in conversation on 2026-12-09; recorded in `_bmad-output/implementation-artifacts/spec-alpi-lesson-complete-lottie.md`.

## Global Constraints

- Shape-only Lottie 5.7.4, 800 × 724, 30 fps, frames 0–119 (`op` 120), play once, hold frame 119.
- JSON under 500,000 bytes.
- Same story beats: run in (pose at 12), crouch with raised hooves (30), hop apex (51), landing (63), flex pose hold (76–119).
- Storyboard proportions at native scale on one floor line (y ≈ 650).
- No app dependency changes.

## Review Focus

- Face pops at expression changes: switch eyes and mouth together, on a fast action.
- Gaps at shoulders and hips when legs swing: joint underpainting must hide them.
- Last frame must be the still (flex pose, eyes open), not mid-blink.
- dotLottie web player must match lottie-web (renderer check).
- Scarf lettering 学ぶ readable in the hold.

---

### Task 1: Face traces from the storyboard

**Files:** Create `docs/design/alpi-lesson-complete/trace_faces.py`

- [ ] Cut eyes+brows (one cut per eye) and mouth for each panel; keep ink and enclosed white glints only.
- [ ] Verify: save a contact sheet PNG of all cuts on a tinted background and inspect it.

### Task 2: Rig build

**Files:** Replace `docs/design/alpi-lesson-complete/build_lesson.py`; delete `trace_storyboard.py`.

- [ ] Pose tables per panel: head, ears, scarf, torso, four legs, tail.
- [ ] Motion: gallop entry, brake, crouch/anticipation, takeoff, airborne tuck, landing squash, settle, idle breathing, blink, ear and tail follow-through.
- [ ] Verify: `python3 build_lesson.py` prints size < 500,000 bytes.

### Task 3: Render, compare, export

**Files:** Modify `render_lesson.cjs`, `export_lesson.py`, `README.md`, spec.

- [ ] Run the renderer; check all 120 frames play and match dotLottie.
- [ ] Inspect `pose-comparison.jpg` and motion frames; iterate on poses.
- [ ] Commit.
