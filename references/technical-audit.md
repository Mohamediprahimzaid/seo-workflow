# Technical SEO Audit Reference

## Contents
1. [Crawling & Indexing](#1-crawling--indexing)
2. [robots.txt](#2-robotstxt)
3. [XML Sitemaps](#3-xml-sitemaps)
4. [Canonicals](#4-canonicals)
5. [Redirects & 404s](#5-redirects--404s)
6. [hreflang & Multilingual Setups (Arabic & English)](#6-hreflang--multilingual-setups-arabic--english)
7. [Core Web Vitals & Page Speed](#7-core-web-vitals--page-speed)
8. [Structured Data](#8-structured-data)

---

## 1. Crawling & Indexing

Start every technical audit by running `scripts/audit_url.py` on representative templates (home, core landing/category, product/article, paginated page, filtered URL, 404 test URL) with `--check-site`.

Inspect and cross-check:
- **HTTP status codes**: Indexable URLs must return `200 OK`; non-existent URLs must return genuine `404` or `410` (never `200 OK` with an error message — soft 404).
- **Indexation directives**: Check both `<meta name="robots">` / `<meta name="googlebot">` and HTTP `X-Robots-Tag`. Flag unintentional `noindex`, `none`, or conflicting directives (e.g., `noindex` URLs still listed in XML sitemaps or receiving strong internal links).
- **Rendering gaps**: Compare raw HTML (`audit_url.py`) against rendered DOM in a browser on JS-heavy custom sites. Flag critical content, internal `<a href>` links, canonicals, or schema that appear only after client-side JS or fail to render.
- **Crawl traps**: Look for unbounded parameter combinations (filters, sort orders, session IDs, search result pages, calendar URLs) generating infinite crawlable URLs.
- **HTTPS & host canonicalization**: Verify `http://`, `https://`, `www`, and non-`www` resolve in a single `301`/`308` hop to one canonical host, and check trailing-slash consistency.

## 2. robots.txt

Verify directly at `https://<host>/robots.txt` against Google Search Central rules:
- **Crawling vs. indexing**: `robots.txt` blocks crawling, not indexing. A disallowed URL can still appear in Google as a URL-only result if linked externally. To guarantee deindexing, allow crawling and serve `noindex` (meta or `X-Robots-Tag`), or require authentication.
- **Unsupported directives in Googlebot**: Flag `Noindex:` and `Crawl-delay:` in `robots.txt` — Google ignores both (note: some hosted dashboards like Zid still mention them in editor help).
- **Never block critical rendering assets**: Ensure CSS, JS, and fonts needed for rendering are not disallowed.
- **No accidental sitewide blocks**: Check for `Disallow: /` left over from staging or a store-visibility toggle.
- **Sitemap declaration**: Confirm absolute `Sitemap:` URLs point to live `200 OK` canonical sitemap endpoints.

## 3. XML Sitemaps

Verify every sitemap declared in `robots.txt` and GSC:
- **Clean URLs only**: Sitemaps must contain only canonical, `200 OK`, indexable URLs — never `3xx` redirects, `4xx`/`5xx` errors, `noindex` pages, or non-canonical parameter variants.
- **Protocol limits**: Max 50,000 URLs or 50 MB uncompressed per sitemap file; split cleanly via a `<sitemapindex>` when larger.
- **`<lastmod>` honesty**: Per Google Search Central, Google uses `<lastmod>` only when it is consistently accurate (reflecting significant page updates). Ignore `<priority>` and `<changefreq>` — Google ignores them.
- **Coverage parity**: Compare live templates (categories, products, articles, bilingual versions) against sitemap entries to surface missing sections (e.g., single-language Salla stores omitting English links).

## 4. Canonicals

Inspect HTML `<link rel="canonical">` and HTTP `Link: <...>; rel="canonical"`:
- **Self-referencing canonicals**: Every indexable page should carry one absolute, self-referencing canonical URL matching protocol, host, path, and trailing slash.
- **Single clear signal**: Flag multiple conflicting canonicals (e.g., theme + SEO plugin emitting two tags, or HTTP header differing from HTML tag), relative canonicals, canonicals pointing to `3xx`/`4xx`/`5xx`, or canonicals pointing to a `noindex` URL.
- **Signal alignment**: Remember `rel="canonical"` is a strong hint, not an absolute directive. Align canonicals with internal links, XML sitemaps, redirects, and `hreflang`.
- **Pagination rule**: Paginated pages (`?page=2`, `/page/2/`) must self-canonicalize — never canonicalize page 2+ back to page 1.

## 5. Redirects & 404s

Inspect redirect chains hop-by-hop:
- **Permanent vs. temporary**: Use `301` or `308` for permanent URL moves; flag `302`/`307` used on permanent migrations or host/HTTPS canonicalization.
- **Chains & loops**: Collapse redirect chains (`A -> B -> C`) to a single hop (`A -> C`) and update internal links and sitemaps to point directly to the final `200 OK` URL. Resolve redirect loops immediately (`P0`).
- **404 vs. 410**: Return `404` (or `410` for intentionally removed pages with no replacement) when no equivalent page exists. Never bulk-redirect unrelated expired URLs to the homepage — Google treats mass homepage redirects as soft 404s.
- **Internal 404s**: Fix or remove internal links pointing to `404`/`410` targets.

## 6. hreflang & Multilingual Setups (Arabic & English)

Verify every bilingual or multi-regional site directly in HTML, HTTP headers, or XML sitemaps:
- **Valid ISO codes**: Use ISO 639-1 language codes (`ar`, `en`) and optional ISO 3166-1 Alpha-2 region codes (`ar-SA`, `ar-EG`, `ar-AE`, `en-SA`). Flag invalid codes like `ar-KSA`, `en-UK` (should be `en-GB`), or underscore separators (`ar_SA`).
- **Bidirectional (reciprocal) confirmation**: Every page in an `hreflang` cluster must reference itself and every alternate, and each alternate must link back. Unreciprocated tags are ignored by Google.
- **Canonical alignment**: Every URL in an `hreflang` annotation must be the canonical `200 OK` indexable version. Never pair `hreflang` with a canonical pointing to another language version.
- **`x-default`**: Include `x-default` for language-selector homepages or the global fallback URL.
- **Arabic RTL & HTML attributes**: Check `<html lang="ar" dir="rtl">` on Arabic pages and `<html lang="en" dir="ltr">` on English pages. Verify separate indexable URLs per language (subfolders like `/ar/` and `/en/`, subdomains, or ccTLDs) — never switch languages solely via cookies/JS on the same URL.
- **URL slug discipline**: Arabic UTF-8 slugs are valid in Google Search (percent-encoded in raw logs/exports; keep them concise and consistent). Avoid mixing arbitrary random IDs with unmaintained duplicates.

## 7. Core Web Vitals & Page Speed

Follow Google Search Central's official Core Web Vitals thresholds (75th percentile of real-user field visits):
- **LCP (Largest Contentful Paint)**: Good `<= 2.5s`, Needs Improvement `<= 4.0s`, Poor `> 4.0s`.
- **INP (Interaction to Next Paint)**: Good `<= 200ms`, Needs Improvement `<= 500ms`, Poor `> 500ms`. (Replaced FID in March 2024.)
- **CLS (Cumulative Layout Shift)**: Good `<= 0.1`, Needs Improvement `<= 0.25`, Poor `> 0.25`.

Evidence rules for speed audits:
- **Field vs. lab**: Always distinguish real-user field data (CrUX / PageSpeed Insights field section / GSC CWV report) from synthetic lab runs (Lighthouse). Never invent CWV numbers or claim a page fails CWV without measured data.
- **Observable HTML causes you CAN verify directly**:
  - LCP hero image wrongly given `loading="lazy"`, missing `fetchpriority="high"`, oversized unoptimized format, or render-blocking CSS/JS.
  - CLS caused by images without explicit `width`/`height` attributes, dynamically injected banners/cookie bars, or Arabic webfonts (`Cairo`, `Tajawal`, `IBM Plex Sans Arabic`, `Almarai`) loading without `font-display: swap` and metric-compatible fallback sizing.
  - INP pressure from heavy third-party tag managers, chat widgets, and excessive JS hydration.

## 8. Structured Data

Inspect JSON-LD blocks (Google's recommended format) directly from the page and validate against Schema.org and Google Search Central Rich Results documentation:
- **Parity with visible content**: Structured data must accurately describe content visible to users on the page. Never mark up hidden reviews, fake ratings, or unshown FAQs.
- **Syntax & required properties**: Flag JSON parse errors, missing required properties, mismatched currencies/prices/availability on `Product`/`Offer`, or broken `@id`/URLs.
- **Priority types by site**:
  - Sitewide: `Organization` / `WebSite`, `BreadcrumbList`.
  - E-commerce: `Product` (with `Offer` — `price`, `priceCurrency`, `availability`, `url`; `AggregateRating` / `Review` only when real reviews exist on-page; `MerchantReturnPolicy` / `shippingDetails` when applicable).
  - Editorial: `Article` / `BlogPosting` (`headline`, `author`, `datePublished`, `dateModified`, `image`).
  - Local: `LocalBusiness` (or specific subtype) matching exact NAP, `geo`, `openingHoursSpecification`.
  - `FAQPage` caveat: Per Google's August 2023 update, FAQ rich results are restricted primarily to well-known authoritative government and health sites; do not sell `FAQPage` schema as a guaranteed SERP feature for commercial sites.
