#!/usr/bin/env python3
"""Nexum Hosting static site build.

Inputs:
  i18n/{en,nb}.toml                  UI strings (en = root language, nb = /nb/ mirror)
  ../plan-catalog/plan-catalog.toml  PRICING SOURCE OF TRUTH — read fresh at build time
  templates/*.html                   Jinja2 templates
  static/                            copied verbatim into dist/ root

Output:
  dist/    English at root, Norwegian under /nb/, hreflang pairs in <head>.

Fail-closed: missing/invalid plan catalog or i18n aborts the build (house rule,
same pattern as offramp R2.9 catalog loading). No network access, no trackers,
only dependency: jinja2 (stdlib tomllib otherwise).
"""
from __future__ import annotations

import shutil
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from seo_extras import json_ld_for, write_extras

import jinja2

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT.parent / "plan-catalog" / "plan-catalog.toml"
DIST = ROOT / "dist"
PREFIX = {"en": "", "nb": "/nb"}          # lang -> URL prefix (en at root, CEO decision 2026-09-07)
SITE_BASE = "https://nexumhosting.net"    # canonical main domain (CEO 2026-09-15); nxm.nu = agent namespace + billing host
# SEO launch switch (fail-closed): site stays noindex until LAUNCH marker exists.
LAUNCHED = (ROOT / "LAUNCH").is_file()
POPULAR = "mellom"                          # highlighted tier
PLAN_ORDER = ["bas", "liten", "liten-od", "mellom", "stor"]
# Lanseringstiers per PRD (2026-09-06): Liten/Mellom/Stor vises pa siden.
# Bas + Liten On-Demand forblir i katalogen (backend-gyldige) men skjules
# pa nettsiden til 24/7-E2E er gronn og on-demand-priser er vedtatt.
DISPLAY_TIERS = ["liten", "mellom", "stor"]
unknown = [k for k in DISPLAY_TIERS if k not in PLAN_ORDER]
if unknown:
    sys.exit(f"build FAILED: DISPLAY_TIERS has unknown plan keys: {unknown}")

# page -> (template, en_url, nb_url)
PAGES = {
    "index":   ("index.html", "/", "/nb/"),
    "agent":   ("agent.html", "/agent.html", "/nb/agent.html"),
    "terms":   ("legal.html", "/terms.html", "/nb/terms.html"),
    "privacy": ("legal.html", "/privacy.html", "/nb/privacy.html"),
}


def ns(value):
    """Recursively convert dicts/lists to SimpleNamespace for safe t.a.b access."""
    if isinstance(value, dict):
        return SimpleNamespace(**{k: ns(v) for k, v in value.items()})
    if isinstance(value, list):
        return [ns(v) for v in value]
    return value


def fmt_price(value):
    f = float(value)
    return str(int(f)) if f.is_integer() else f"{f:.2f}"





def load_catalog():
    """Read plan-catalog.toml fresh; build display rows; fail closed on any gap."""
    if not CATALOG.is_file():
        sys.exit(f"build FAILED: plan catalog missing: {CATALOG}")
    with open(CATALOG, "rb") as fh:
        data = tomllib.load(fh)
    try:
        raw_plans = data["plans"]
        meta = data["meta"]
        missing = [k for k in PLAN_ORDER if k not in raw_plans]
        if missing:
            sys.exit(f"build FAILED: plan catalog lacks required plans: {missing}")
        rows = []
        for key in PLAN_ORDER:
            p = raw_plans[key]
            rows.append({
                "key": key,
                "id": p["id"],
                "display_name": p["name"],
                "price": fmt_price(p["price_monthly"]),
                "cpu_label": p["burst_cpus"],  # MAKS CPU — én grense per ressurs (CEO 2026-09-08)
                "ram_label": p["memory"].replace("M", " MB"),
                "pids": p["pids"],
                "credit": fmt_price(p["nc_balance"]),
                "on_demand": bool(p.get("on_demand", False)),
                "idle_stop_hours": p.get("idle_stop_hours", 0),
                "popular": key == POPULAR,
            })
    except (KeyError, TypeError, ValueError) as exc:
        sys.exit(f"build FAILED: invalid plan catalog: {exc}")
    rows = [row for row in rows if row["key"] in DISPLAY_TIERS]
    return meta, rows


def load_i18n(lang):
    path = ROOT / "i18n" / f"{lang}.toml"
    if not path.is_file():
        sys.exit(f"build FAILED: missing i18n file: {path}")
    with open(path, "rb") as fh:
        return ns(tomllib.load(fh))


def enrich_checkout(plans, t):
    # Attach per-plan checkout deep links from i18n [links]; fail closed on gaps.
    mapping = {
        "liten": getattr(t.links, "checkout_small", None),
        "mellom": getattr(t.links, "checkout_medium", None),
        "stor": getattr(t.links, "checkout_large", None),
    }
    for row in plans:
        url = mapping.get(row["key"])
        if not url:
            sys.exit(f"build FAILED: no checkout URL for displayed plan {row['key']} — add [links] checkout_* keys")
        row["checkout_url"] = url


def main():
    catalog_meta, plans = load_catalog()
    enrich_checkout(plans, load_i18n("en"))
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(ROOT / "templates"),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    shutil.copytree(ROOT / "static", DIST, dirs_exist_ok=True)

    for page, (tpl_name, en_url, nb_url) in PAGES.items():
        for lang in ("en", "nb"):
            t = load_i18n(lang)
            prefix = PREFIX[lang]
            self_url = en_url if lang == "en" else nb_url
            pretty_url = self_url[:-5] if self_url.endswith(".html") else self_url
            alt_lang = "nb" if lang == "en" else "en"
            alt_url = nb_url if lang == "en" else en_url
            kind = "home" if page == "index" else page
            ld = json_ld_for(page, t, plans, SITE_BASE)
            title = getattr(t.meta, f"{kind}_title")
            description = getattr(t.meta, f"{kind}_description")
            og_description = getattr(t.meta, f"{kind}_og_description", None) or description
            og_title = getattr(t.meta, f"{kind}_og_title", None) or title
            keywords = getattr(t.meta, f"{kind}_keywords", None) or ""
            page_home = "" if page == "index" else f"{page}.html"
            ctx = {
                "t": t,
                "lang": lang,
                "prefix": prefix,
                "page_home": page_home,
                "title": title,
                "description": description,
                "og_locale": "en_US" if lang == "en" else "nb_NO",
        "og_locale_alt": "nb_NO" if lang == "en" else "en_US",
        "og_title": og_title,
                "keywords": keywords,
                "og_description": og_description,
                "alternates": [(lang, SITE_BASE + pretty_url), (alt_lang, SITE_BASE + (alt_url[:-5] if alt_url.endswith(".html") else alt_url))],
                "xdefault": SITE_BASE + (en_url[:-5] if en_url.endswith(".html") else en_url),   # English root = default per CEO decision 2026-09-07
                "lang_alt_url": alt_url,
                "alt_lang": alt_lang,
                "canonical_url": SITE_BASE + pretty_url,
                "noindex": not LAUNCHED,
                "json_ld": ld,
                "build_stamp": stamp,
                "plans": plans if page == "index" else None,
                "page_id": page,
            }
            og_page = "agent" if kind == "agent" else "default"
            og_name = "og-" + og_page + ("-no" if lang == "nb" else "") + ".png"
            og_image = "/img/og/" + og_name if (DIST / ("img/og/" + og_name)).exists() else "/img/og/og-default.png"
            ctx["og_image"] = og_image
            rel = self_url.lstrip("/")
            out = DIST / rel / "index.html" if page == "index" else DIST / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(env.get_template(tpl_name).render(**ctx), encoding="utf-8")
            print(f"  {lang}: {self_url} -> {out.relative_to(ROOT)} ({out.stat().st_size} bytes)")

    write_extras(catalog_meta, plans, load_i18n("en"), PAGES, SITE_BASE, DIST)
    home = (DIST / "index.html").read_text(encoding="utf-8")
    if LAUNCHED and 'content="noindex"' in home:
        sys.exit("build FAILED: LAUNCH exists but noindex still in dist/index.html")
    if not LAUNCHED and 'content="noindex"' not in home:
        sys.exit("build FAILED: noindex missing while LAUNCH marker absent")

    # sanity: prices must come from the catalog, not memory
    for row in plans:
        if f"${row['price']}" not in home:
            sys.exit(f"build FAILED: price ${row['price']} for {row['key']} missing in dist/index.html")
    if 'href="https://nexumhosting.net/' not in home:
        sys.exit("build FAILED: canonical URL to nexumhosting.net missing in dist/index.html")
    for hidden in (">Bas<", ">Small On-Demand<"):
        if hidden in home:
            sys.exit(f"build FAILED: hidden tier markup {hidden!r} leaked into dist/index.html")
    print(f"build OK — catalog v{catalog_meta.get('version')} currency {catalog_meta.get('currency')}, "
          f"{len(plans)} plans, stamp {stamp}")


if __name__ == "__main__":
    main()
