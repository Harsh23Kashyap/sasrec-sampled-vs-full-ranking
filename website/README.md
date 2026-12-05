# website

Static site built with Vite. `npm ci && npm run build` runs `build/project_data.py` (writes `public/data.json` from the validated results and stops if the validation did not pass or a hash differs) and writes `dist/`. `npm run check` runs `build/check_projection.py`. `tools/check_export.py <card.json>` checks an exported case card against `data.json` and `results/primary/per_user.jsonl`. Set `SITE_BASE` to the serving path before building; the default is `./`.

Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`, `palette.json`.
