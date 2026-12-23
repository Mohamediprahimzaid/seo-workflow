# E-Commerce SEO Reference

**Supported platforms ONLY: WooCommerce, Salla, Zid, and custom stores. Never provide Shopify advice, Liquid templates, or Shopify app recommendations.**

## Contents
1. [Category & Brand Pages](#1-category--brand-pages)
2. [Product Pages](#2-product-pages)
3. [Faceted Navigation & Filter Parameters](#3-faceted-navigation--filter-parameters)
4. [Pagination](#4-pagination)
5. [Out-of-Stock (OOS) Handling](#5-out-of-stock-oos-handling)
6. [Platform Playbooks (WooCommerce, Salla, Zid, Custom)](#6-platform-playbooks-woocommerce-salla-zid-custom)

---

## 1. Category & Brand Pages

Category and brand pages usually capture the highest-value commercial/transactional queries. Audit directly:
- **Intent & layout**: Place the `H1`, short helpful intro (1–3 concise lines), subcategory links, and product grid above the fold. Place longer buying guidance or FAQs below the product grid so shoppers are not pushed down the page.
- **Unique metadata & copy**: Eliminate boilerplate auto-generated titles and empty category templates. Avoid bloated keyword-stuffed SEO text walls that add no buying value.
- **Subcategory taxonomy**: Mirror how buyers actually search (product type, key use case, brand, gender/audience). Avoid creating empty or 1-product categories that produce thin pages.
- **Internal cross-linking**: Link cleanly between parent categories, child subcategories, top brands, and relevant buying guides.

## 2. Product Pages

Audit live product templates for:
- **Unique product copy**: Flag manufacturer/supplier copy pasted verbatim across dozens of stores. Highlight specs, compatibility, dimensions, warranty, delivery/returns, and real buyer questions.
- **Variant consolidation**: Keep color/size/capacity variants on a single canonical product URL (switched via parameters or UI) unless a specific variant has distinct standalone search demand and unique copy/images.
- **Product structured data**: Validate `Product` JSON-LD against visible page state: `name`, `image`, `description`, `sku`/`gtin`/`mpn` (when available), `brand`, `offers` (`price`, `priceCurrency`, `availability`, `url`), and `aggregateRating`/`review` only when genuine reviews are visible on the page.
- **Product media**: Descriptive `alt` text (product name + distinguishing attribute, e.g., color/angle), proper aspect-ratio `width`/`height`, WebP/AVIF compression, and never lazy-load the primary above-the-fold hero product image.

## 3. Faceted Navigation & Filter Parameters

Faceted filters (price range, color, size, brand, rating, sort order) are the #1 source of e-commerce crawl bloat and duplicate indexation.

Decision framework:
1. **Never index**: Sort orders (`?orderby=price`, `?sort=newest`), display counts (`?per_page=48`), price sliders, in-stock toggles, multi-filter combinations (2+ attributes combined arbitrarily), and add-to-cart/session parameters (`?add-to-cart=`, `?utm_`).
2. **Selectively index as clean static pages**: Only single-attribute facets with verified commercial demand (e.g., `Brand + Category` or `Type + Material`) — give them clean static URLs, unique `title`/`H1`/intro, self-referencing canonicals, and include them in the XML sitemap.
3. **Technical controls**:
   - Prefer preventing crawl of useless parameter combinations (consistent parameter blocking in `robots.txt` for non-value params, or non-crawlable JS filter controls where appropriate), while ensuring already-indexed junk URLs are deindexed via `noindex, follow` before blocking in `robots.txt` (remember: blocking in `robots.txt` prevents Google from seeing `noindex`).
   - Do not rely solely on `rel="canonical"` to solve massive crawl-budget traps — Google still crawls canonicalized filter URLs repeatedly.

## 4. Pagination

Follow Google Search Central's current pagination guidance:
- **Self-referencing canonicals**: Every paginated URL (`/page/2/`, `?page=2`) MUST canonicalize to itself — **never** canonicalize page 2+ to page 1 (that signals Google to drop products listed only on deeper pages).
- **Crawlable links**: Expose standard `<a href="...">` links to sequential pages. If using infinite scroll or "Load more" buttons, pair them with real paginated URLs and `<a href>` fallbacks.
- **Keep page 2+ indexable** (do not `noindex` pagination unless a deliberate View-All canonical strategy is verified and fast) so Google continues crawling and passing link equity to deeper products.
- **Do not rely on `rel="prev"`/`rel="next"`** as a Google indexing signal (Google confirmed it no longer uses them), though harmless to leave if already clean.
- **Category copy**: Display long category descriptions only on page 1 to avoid repeating identical text across every paginated URL.

## 5. Out-of-Stock (OOS) Handling

Choose the exact action based on product lifecycle:

| Scenario | HTTP Status | Schema & Page Action |
| --- | --- | --- |
| **Temporarily out of stock** (will restock) | Keep `200 OK` | Keep page indexed; update `Offer.availability` to `https://schema.org/OutOfStock`; clearly display OOS notice above the fold; add restock notification and links to similar in-stock products; deprioritize visually in category grids. |
| **Permanently discontinued — close replacement exists** | `301` Redirect | Redirect permanently to the closest equivalent product (or parent category only if closely matched); remove old URL from XML sitemap and update internal links. |
| **Permanently discontinued — no replacement, no backlinks/demand** | `404` or `410` | Return genuine `404`/`410`; remove from XML sitemap and internal links; offer helpful category/search navigation on the 404 page. Never bulk-redirect to the homepage (soft 404 risk). |
| **Seasonal recurring products** (e.g., Ramadan/Eid/back-to-school) | Keep `200 OK` | Preserve the URL year-round with updated `OutOfStock` or `PreOrder` status so historical authority is retained. |

## 6. Platform Playbooks (WooCommerce, Salla, Zid, Custom)

Always inspect the live store first to confirm actual rendered HTML, theme output, and plan limitations.

### WooCommerce
- **SEO plugins**: Verify Yoast SEO or Rank Math settings (check for duplicate canonicals/schema if theme also outputs them).
- **Crawl traps to audit**: `?add-to-cart=`, `?orderby=`, `?filter_*`, `?query_type_*`, `?min_price=`, `?max_price=`, `/cart/`, `/checkout/`, `/my-account/`, `/product-tag/`, internal search `/?s=`. Confirm `/cart/`, `/checkout/`, `/my-account/` are `noindex` and exclude useless query parameters cleanly.
- **Permalink structure**: Keep clean product/category URLs; avoid changing permalink bases on live stores without full 1:1 `301` redirect mapping.
- **Product schema**: WooCommerce outputs default `Product` JSON-LD; verify no conflict with Yoast/Rank Math schema graph and check GTIN/brand/review fields.
- **Performance**: Audit plugin bloat, uncached WooCommerce fragments (`wc-ajax=get_refreshed_fragments`), oversized WooCommerce thumbnails, and render-blocking theme builders (Elementor/WPBakery).

### Salla
Based on official Salla documentation (`help.salla.sa`):
- **Global SEO settings**: Dashboard -> `Marketing tools` -> `Search engine optimization` -> General settings (`Home page improvements`, `Sitemap`, `Robots.txt file`).
- **Product SEO**: Product -> `Product data` -> `SEO improvements` (title, custom product link, description).
- **Categories & Brands**: `Services` -> `Store categories` -> `...` -> `SEO improvements`; `Services` -> `Brands` -> `Edit`.
- **Image Alt**: Product card -> `Add image or video` -> `Alt`.
- **Multilingual sitemap caveat (official Salla note)**: The "page link in English" option does **not** appear in Salla's sitemap if the store runs in a single language (e.g., Arabic only). To include English links in the sitemap, enable multiple languages, add English, and populate product names in both Arabic and English.
- **Hosted constraints**: Salla is a hosted SaaS platform (Twilight themes). Never recommend editing `.htaccess`, Nginx, or PHP files. Inspect live rendered canonicals, JSON-LD, pagination, and URL structure (`audit_url.py`) and limit recommendations to Salla dashboard settings, Twilight theme adjustments (where custom theme access exists), Salla Merchant API, or content/taxonomy fixes.

### Zid
Based on official Zid documentation (`help.zid.sa`):
- **Global SEO settings**: Dashboard -> `Online store` -> `SEO` (requires SEO permission; individual cards depend on merchant's plan tier).
- **Check visibility toggle first (`P0` check)**: Verify `Hide store from Search Engines` is OFF (`Search engine indexing is disabled` blocks the entire store).
- **Store pages card**: Controls Arabic & English SEO titles (up to 70 chars) and meta descriptions (up to 320 chars) for `Home`, `All products`, `All categories`, `All brands`, `Blogs`, and `FAQs`, plus the `/sitemap.xml` address.
- **Robots.txt card**: Supports editing/publishing `robots.txt`. **Critical caveat**: Zid's editor lists `Noindex:` and `Crawl-delay:` directives, but **Googlebot ignores both** — never rely on `robots.txt` `Noindex:` for Google deindexing. Always preserve the `Sitemap:` line.
- **Product feeds & `llms.txt`**: Zid provides native product feed links (Google Merchant Center, Meta, TikTok, etc.) and `llms.txt` under `Online store` -> `SEO`. Ensure every product has images and clean titles/prices so Google Merchant Center feeds aren't rejected.
- **Hosted constraints**: Zid is a hosted SaaS platform (Vitrin themes). Never recommend server config edits; verify live rendered HTML (`audit_url.py`) and keep fixes within Zid dashboard fields, Vitrin theme capabilities, and taxonomy/content structure.

### Custom Stores
Full technical control — verify and specify exact server/application implementations:
- **Rendering**: Use SSR or SSG (e.g., Next.js, Nuxt, Laravel, Django, Rails) for all indexable category, brand, product, and editorial pages so initial HTML includes full copy, links, canonicals, `hreflang`, and JSON-LD.
- **URL & routing hygiene**: Enforce strict canonical URL normalization (lowercase, trailing slash, single host/HTTPS) at the edge/server via `301`/`308`; serve true `404`/`410` HTTP statuses on invalid slugs (never SPA fallback `200 OK`).
- **Dynamic sitemaps**: Auto-generate segmented XML sitemaps (`sitemap-categories.xml`, `sitemap-products-1.xml`, `sitemap-articles.xml`) updating `<lastmod>` only on real content/price/availability changes, excluding OOS-removed and non-canonical URLs.
- **Faceted URL architecture**: Whitelist indexable single-facet routes programmatically and enforce `noindex` / crawl rules on arbitrary multi-parameter query combinations.
