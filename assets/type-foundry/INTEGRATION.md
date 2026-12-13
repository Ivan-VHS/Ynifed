# VHS Type Foundry 150

The shared 150-family catalogue is maintained centrally in Ivan-VHS/DAK. After [DAK PR #563](https://github.com/Ivan-VHS/DAK/pull/563) is merged and the central workflow succeeds, install it with:

```bash
python scripts/install_vhs_type_foundry.py --destination assets/type-foundry
```

The installer uses only Python's standard library, checks the manifest and 150 TTF + 150 WOFF2 outputs, and copies the package locally. Apps must bundle selected files; there is no runtime CDN dependency.

For web UI, load the local `fonts.css` and apply `.vhs-font-001` through `.vhs-font-150`. For Qt use `QFontDatabase::addApplicationFont`; for Win32 use process-private `AddFontResourceExW`. Load only the chosen faces.

Use display families for product marks, launch/splash screens, headers and short labels. Keep dense content in a validated UI family. Test Cyrillic coverage, fallback, clipping and scaling. Retain `OFL.txt` on redistribution. Detailed hinting, kerning and linguistic proofing are still part of app release QA.
