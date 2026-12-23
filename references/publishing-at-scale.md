# Publishing at Scale Reference (Arabic Content & Internal Link Planning)

## Contents
1. [Arabic Content Pipeline SOP](#1-arabic-content-pipeline-sop)
2. [Scalable Arabic Article Structure](#2-scalable-arabic-article-structure)
3. [Internal Link Planning Across Many Articles](#3-internal-link-planning-across-many-articles)

---

## 1. Arabic Content Pipeline SOP

Scaling Arabic SEO publishing fails when speed overrides intent uniqueness, editorial accuracy, or technical QA (creating thin "AI-slop" or doorway clusters that trigger `Crawled - currently not indexed`). Run every batch through a gated pipeline:

| Stage | Owner / Check | Exit Gate (Pass Criteria) |
| --- | --- | --- |
| **1. Topic & Intent Clustering** | SEO Strategist | Each planned article maps to one distinct search intent not already covered by an existing URL (checked against live site + GSC export). No duplicate angles. |
| **2. Brief Generation** | SEO Strategist | Completed `templates/content-brief-ar.md` with target market/dialect register, exact URL slug, H2/H3 structure, required factual sources, and planned inbound/outbound internal links. |
| **3. Drafting** | Subject-Aware Arabic Writer | Clear Modern Standard Arabic (MSA / فصحى معاصرة واضحة) with natural regional terms only where commercial intent demands it (e.g., Saudi vs. Egyptian product terminology). Zero literal English calques or filler intros. |
| **4. Editorial & Factual QA** | Editor / SME | All claims, specs, prices, and laws verified against primary/official sources; zero invented stats; natural Arabic punctuation (`،` `؛` `؟`) and consistent numeral convention (standardize `123` or `١٢٣` across the site, never mix randomly inside one paragraph). |
| **5. Technical & RTL QA** | SEO / Publisher | Verified `<html lang="ar" dir="rtl">`, clean slug, unique `<title>` & meta description, single `H1`, proper `H2`/`H3` nesting, compressed WebP images with Arabic `alt` text and `width`/`height`, valid `Article`/`BlogPosting` JSON-LD, and live internal links (both outbound and retroactive inbound links from older articles). |
| **6. Post-Publish Verification** | SEO | Confirm `200 OK`, self-referencing canonical, inclusion in XML sitemap, and monitor GSC indexing & impressions at Day 14, Day 30, and Day 90. |

## 2. Scalable Arabic Article Structure

Standardize reusable structural blocks so large article batches remain consistent, scannable, and genuinely useful on mobile screens:

1. **Direct Answer / Value Intro (2–4 lines)**: Answer the reader's core question or clarify what they will learn immediately. Ban generic filler openings (`في عالم اليوم المتسارع...`, `يُعد موضوع X من أهم المواضيع...`).
2. **Table of Contents (for guides > ~800 words)**: Clean anchor jump links (`#section-id`) helping readers scan on mobile.
3. **Structured H2/H3 Body Sections**:
   - One clear sub-question or decision step per `H2`.
   - Short paragraphs (2–4 lines max on mobile) paired with comparison tables, step-by-step lists, or specification matrices where they clarify choices.
   - Preserve RTL readability when mixing English brand names, model numbers, or code/SKUs (avoid broken bidirectional punctuation).
4. **Commercial / Product Bridge (for store blogs on WooCommerce/Salla/Zid/custom)**: Place contextual links or clean product/category recommendation blocks where the reader naturally transitions from learning to buying — without turning an informational article into a hard-sell landing page.
5. **Concise Summary & Real FAQs**: Include 3–5 genuinely asked follow-up questions with direct 2–3 sentence answers (avoid padding with obvious questions just to inflate length).
6. **Author & Freshness Signals**: Display real author/editorial attribution, visible publication/last-updated date matching `datePublished`/`dateModified` in `Article` JSON-LD, and cited official sources where factual claims appear.

## 3. Internal Link Planning Across Many Articles

When managing dozens or hundreds of articles, plan internal links as a structured graph before publishing rather than ad-hoc at the end.

### Hub-and-Spoke (Topic Cluster) Architecture
- **Commercial Money Pages** (store categories, service pages, flagship products) sit at the top of commercial value.
- **Pillar / Hub Guides** cover broad foundational topics and link out to all cluster supporting articles AND bridge cleanly into relevant commercial categories/products.
- **Cluster / Supporting Articles** cover specific sub-intents and always link:
  1. **Up** to their parent Pillar/Hub page (1 contextual link early or mid-article).
  2. **Sideways** to 2–4 closely related sibling articles in the same cluster (where genuinely helpful to the reader).
  3. **Across** to 1–2 matching commercial category/product/service pages when user intent bridges naturally.

### Internal Link Matrix Schema (For Batch Planning)
Maintain a single spreadsheet/CSV for every content batch with these exact columns:

| Column | Purpose |
| --- | --- |
| `cluster` | Topic cluster name (e.g., `العناية بالبشرة`, `أجهزة القهوة`) |
| `source_url` | Exact existing or planned URL where the link is placed |
| `target_url` | Exact canonical `200 OK` destination URL |
| `link_direction` | `Pillar -> Cluster` \| `Cluster -> Pillar` \| `Cluster -> Sibling` \| `Editorial -> Commercial` |
| `anchor_text` | Natural, descriptive Arabic/English anchor (varied across sources — never identical exact-match spam on every source) |
| `placement_section` | Exact `H2` section or context paragraph where the link fits naturally |
| `status` | `Planned` \| `Live` \| `Verified` |

### Batch Rules & Retroactive Linking SOP
- **Zero orphans**: Every newly published article MUST receive at least **2–3 contextual inbound links** from already-indexed relevant pages (pillar page + 1–2 existing siblings) within the same publishing sprint.
- **Anchor diversity**: Vary anchors naturally around the target's core meaning (e.g., `دليل اختيار ماكينة الإسبريسو`, `مقارنة ماكينات القهوة المنزلية`, `ماكينات القهوة`) — ban generic anchors (`اضغط هنا`, `المزيد`).
- **Link hygiene**: Never link to `301` redirects, `404`s, `noindex` pages, or parameterized URLs. Keep language trees isolated (`/ar/` links to `/ar/`, `/en/` links to `/en/`).
- **Quarterly prune & refresh**: Cross-reference the link matrix with GSC Page Indexing and Performance exports every quarter to fix orphan posts, merge underperforming competing articles, and strengthen links into high-priority commercial pages.
