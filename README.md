# SEO Workflow Skill

A full-stack SEO operating procedure: technical audits, on-page and content (Arabic and English), e-commerce SEO, local SEO, GSC/GA4 measurement, and publishing Arabic content at scale.

Built for real client work where every finding has to be provable.

## What is inside

| Path | What it is |
| --- | --- |
| `SKILL.md` | The operating procedure: non-negotiable rules, priority rubric (P0–P3), findings format, and routing to the right reference for each work area |
| `references/technical-audit.md` | Crawling and indexing, `robots.txt`, sitemaps, canonicals, redirects and 404s, `hreflang` and multilingual setups, Core Web Vitals, structured data |
| `references/onpage-content.md` | Titles and meta descriptions, heading structure, keyword mapping and search intent, internal linking, duplicate and competing pages |
| `references/ecommerce-seo.md` | Category and product pages, faceted navigation, pagination, out-of-stock handling for WooCommerce, Salla, Zid and custom stores |
| `references/local-seo.md` | Google Business Profile, local landing pages, NAP consistency in Arabic and English |
| `references/measurement.md` | Search Console and GA4 analysis, before-and-after comparisons, real numbers only |
| `references/publishing-at-scale.md` | Arabic content pipeline, article structure, internal link planning across many articles |
| `scripts/audit_url.py` | Live URL inspector (Python 3 standard library only, UTF-8 safe for Arabic): status codes, redirect chains, canonicals, `hreflang`, titles, meta, headings, JSON-LD, links, image alt text, sitemap and `robots.txt` checks |
| `templates/content-brief-ar.md` | Arabic content brief template |
| `templates/content-brief-en.md` | English content brief template |

## Rules it enforces on every answer

1. **Evidence only** — every finding comes from the inspected site (live HTTP response, HTML, `robots.txt`, sitemap) or an official source. Unverified gaps are stated as gaps.
2. **No invented numbers** — no search volume, traffic, CTR, Core Web Vitals scores or projected lift unless measured, with source and date range.
3. **No ranking promises** — impact is described as the SEO mechanism affected, never a guaranteed position or traffic figure.
4. **Numbered findings** — every item carries the URL, the issue and evidence, the impact, a priority (`P0 Critical` to `P3 Low`) and a concrete fix.
5. **Supported platforms** — WooCommerce, Salla, Zid and custom stores. No Shopify advice.

## Running the audit script

```bash
python3 scripts/audit_url.py "https://example.com" --check-site
```

Options: pass several URLs or `--file urls.txt`; `--check-site` also reads `robots.txt` and samples XML sitemaps; `--format json --output report.json` for machine-readable output.

The script reads the initial HTTP response, not a JavaScript-rendered DOM. Core Web Vitals field data comes from PageSpeed Insights, CrUX or Search Console, never from HTML alone.
