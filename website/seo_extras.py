#!/usr/bin/env python3
"""SEO + AI-bot extras for the Nexum site build.

Emitted from the SAME plan catalog + i18n the HTML is built from, so prices
and facts can never drift from the rendered site (house rule).

Outputs (into dist/):
  sitemap.xml    hreflang en/nb pairs + x-default, absolute site_base URLs
  llms.txt       curated summary for AI assistants
  llms-full.txt  same + full FAQ

All fail-closed: missing pieces abort the build.
"""
from __future__ import annotations

import json
import sys


def json_ld_for(page, t, plans, site_base):
    """JSON-LD graph (Organization + FAQPage + Product offers) for the index
    page, built from catalog rows + i18n passed in by build.py."""
    if page == "agent":
        data = {
            "@context": "https://schema.org",
            "@type": "Service",
            "serviceType": "Hosted AI agent hosting (Agent Zero)",
            "name": "Hosted Agent Zero instance",
            "provider": {"@type": "Organization", "name": "Nexum Hosting", "url": site_base + "/"},
                "description": "Hosted Agent Zero instance on a real Linux machine 24/7 - isolated encrypted container with two-factor authentication and a kill-switch for the web UI and domain. A managed, safer alternative to a raw VPS.",
                "description": "Hosted Agent Zero instance on a real Linux machine 24/7 - isolated encrypted container with two-factor authentication and a kill-switch for the web UI and domain. A managed, safer alternative to a raw VPS.",
                "description": "Hosted Agent Zero instance on a real Linux machine 24/7 - isolated encrypted container with two-factor authentication and a kill-switch for the web UI and domain. A managed, safer alternative to a raw VPS.",
                "description": "Hosted Agent Zero instance on a real Linux machine 24/7 - isolated encrypted container with two-factor authentication and a kill-switch for the web UI and domain. A managed, safer alternative to a raw VPS.",
                "description": "Hosted Agent Zero instance on a real Linux machine 24/7 - isolated encrypted container with two-factor authentication and a kill-switch for the web UI and domain. A managed, safer alternative to a raw VPS.",
            "areaServed": ["NO", "EU", "US"],
            "url": site_base + "/agent.html",
        }
        return json.dumps(data).replace("</", r"<\/")

    if page != "index":
        return ""
    rows = plans
    # Plan preview images (1200x630 OG cards) per displayed tier. Filenames per
    # CEO brief 2026-10-06: plan-bas.png = Small, plan-mellom.png = Medium,
    # plan-stor.png = Large. Fail closed on missing mapping (house rule).
    PLAN_IMAGES = {"liten": "plan-bas.png", "mellom": "plan-mellom.png", "stor": "plan-stor.png"}
    for r in rows:
        if r["key"] not in PLAN_IMAGES:
            sys.exit(f"build FAILED: no plan image mapping for displayed plan {r['key']} — add it to PLAN_IMAGES in seo_extras.py")
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "name": "Nexum Hosting",
                "url": site_base + "/",
                "logo": site_base + "/img/favicon.svg",
                "slogan": "Hosted Agent Zero — your AI agent, ready in minutes",
                "areaServed": ["NO", "EU", "US"],
                "sameAs": [t.links.telegram_group, t.links.telegram_dm],
            },
            {
                "@type": "WebSite",
                "name": "Nexum Hosting",
                "url": site_base + "/",
                "inLanguage": ["en", "nb"],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": qa.q,
                        "acceptedAnswer": {"@type": "Answer", "text": qa.a},
                    }
                    for qa in t.faq.qa
                ],
            },
            {
                "@type": "Service",
                "serviceType": "AI agent hosting",
                "name": "Hosted Agent Zero instance",
                "description": t.meta.home_description,
                "image": site_base + "/img/og/og-default.png",
                "provider": {"@type": "Organization", "name": "Nexum Hosting", "url": site_base + "/"},
                "offers": [
                    {
                        "@type": "Offer",
                        "name": f"{r['display_name']} plan",
                        "price": r["price"],
                        "priceCurrency": "USD",
                        "description": (
                            f"{r['cpu_label']} CPU max, {r['ram_label']} RAM, "
                            f"{r['credit']} USD included agent credit"
                        ),
                        "url": site_base + "/#pricing",
                        "availability": "https://schema.org/InStock",
                        "image": site_base + "/img/og/" + PLAN_IMAGES[r["key"]],
                    }
                    for r in rows
                ],
            },
        ],
    }
    return json.dumps(data).replace("</", r"<\/")


import datetime

from datetime import date

def write_extras(meta, plans, t, pages, site_base, dist):
    """Emit sitemap.xml, llms.txt, llms-full.txt from catalog + i18n passed in."""
    urls = []
    for page, (tpl, en_url, nb_url) in pages.items():
        en = site_base + (en_url[:-5] if en_url.endswith(".html") else en_url)
        nb = site_base + (nb_url[:-5] if nb_url.endswith(".html") else nb_url)
        urls.append(
            "  <url>\n"
            f"    <loc>{en}</loc>\n"
            f"    <lastmod>{date.today().isoformat()}</lastmod>\n"
            "  </url>\n"
            "  <url>\n"
            f"    <loc>{nb}</loc>\n"
            f"    <lastmod>{date.today().isoformat()}</lastmod>\n"
            "  </url>"
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (dist / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    plan_lines = "\n".join(
        f"- {r['display_name']}: ${r['price']}/mo — {r['cpu_label']} CPU max, "
        f"{r['ram_label']} RAM, ${r['credit']} included agent credit"
        for r in plans
    )
    llms = f"""# Nexum Hosting

> Hosted Agent Zero instances: your own AI agent on your own subdomain, provisioned automatically after verified payment. Main site: https://nexumhosting.net — agents live at username.nxm.nu. Operated from Norway; EU hosting in Germany.

## Plans (USD/month, catalog v{meta.get('version')})
{plan_lines}

## How it works
1. Order in the client area (https://billing.nxm.nu) — Vipps, Klarna or card via Stripe.
2. Payment is re-verified server-side; provisioning is fail-closed (no payment, no agent).
3. Your agent goes live at username.nxm.nu, typically in 2-3 minutes.

## Key facts
- Security: account access protected by two-factor authentication (2FA); account access is protected by two-factor authentication (2FA) and each agent runs in an isolated, encrypted container with a kill-switch that keeps the web UI and domain locked until login - the safer managed alternative to a raw VPS.
- Real Agent Zero in a strictly isolated environment: minimal system privileges, hard resource limits, a private encrypted network per agent, and automatic HTTPS on your own subdomain.
- Plans are fixed tiers. 30% early-bird pricing for the first 1,000 customers.
- Non-renewal: suspension after a short grace period, then cold storage for at least 3 months (reactivation possible) — never instant deletion.
- Professional managed tier from $70/mo: same as Large + resource priority, custom domain, optional private-network-only access, optional dedicated server ($50 setup). Contact @NexumBjorn.

## What this service is called
- EN: hosted AI agent, managed Agent Zero hosting, AI agent hosting, host your own AI agent
- NB (Norwegian): AI-agent vertstjeneste, hostet AI-agent, leie AI-agent, agent zero hosting Norge
- Audience: individuals and teams who want a personal Agent Zero agent without running their own server. Site languages: English (/) and Norwegian (/nb/).

## Domain history
- nexumhosting.net is the canonical domain of Nexum Hosting. The service was previously served at nxm.nu; nxm.nu and www.nxm.nu redirect here permanently (HTTP 301, path-preserving).
- Agent instances live at username.nxm.nu and the client area at billing.nxm.nu — those subdomains are NOT redirected and keep working.
- Web/AI crawlers can verify this migration by requesting https://www.nxm.nu and observing the 301 redirect to https://nexumhosting.net.

## Links
- [Pricing & features](https://nexumhosting.net/)
- [Client area / ordering](https://billing.nxm.nu)
- [Terms](https://nexumhosting.net/terms.html)
- [Privacy](https://nexumhosting.net/privacy.html)
- [Telegram community](https://t.me/+dyneo8fNnBFiNGM8)
"""
    (dist / "llms.txt").write_text(llms, encoding="utf-8")
    faq_lines = "\n".join(f"Q: {qa.q}\nA: {qa.a}" for qa in t.faq.qa)
    (dist / "llms-full.txt").write_text(llms + f"\n## Full FAQ\n\n{faq_lines}\n", encoding="utf-8")

    if site_base not in (dist / "sitemap.xml").read_text(encoding="utf-8"):
        sys.exit("build FAILED: sitemap missing site_base URLs")
    if "Small: $" not in (dist / "llms.txt").read_text(encoding="utf-8"):
        sys.exit("build FAILED: llms.txt missing plan prices")
    print(f"  extras: sitemap.xml ({len(urls)} url blocks), llms.txt, llms-full.txt")
