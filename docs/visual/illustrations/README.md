# Illustrations (Phase 7)

These are **illustrations, not results.** None carries a number, an axis or a
measurement. Every caption that uses one ends with "(illustration)".
**None may appear in `docs/thesis/chapter5-results/`.** The rules are in
`../VISUAL_PLAN.md` §4 and §6. The prompt each one came from is in the
`.prompt.txt` beside it.

| File | Prompt | How made | May appear in |
|---|---|---|---|
| `P1_message_path.svg` / `.png` | P1 | hand-built SVG (`make_diagrams.py`) | chapter 4 opener, defence slides, poster |
| `P2_rotation_vs_did.svg` / `.png` | P2 | hand-built SVG | chapter 6 opener, defence slides |
| `P3_verification_paths.svg` / `.png` | P3 | hand-built SVG; steps in the order of the verifiers in `cv2x-testbed/sumo/sumo_identity_integration.py` | chapter 3 methodology schematic, appendix, slides |
| `P4_attack_wall.jpg` | P4 | Gamma image model, 2026-11-29 | defence slides and poster only, beside the real attack board (F4) |
| P5 (title composition) | P5 | Gamma image model, **rejected** | none (see `P5_title_REJECTED.prompt.txt`) |

**Why P1–P3 are hand-built.** Their prompts carry many exact labels, and image
models draw text unreliably. As SVG the labels are exact, the palette matches
the figures, and the script regenerates them:

```bash
python3 docs/visual/illustrations/make_diagrams.py
```

The PNG copies were rendered from the SVGs in headless Chromium at native size.

**Checks done on each one:**

- **Palette:** paper, ink, SSI blue, PKI ochre and the one orange accent only.
- **Content:** no numbers, logos or invented statistics.
- **Labels:** legible and spelled as in the code and the plan.

The results:

- **P4 passes.** All seven headlines are spelled correctly. In four notices the
  stamp overlaps the second line of the headline. It reads as a stamp, but if
  that bothers a reader, regenerate it or use the real attack board instead.
- **P5 failed.** The road bands break with notches and two vehicles float off
  the road. The deck title slide and the poster already use a drawn road motif,
  so P5 was not regenerated.
