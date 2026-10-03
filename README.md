# nexumhosting
Nexum Hosting Website

Static marketing site for [nexumhosting.net](https://nexumhosting.net) — hosted Agent Zero instances at `*.nxm.nu`.

The built site is committed under `website/dist/` so Cloudflare Pages deploys it with **no build step**.

## Cloudflare Pages settings

- Framework preset: **None**
- Build command: **empty** (if the dashboard insists on a value, use `echo prebuilt`)
- Build output directory: `website/dist`
- Custom domains: `nexumhosting.net` + `www.nexumhosting.net` (add via Pages → Custom domains)

## Editing content

> **WARNING (2026-10-04):** `website/dist/` is the live source of truth right now. It contains
> manual edits that are NOT in `templates/`/`i18n/` (CTA deep links + cookie notice from the
> CEO round 2026-10-04, plus earlier manual dist fixes such as the "STILL UNDER DEVELOPMENT!"
> strip). Running `python3 build.py` regenerates `dist/` from the stale sources and silently
> reverts all of those changes. Do NOT rebuild until sources are reconciled with `dist/`.

Sources: `website/templates/`, `website/i18n/`, `website/static/`, pricing in `plan-catalog/plan-catalog.toml`.
After editing, rebuild and commit both sources and `dist/`:

    python3 -m pip install -r requirements.txt   # jinja2, Python 3.11+ (stdlib tomllib)
    cd website && python3 build.py
    git add -A && git commit -m "update" && git push

Fail-closed: the build aborts on a missing/invalid plan catalog, a missing
canonical tag, or a LAUNCH/noindex inconsistency.

## Launch switch

The site emits `noindex` while no `website/LAUNCH` file exists. At public
launch: `touch website/LAUNCH`, rebuild (noindex flips to `index, follow`),
commit **LAUNCH + dist/** together and push. Pages deploys the new dist as-is.

## License

Apache-2.0 — see LICENSE.
