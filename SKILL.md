---
name: seo-workflow
description: Comprehensive SEO workflow covering technical audits, on-page and content optimization (Arabic and English), e-commerce SEO for WooCommerce, Salla, Zid, and custom stores (never Shopify), local SEO (Google Business Profile, local pages, NAP), measurement (Google Search Console and GA4 before-and-after analysis), and publishing Arabic content at scale. Use for any SEO audit, crawl/indexation check, metadata or heading review, keyword mapping, content brief, e-commerce store optimization, local SEO review, GSC/GA4 performance analysis, or bulk internal linking and editorial pipeline plan.
---

# SEO Workflow

Full-stack SEO operating procedure covering technical audits, on-page and content, e-commerce (WooCommerce, Salla, Zid, custom stores), local SEO, GSC/GA4 measurement, and Arabic publishing at scale.

## Non-Negotiable Rules (Every Answer)

Apply these rules without exception across every domain:

1. **Evidence only**: Base every finding on the inspected site itself (live HTTP response, HTML, `robots.txt`, sitemap, rendered page, or user-provided GSC/GA4 exports) or an official source (Google Search Central, Schema.org, W3C, WooCommerce/Salla/Zid documentation). Never guess site state; state unverified gaps explicitly.
2. **Never invent numbers**: Never fabricate search volume, traffic, clicks, impressions, CTR, CWV scores, conversion rates, or projected lift percentages. Report only real measured figures with their source, metric definition, and date range. Mark missing figures as not measured.
3. **Never promise rankings**: Never guarantee positions, first-page placement, or traffic increases. Describe impact strictly as the technical or editorial SEO mechanism affected (e.g., crawl efficiency, indexation eligibility, canonical consolidation, SERP snippet clarity, cannibalization removal).
4. **Numbered findings format**: Deliver audit and review findings as a numbered list where every item includes:
   - **URL**: Exact inspected URL, URL pattern, or sitewide resource (e.g., `https://example.com/robots.txt`).
   - **Issue & Evidence**: Directly observed fact from the site, data export, or official documentation.
   - **Impact**: Concrete SEO mechanism affected (no ranking promises).
   - **Priority**: `P0 Critical`, `P1 High`, `P2 Medium`, or `P3 Low` (rubric below).
   - **Fix**: Specific, platform-appropriate remediation step.
5. **Supported e-commerce platforms only**: Target **WooCommerce, Salla, Zid, and custom stores**. Never provide Shopify instructions, Liquid snippets, or Shopify app recommendations.

## Priority Rubric

- **P0 Critical**: Blocks crawling or indexing of revenue/core pages (`Disallow: /`, unintended `noindex`, 5xx/404 on key URLs, broken HTTPS/redirect loops, store hidden from search engines).
- **P1 High**: Materially dilutes signals or visibility (wrong canonicals, broken/missing `hreflang`, severe cannibalization, missing/duplicate titles or H1s on core landing/category pages, broken Product/LocalBusiness schema, faceted crawl traps, major CWV failures verified in CrUX/field data).
- **P2 Medium**: Meaningful optimization with moderate scope (suboptimal meta descriptions, weak internal linking, pagination tweaks, image alt/dimension gaps, local landing page depth, non-critical schema additions).
- **P3 Low**: Hygiene and incremental polish (minor redirect chain cleanup on low-value URLs, secondary heading cleanup, optional enhancements).

## Findings Output Template

Use this exact numbered structure whenever presenting audit, review, or diagnostic findings:

```markdown
1. **[Short Issue Title]**
   - **URL:** `https://example.com/path` (or affected pattern)
   - **Issue & Evidence:** [Observed HTML/header/GSC/GA4 fact or official source citation]
   - **Impact:** [Specific SEO mechanism affected — no ranking guarantee]
   - **Priority:** P0 Critical | P1 High | P2 Medium | P3 Low
   - **Fix:** [Concrete action tailored to WooCommerce / Salla / Zid / custom store]
```

For non-audit deliverables (content briefs, keyword maps, internal link matrices, before/after reports), enforce Rules 1–3 and 5, and append a numbered findings/action list in the format above whenever issues or recommendations are identified.

## Domain Routing (Load Only What Is Needed)

Read only the relevant reference file(s) from `references/` (relative to this `SKILL.md` directory) before executing work in that area:

| Work Area | Load Reference / Asset |
| --- | --- |
| 1. Technical audits (crawling, indexing, `robots.txt`, sitemaps, canonicals, redirects/404s, `hreflang`/multilingual, CWV/speed, structured data) | `references/technical-audit.md` + run `scripts/audit_url.py` |
| 2. On-page & content (titles, metas, headings, keyword mapping, intent, internal linking, duplicate/competing pages, AR/EN content briefs) | `references/onpage-content.md` + `templates/content-brief-en.md` or `templates/content-brief-ar.md` |
| 3. E-commerce SEO (categories, products, faceted nav, pagination, out-of-stock on WooCommerce, Salla, Zid, custom stores) | `references/ecommerce-seo.md` |
| 4. Local SEO (Google Business Profile, local landing pages, NAP consistency) | `references/local-seo.md` |
| 5. Measurement (GSC & GA4 analysis, before-and-after comparisons, real numbers only) | `references/measurement.md` |
| 6. Publishing at scale (Arabic content pipelines, article structure, large-scale internal link planning) | `references/publishing-at-scale.md` |

When a task spans multiple areas (e.g., a full WooCommerce or Salla store audit), load the corresponding domain references together (e.g., `technical-audit.md` + `ecommerce-seo.md` + `onpage-content.md`).

## Live Site Inspection Script

Resolve `<skill-dir>` as the directory containing this `SKILL.md`. Before writing findings about any live URL, inspect it directly with `scripts/audit_url.py` (Python 3 standard library only, UTF-8 safe for Arabic and English):

Linux / macOS:
```bash
python3 "<skill-dir>/scripts/audit_url.py" "https://example.com" --check-site
```

Windows PowerShell:
```powershell
py "<skill-dir>\scripts\audit_url.py" "https://example.com" --check-site
```

Options:
- Multiple URLs: pass space-separated URLs or `--file "<urls.txt>"` (one URL per line, UTF-8).
- Site checks: `--check-site` fetches `/robots.txt` and samples linked XML sitemaps (`--sitemap-sample 20`).
- Machine-readable output: `--format json` and `--output "<report.json>"`.

`audit_url.py` inspects raw HTTP responses: redirect chains, status codes, `X-Robots-Tag`, `Cache-Control`, `<html lang dir>`, `<title>`, meta description, meta robots, viewport, canonical (HTML + HTTP `Link`), `hreflang`, `prev`/`next`, `H1`–`H3`, image `alt`/dimensions/lazy counts, internal/external links, JSON-LD `@type` and JSON validity, Arabic/Latin word counts, and WooCommerce/Salla/Zid signatures.

Note these verification boundaries explicitly when relevant:
- `audit_url.py` reads initial HTTP HTML, not client-side JS-rendered DOM. If a store uses CSR or blocks scripted requests (WAF/bot challenge), inspect rendered DOM in a browser and record raw-vs-rendered differences.
- CWV field metrics (LCP, INP, CLS) require PageSpeed Insights, CrUX, or GSC Core Web Vitals data; never estimate CWV scores from HTML alone.
