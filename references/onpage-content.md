# On-Page & Content SEO Reference

## Contents
1. [Titles & Meta Descriptions (English & Arabic)](#1-titles--meta-descriptions-english--arabic)
2. [Heading Structure](#2-heading-structure)
3. [Keyword Mapping & Search Intent](#3-keyword-mapping--search-intent)
4. [Internal Linking](#4-internal-linking)
5. [Duplicate & Competing Pages (Cannibalization)](#5-duplicate--competing-pages-cannibalization)
6. [Content Briefs in Arabic & English](#6-content-briefs-in-arabic--english)

---

## 1. Titles & Meta Descriptions (English & Arabic)

Inspect `<title>` and `<meta name="description">` directly from live HTML before recommending edits.

- **Title tag standards**:
  - One unique, descriptive `<title>` per indexable URL; place the primary topic/keyword near the front and keep brand separation clean (`Primary Topic | Brand` or `Primary Topic - Brand`).
  - Practical display guidelines (approximate pixel width ~580–600px on desktop; Google truncates by pixel width, not fixed character count):
    - **English**: ~50–60 characters.
    - **Arabic**: ~45–60 characters (connected Arabic glyphs vary by font; verify natural phrasing without awkward mid-word truncation).
  - Avoid Google title-rewrite triggers: keyword stuffing, boilerplate identical titles across categories/pages, missing `<title>`, or mismatch with the visible `H1`.
- **Meta description standards**:
  - Unique per priority page, summarizing value proposition and intent clearly to support CTR (not a direct ranking signal, per Google Search Central).
  - Practical length: ~120–155 characters (English and Arabic) so key value appears before mobile/desktop truncation.
  - Flag missing, duplicate, auto-generated junk snippets (e.g., cookie notices or raw specs), or keyword lists.

## 2. Heading Structure

Audit the rendered heading tree (`H1`–`H3`, plus `H4` where relevant):
- **Single clear `H1`**: Use one primary `H1` describing the page's core topic and aligned with the `<title>` and search intent.
- **No decorative headings**: Flag themes that wrap the site logo, navbar items, cart drawers, sidebar widgets, or footer headings in `H1`/`H2` (very common in WordPress/WooCommerce, Salla, and Zid themes).
- **Logical hierarchy**: Nest `H2` sections and `H3` subsections cleanly without skipping levels (`H1 -> H4`) solely for visual font sizing (style with CSS instead).
- **Scannable Arabic headings**: Prefer clear, direct Modern Standard Arabic (or deliberate regional phrasing when matching local commercial intent) over literal English translations.

## 3. Keyword Mapping & Search Intent

Never invent search volume or keyword difficulty. Clearly label the data source for every keyword metric (GSC query export, Ahrefs, Keyword Planner, or "qualitative SERP/site observation — volume not measured").

- **Classify search intent per query cluster**:
  - **Informational**: definitions, how-to guides, comparisons (`كيف...`, `ما هو...`, `الفرق بين...`).
  - **Commercial investigation**: best-of lists, reviews, model comparisons (`أفضل...`, `مراجعة...`, `أسعار...`).
  - **Transactional**: buy/order/book pages, store categories, products (`شراء...`, `متجر...`, `اطلب...`).
  - **Navigational**: brand, login, branch, or specific site queries.
- **One primary intent per URL**: Map each distinct intent cluster to one target URL (existing or planned). Verify intent against live SERP composition (what page types Google actually returns: categories, products, guides, local packs).
- **Arabic-specific keyword nuances**:
  - Account for regional vocabulary differences across target markets (e.g., Saudi/Gulf vs. Egyptian vs. Levantine terms for the same product — such as `جوال` vs. `موبايل`, `شماغ` vs. `غترة`, `كنب` vs. `أنتريه`). Map to the actual market the client serves.
  - Account for common Arabic orthographic variants users type (alef forms `أ/إ/آ/ا`, ta marbuta vs. ha `ة/ه`, ya vs. alef maqsura `ي/ى`, definite article `الـ`). Write clean, standard Arabic in published copy while recognizing Google normalizes most orthographic variants and checking live SERPs when ambiguity exists.
- **Keyword Map columns**: `Cluster`, `Primary Query`, `Secondary Queries`, `Intent`, `Target URL`, `Page Type`, `Status (Keep / Optimize / Consolidate / Create)`, `Metric Source` (real source or `Not measured`).

## 4. Internal Linking

Inspect internal links directly on the site and prioritize structural leverage:
- **Anchor text**: Use descriptive, natural anchors reflecting the target page's topic. Flag generic anchors (`اقرأ المزيد`, `اضغط هنا`, `Read more`, `Click here`) on important contextual links.
- **Click depth & orphan pages**: Core commercial and pillar pages should sit within 3 clicks of the homepage. Flag orphan pages (in sitemap or GSC but with zero internal links from crawlable HTML).
- **Direct canonical targets**: Internal links must point directly to the final `200 OK` canonical URL (no internal links hitting `301`/`302` redirects or `404`s).
- **Contextual placement**: Links inside main body copy carry stronger contextual clarity than repetitive footer/tag-cloud links. Avoid stuffing dozens of identical-anchor links on a single page.
- **Bilingual sites**: Keep internal links within the same language tree (`/ar/` -> `/ar/`, `/en/` -> `/en/`); link across languages only via the language switcher and `hreflang`.

## 5. Duplicate & Competing Pages (Cannibalization)

Diagnose cannibalization using real evidence — never guess from titles alone:
1. Check **GSC Performance** (filter by query -> `Pages` tab) to verify whether 2+ URLs receive split impressions/clicks or alternate ranking over time for the same query.
2. Check **live site crawl / `site:domain.com "topic"`** to find overlapping categories, tags, filter URLs, or duplicate blog posts targeting identical intent.

Resolution matrix:
- **Same intent, one clear winner**: Merge the strongest unique content into the primary URL, `301` redirect the weaker URL(s) to the winner, and update internal links & sitemap.
- **Same content, duplicate technical URLs (parameters/print/uppercase)**: Fix canonicals, internal links, and parameter handling (see `references/technical-audit.md` and `references/ecommerce-seo.md`).
- **Distinct intents overlapping loosely** (e.g., informational buying guide vs. transactional category page): Sharpen differentiation — tune the guide to informational queries and link prominently from the guide into the commercial category page.
- **WordPress/WooCommerce tag bloat**: Check `/tag/` and `/product-tag/` archives that duplicate categories or posts; consolidate or `noindex` thin tag archives and prune internal tag links.

## 6. Content Briefs in Arabic & English

Use the bundled templates relative to this skill directory:
- English briefs: `templates/content-brief-en.md`
- Arabic briefs: `templates/content-brief-ar.md`

Brief quality rules:
- Ground topic scope and competing angles in live SERP inspection and the client's real product/service offerings.
- List only verified metrics (or explicitly write `Not measured` / `غير مقاس`) — never fill a brief with fabricated monthly search volumes or word-count myths.
- Specify target URL slug, exact search intent, target audience/market (e.g., KSA, Egypt, UAE, global EN), recommended `<title>` and `<meta description>`, structured `H1`/`H2`/`H3` outline, required factual/E-E-A-T proof points, mandatory internal links (both outbound from the new page and inbound from existing pages), and appropriate JSON-LD schema type.
