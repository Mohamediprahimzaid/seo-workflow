# Local SEO Reference

## Contents
1. [Google Business Profile (GBP)](#1-google-business-profile-gbp)
2. [Local Landing Pages](#2-local-landing-pages)
3. [NAP Consistency (Arabic & English)](#3-nap-consistency-arabic--english)

---

## 1. Google Business Profile (GBP)

Audit the live Google Business Profile listing (or owner-supplied screenshots/export) against Google Business Profile Guidelines. Flag policy risks explicitly — GBP suspensions are costly.

| Element | Audit Criteria & Common Issues |
| --- | --- |
| **Business Name** | Must match real-world signage/legal branding. Flag keyword stuffing (e.g., adding city names or services not in the official name) — direct GBP suspension risk. |
| **Primary & Secondary Categories** | Select the single most specific primary category matching core revenue; add secondary categories only for distinct real services (avoid irrelevant bloat). |
| **Address / Service Area** | Physical storefront/office with staffed hours -> verified street address + accurate map pin. Service-area business (no customer visits at address) -> hide street address and define realistic service areas (typically within ~2 hours' drive). |
| **Website & UTM Tracking** | Link to the matching branch landing page (multi-location) or homepage (single location). Append clean UTM parameters (e.g., `?utm_source=google&utm_medium=organic&utm_campaign=gbp`) to isolate GBP clicks in GA4, ensuring the landing page has a clean self-referencing canonical without UTM params. |
| **Hours & Holiday Hours** | Verify regular hours, Ramadan/Eid/public holiday special hours, and phone answerability match the website. |
| **Business Description, Services & Products** | Complete Arabic and English details accurately where the market is bilingual; populate Services and Products catalogs with clear names and real links. |
| **Photos & Media** | Verify genuine exterior (signage), interior, team, and work/product photos rather than stock imagery. |
| **Reviews & Q&A** | Review response rate, tone, and speed (respond to both positive and negative reviews professionally). Never recommend buying, gating, or incentivizing reviews (violates Google policy). Seed accurate Q&A answers for recurring customer questions. |

## 2. Local Landing Pages

Create dedicated local landing pages only for real branches or genuinely served cities/districts — never auto-generated doorway pages that swap only the city name across identical copy.

Required elements for each local landing page:
- **URL & Metadata**: Clean hierarchical slug (e.g., `/branches/riyadh-olaya/` or `/ar/branches/riyadh/`), unique `<title>` and `H1` combining primary service + location naturally.
- **Unique Local Proof**: Exact branch address, nearby landmarks/parking/directions, local operating hours, branch-specific phone/WhatsApp, services actually offered at that branch, local team/photos, and verified customer testimonials or case studies from that area.
- **Embedded Map**: Embed the official Google Maps pin for the branch alongside a direct "Get Directions" link.
- **Internal Linking**: Link all branch pages from a central `/branches/` (or `/locations/`) hub, main navigation/footer where practical, and relevant service pages.
- **`LocalBusiness` JSON-LD**: Use the most specific Schema.org subtype (e.g., `Dentist`, `AutoRepair`, `Store`, `Restaurant`, `MedicalClinic`) with `name`, `url`, `telephone`, `address` (`PostalAddress`), `geo` (`GeoCoordinates`), `openingHoursSpecification`, `hasMap`, `image`, `areaServed` (for SABs), and `sameAs` linking official profiles. Ensure every JSON-LD value matches visible on-page text.

## 3. NAP Consistency (Arabic & English)

Verify exact Name, Address, and Phone (NAP) parity across the website (header/footer, contact page, branch pages, `LocalBusiness` schema), Google Business Profile, Apple Business Connect, Bing Places, major regional/industry directories, and official social profiles.

Common inconsistencies to catch and standardize:
- **Phone formatting**: Standardize one primary local number per branch in E.164 format in schema/`tel:` links (e.g., `+966...`, `+20...`, `+971...`) and consistent display formatting on-page. Avoid swapping random call-tracking numbers as the primary GBP number without listing the canonical number as a secondary GBP phone.
- **Arabic vs. English transliteration**: Lock one canonical spelling per language for the brand name, street, and district (e.g., avoid mixing `Al Olaya` / `Olaya` / `El-Olaya` or inconsistent Arabic spellings like `العليا` / `العلياء` across citations).
- **Moved or closed branches**: Update old listings or mark closed locations accurately in GBP instead of leaving conflicting addresses live across directories.
- **Citation evidence rule**: Only report NAP mismatches actually observed on the website, GBP, or checked directory URLs — never invent directory listings or claim unverified citations exist.
