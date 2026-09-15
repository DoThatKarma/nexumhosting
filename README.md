# nexumhosting
Nexum Hosting Website

Static marketing site for [nexumhosting.net](https://nexumhosting.net) — hosted Agent Zero instances at `*.nxm.nu`.

## Build locally

Requires Python 3.11+ (uses stdlib `tomllib`) and jinja2:

    python3 -m pip install -r requirements.txt
    cd website && python3 build.py

Output lands in `website/dist/` — English at root, Norwegian under `/nb/`.
Fail-closed: the build aborts on a missing/invalid plan catalog, a missing
canonical tag, or a LAUNCH/noindex inconsistency.

## Cloudflare Pages settings

- Framework preset: None
- Build command: `cd website && python3 build.py`
- Build output directory: `website/dist`
- Environment variable: `PYTHON_VERSION` = `3.11`
- Custom domains: `nexumhosting.net` + `www.nexumhosting.net` (add via Pages → Custom domains)

## Pricing

`plan-catalog/plan-catalog.toml` is the display pricing source of truth —
edit it (and only it), then rebuild. Keep values in sync with the internal
master catalog when prices change.

## Launch switch

The site emits `noindex` while no `website/LAUNCH` file exists. To enable
indexing at public launch: commit an empty `LAUNCH` file in `website/` and
push — Pages rebuilds with `index, follow`. Remove it to go dark again.

## License

Apache-2.0 — see LICENSE.
