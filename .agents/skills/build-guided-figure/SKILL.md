---
name: build-guided-figure
description: Build a guided investigation figure for a textbook page — Predict → Test → Explain, no unguided sandbox, a Tier-1 pure-JS module mounted by the :::figure directive, themed with fig-* classes and operable by keyboard. Use when adding or revising an interactive figure, tool, or investigation in a Learn page.
---

# Build a guided figure

No unguided sandbox. Every investigation is a lesson with three beats, and the
explanation is prompted, not shown. A decorative figure is worse than none.

## Choose the tier first

Default to Tier 0 (prose plus build-time maths). Add the cheapest tier that earns
its keep.

- **Tier 1 — pure JS.** The expected figure when a parameter is worth
  manipulating: a slider for place value, a scale factor, a gradient, a
  probability, a distribution shape.
- **Tier 2 — build-time Python → committed JSON → JS animates.** Only for heavy
  but finite, deterministic sweeps. Determinism is a requirement: regenerate and
  confirm a byte-identical diff.
- **A committed wasm kernel** (`assets/AGENTS.md`, Kernels) when the numerics are
  live and heavy; never `claim()` its output.
- **Tier 3/4 — Pyodide.** Almost never justified at GCSE. Never make a Tier-3
  page the entry point of a chapter.

At most one guided figure per Learn page. A figure does not count as teaching.

## Write the three beats into the page

Around the `:::figure <slug>` directive, write the investigation so the reader
runs it:

1. **Predict first.** "Before moving the controls, predict…" The prediction must
   be written down before the figure is touched.
2. **Test.** "Now move the sliders and check." Say what to vary and what to
   watch.
3. **Explain.** Ask the reader to explain *why*, in words. Do not print the
   explanation for them.

## Build the module

- The directive is line-anchored: `:::figure <slug>`. Only the directive
  triggers the per-page loader; raw `<maths-figure>` HTML does not.
- A figure module is plain JavaScript (content) importing the compiled `./kit.js`;
  the kit's TypeScript source is `assets/figures/src/kit/*.ts`.
- The module is `books/<id>/docs/assets/figures/<slug>.js` — the filename **is**
  the slug. It exports `mount(el)`. An unknown slug fails the build.
- **A generic tool more than one book wants identically goes in
  `assets/figures/<slug>.js`** (`assets/AGENTS.md`); not two books' takes on one
  topic, which usually serve different readers.
- **Follow the kit contract in `assets/AGENTS.md`**: import only the layers you
  use; draw through the marks and `axes()` mappers, never a hand-written `<text>`
  or a raw coordinate; `fig-*`/`text-*` classes and `--tb-*` tokens, never a
  colour; no `$…$` in anything injected at runtime.
- **Accessible.** Give the drawing `role="img"` and an `aria-label` — `panel` does
  both — and put a live readout in `aria-live="polite"`, which `panel` also does.
  Every control is a native element built by the kit, so it is keyboard-operable and
  has a visible label and an accessible name. Never use colour as the only signal. A
  draggable handle needs its backing control; `draggable()` throws without one.

## Verify

```bash
node tools/dist/cli.js kit-pure                  # the drawing and formatting layers, no browser
uv run python -m pytest tests/ -q                # manifest coverage, the kit's pure contract
uv run python -m textbook.pipeline --book <book> --profile <profile>
node tools/dist/cli.js kit site                  # the DOM contract, needs a browser
node tools/dist/cli.js screenshot site ~/out --schemes light,dark -- \
  "learn:/<book>/<profile>/chapter-<n>/section-<n.m>/learn/"
```

Check the capture in both schemes, and check the captures actually differ — a
route that resolves to the same 404 page looks like a successful run. Confirm the
figure still works when it is the only thing on the page and with the keyboard
alone.
