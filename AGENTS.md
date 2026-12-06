# Repository Guidelines

## Project Structure & Module Organization

UMTX2 is a static PS5 web host served from `document/en/ps5/`. Its entry point is `index.html`; script order defines dependencies. UI modules live in `js/ui/`, shared helpers in `js/utils/`, firmware offsets in `offsets/`, and images in `assets/`. Payload binaries and metadata live in `payloads/`.

`.github/scripts/` contains maintenance scripts and tests; `.github/workflows/` handles testing and GitHub Pages deployment. Maintained behavior is documented in `README.md` and `docs/`; `plans/` contains historical proposals.

## Build, Test, and Development Commands

There is no build step. Run commands from the repository root. Match CI with Python 3.12, Node.js 20, and PyYAML. Payload maintenance also needs `requests`.

- `python3 -m http.server 8000 --bind 127.0.0.1 --directory document/en/ps5`: preview locally at `http://127.0.0.1:8000`.
- `npm test`: run all 15 test categories.
- `npm run test:js-syntax`: check every JavaScript file with `node --check`.
- `python3 .github/scripts/build_catalog.py`: rebuild `payloads.json` from YAML and existing metadata without network access.
- `python3 appcache_manifest_generator.py -d document/en/ps5`: regenerate offline artifacts after UI, asset, or default-payload changes.

## Coding Style & Naming Conventions

Match surrounding code: four-space indentation in Python and JavaScript, JavaScript semicolons, `camelCase` JavaScript identifiers, and `snake_case` Python functions. Use descriptive hyphenated UI filenames, such as `launch-settings.js`. Preserve PS5 browser compatibility and script load order. No formatter or linter is configured; avoid unrelated formatting changes.

## Testing Guidelines

Tests use custom Python assertions, Python `unittest`, and Node.js assertion/VM harnesses. Name regression files `test_*.py` and test methods `test_*` under `.github/scripts/`. Cover changed behavior and failure cases. Run the full suite and syntax checks before submitting. No coverage percentage is enforced. Report browser checks separately from physical PS5 validation.

## Commit & Pull Request Guidelines

Follow the common history format `type(scope): action`, for example `feat(ui): configure payload order and Quick Launch`. Keep commits focused. Target `main`; describe behavior changes, link relevant issues, report validation, and include screenshots for UI changes. Identify remaining hardware checks.

## Generated Files & Compatibility

Edit `.github/payloads.yaml`, not generated `payload_map.js` or `payloads.json`. Firmware rules come from maintained YAML; consult `docs/payload-compatibility.md` instead of inferring support from README mentions. Keep `index.html` manifest-free, regenerate `offline.html` and `offline.appcache`, and never restore legacy `cache.appcache`.

## Adding & Removing Payloads

1. **Add:** Copy a `.github/payloads.yaml` entry with the same `sourceType` (`github-release`, `gitea-release`, `direct`, or `custom`). Choose a unique lowercase, hyphenated `id`; supply display metadata, source details, and maintained `supportedFirmwares` rules. Direct sources require `manualVersions`. Record compatibility evidence in `docs/payload-compatibility.md`; `[]` means no filter, not verified universal support.
2. **Remove:** Delete the YAML entry and `document/en/ps5/payloads/<id>/`. Leaving metadata behind makes the normal updater preserve the payload and causes offline rebuilding to fail. Search for the ID and update Quick Launch defaults in `document/en/ps5/js/settings-manager.js`, affected tests, and documentation. Existing saved sequences may need editing or resetting in Settings. For deprecation instead, `willHideEveryTime: true` hides the payload and excludes it from the custom catalog while retaining its files.
3. **Regenerate:** Run `python3 .github/scripts/update_payloads.py` to fetch versions and rebuild metadata, the map, and the catalog. Install `pyyaml` and `requests`; GitHub sources need authenticated `gh` access (CI uses `GH_TOKEN`). For removals with all remaining metadata present, use `python3 .github/scripts/update_payloads.py --compatibility-only` to rebuild offline. Review the diff because the full updater processes every payload.
4. **Verify:** Run `python3 appcache_manifest_generator.py -d document/en/ps5`, then `npm test` and `npm run test:js-syntax`. Include generated changes in the same PR and confirm the intended payload appears or disappears in the UI.
