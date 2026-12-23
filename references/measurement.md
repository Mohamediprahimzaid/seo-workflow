# SEO Measurement Reference (GSC & GA4)

## Contents
1. [Strict Real-Numbers-Only Protocol](#1-strict-real-numbers-only-protocol)
2. [Google Search Console (GSC) Analysis](#2-google-search-console-gsc-analysis)
3. [GA4 Organic Search Analysis](#3-ga4-organic-search-analysis)
4. [Before-and-After Comparison Methodology](#4-before-and-after-comparison-methodology)

---

## 1. Strict Real-Numbers-Only Protocol

Apply these verification rules to every measurement deliverable:
- **Mandatory provenance**: Every number reported MUST state its **source** (GSC property or GA4 property), **exact date range**, and **applied filters** (country, device, page pattern, query regex, channel group).
- **Zero fabrication**: Never estimate missing traffic, search volume, CTR curves, revenue, or future percentage gains. If a metric is missing from the provided exports or screenshots, explicitly state `Not available in provided data` and specify which exact GSC/GA4 export is needed to answer it.
- **Show raw + relative deltas**: Whenever reporting percentage change, always show the exact pre and post raw numbers alongside the absolute delta and percentage delta (e.g., `120 -> 168 clicks (+48, +40.0%)`). Flag small-sample denominators where percentage swings are noisy.
- **Use Python / `bc` for all calculations**: Never compute sums, CTR, weighted average position, or percentage deltas mentally when analyzing CSV/Excel exports.

## 2. Google Search Console (GSC) Analysis

When inspecting user-provided GSC exports or data, segment systematically rather than relying on sitewide totals:

| GSC Report | What to Check | Diagnostic Questions |
| --- | --- | --- |
| **Performance — Queries** | Brand vs. Non-brand split (regex filter on brand variations in AR & EN). | Did growth/drop come from branded demand or non-branded organic visibility? |
| **Performance — Pages** | Group by template/directory (`/products/`, `/categories/`, `/blog/`, `/ar/`, `/en/`). | Which exact page templates drove the clicks/impressions shift? |
| **Performance — Query x Page** | Check queries returning 2+ URLs. | Are pages cannibalizing each other or did Google swap canonicals? |
| **Performance — Country & Device** | Separate mobile vs. desktop and core markets (e.g., SA, EG, AE). | Is a drop isolated to mobile (UX/CWV/mobile template) or one country (`hreflang`)? |
| **Performance — Search Appearance** | Product snippets, Merchant listings, Videos, Rich results. | Did structured data eligibility change impressions or CTR? |
| **Page Indexing** | `Indexed` vs. `Not indexed` breakdown (`Crawled - currently not indexed`, `Discovered - currently not indexed`, `Duplicate without user-selected canonical`, `Alternate page with proper canonical`, `Soft 404`, `Blocked by robots.txt`, `Excluded by noindex`). | Are core pages excluded, or is crawl budget wasted on parameter/junk URLs? |
| **Sitemaps & CWV** | Submitted vs. indexed sitemap URLs; Good/Needs Improvement/Poor URL groups on mobile and desktop. | Are valid sitemap URLs being indexed? Are field CWV issues affecting whole templates? |

Remember GSC metric mechanics:
- **Average Position** is impression-weighted and can *appear* to worsen when a page starts ranking for many new long-tail queries on page 2–3 (while total clicks and impressions grow). Always read Position together with Impressions and Clicks.
- **GSC vs. GA4 mismatch is normal**: GSC counts Google Search clicks (user-based, no cookie consent loss, canonical URL attribution); GA4 counts sessions/users (affected by ad blockers, consent banners, redirects stripping referrer, and landing page URL with parameters). Never treat them as directly interchangeable.

## 3. GA4 Organic Search Analysis

Verify GA4 setup before trusting numbers:
- **Channel isolation**: Filter by `Session default channel group = Organic Search` (or `Session source / medium = google / organic`). Verify GBP UTM links use `utm_medium=organic` (or custom mapping) so they are not misclassified as `Unassigned` or `Referral`.
- **Key organic reports**:
  - `Landing page + query string` (filtered to Organic Search): `Sessions`, `Engaged sessions`, `Engagement rate`, `Key events` (formerly Conversions), `Total revenue` / `Ecommerce purchases` (for WooCommerce/Salla/Zid/custom stores).
  - Cross-check e-commerce tracking integrity: confirm `purchase` events and currency/value fire properly (flag missing tracking or self-referrals from payment gateways like Moyasar, Tap, Tabby, Tamara, Paymob, Fawry inflating or stealing organic attribution).
- **Attribution caution**: Note whether reported conversions use data-driven vs. last-click attribution and check conversion lag when evaluating recent periods.

## 4. Before-and-After Comparison Methodology

Follow this protocol whenever measuring the real impact of an SEO change (technical fix, migration, metadata rewrite, content refresh, internal linking rollout):

1. **Anchor to an exact change log**: Record the exact deployment date(s), the exact list of changed URLs (test set), and what changed.
2. **Select clean, equal-length windows**:
   - Compare equal day counts covering full weeks (e.g., 28 days pre vs. 28 days post, or 90 days pre vs. 90 days post) to eliminate weekday/weekend skew (critical in MENA markets where Fri–Sat weekends shift traffic).
   - Exclude the deployment/rollout transition buffer (e.g., 7–14 days for Google recrawl/reindexing) when measuring steady-state post-change performance, and state the excluded window transparently.
3. **Check confounders before attributing causality**:
   - **Seasonality**: Compare year-over-year (YoY) when historical data exists (account for shifting Hijri calendar events like Ramadan and Eid, plus White Friday/National Day sales).
   - **Control group**: Compare the changed URLs against an unchanged control group of similar templates on the same site over the exact same dates. If both moved identically, the shift is likely sitewide/market-driven rather than caused by the edit.
   - **Google algorithm updates**: Cross-check official Google Search Status Dashboard dates (`status.search.google.com`) for core updates, spam updates, or indexing incidents overlapping the window.
   - **External factors**: Check paid campaign pauses, stockouts, pricing changes, or tracking tag breaks.
4. **Report structure**:
   - State scope, exact Pre window, Post window, excluded buffer, data source(s), and known confounders.
   - Present a clean comparison table (`Metric | Pre | Post | Abs Delta | % Delta`) split by Test Set vs. Control Set (when available) and Brand vs. Non-brand.
   - Follow with numbered findings (URL/segment, observed evidence, impact mechanism, priority, next action) — never claiming guaranteed causation where confounders exist.
