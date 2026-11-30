# Maintaining The Digital Ocean

Run `python scripts/stats.py` from a machine with public GitHub access. The refresher uses the public REST metadata and language endpoints and the signed-out GitHub contribution calendar. It reads both calendar years, keeps the rolling twelve-month window and rejects incomplete coverage. The public calendar may include anonymized activity counts that the owner has chosen to show. No private repository records or authenticated account activity are queried.

A rename is resolved using ordered aliases in `data/curated.json`. A failed public request aborts the update before rendering. If GitHub changes its calendar HTML, retain the committed snapshot and update the parser. The refresh workflow stages the generated snapshot as one commit and uses repository contents write permission only for that operation. The scheduled run requires a public profile repository with Actions enabled and an allowed branch update. Local validation used unauthenticated reads. A manual workflow run is still required after integration approval.

Run `python scripts/test_stats.py` for failure-path checks. To regenerate the main scene illustrations, install the pinned Pillow dependency and run `python scripts/art.py`. The profile itself uses native Markdown, PNG, animated GIF and SVG. A reduced-motion picture source selects a still for each animated visual.

## Attribution

The portfolio scenes, mascot pixel drawings, project concepts, heading icons and technology monograms were produced for this implementation. Project names belong to their respective projects. Technology names identify the tools in adiva's learning portfolio. The initials in the constellation are custom marks. Project illustrations are conceptual artwork.

Pixelify Sans, Cormorant Garamond and Plus Jakarta Sans come from the Google Fonts repository. Their original OFL notices accompany the font files in `scripts/fonts/`. Ordinary profile text uses GitHub's system typography.

