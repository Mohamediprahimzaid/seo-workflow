#!/usr/bin/env python3
"""
Portable live URL and site technical/on-page SEO inspector.

Uses Python 3 standard library only and explicit UTF-8 encoding for Arabic/English pages.
Collects directly observable HTTP, robots.txt, sitemap, HTML metadata, heading,
link, image, hreflang, canonical, JSON-LD, and platform evidence without inventing data.

Usage:
    python3 audit_url.py https://example.com --check-site
    python3 audit_url.py --file urls.txt --format json --output report.json
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

USER_AGENT = "Mozilla/5.0 (compatible; SEOWorkflowInspector/1.0; +https://developers.google.com/search/docs)"

# Safety limits. This script is published publicly, so it must not be usable to
# reach internal networks or read local files, and must not be able to exhaust
# memory with a large or compressed response.
MAX_BODY_BYTES = 5 * 1024 * 1024
ALLOWED_SCHEMES = {"http", "https"}


def assert_public_http_url(url: str) -> None:
    """Reject anything that is not a public http/https URL.

    Called on every hop, so a redirect cannot walk the crawler into a private
    address, a link-local address, or a local file. Raises ValueError with a
    short reason.
    """
    parsed = urllib.parse.urlparse(url)
    scheme = (parsed.scheme or "").lower()
    if scheme not in ALLOWED_SCHEMES:
        raise ValueError(f"blocked scheme: {scheme or 'none'}")
    host = parsed.hostname
    if not host:
        raise ValueError("no host in URL")
    try:
        port = parsed.port or (443 if scheme == "https" else 80)
    except ValueError as exc:
        raise ValueError("invalid port") from exc
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError(f"cannot resolve host: {host}") from exc
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_multicast or not ip.is_global:
            raise ValueError(f"non-public address: {ip}")


ARABIC_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
LATIN_RE = re.compile(r"[A-Za-z]")


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Prevent automatic redirects so every hop can be recorded accurately."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SEOHTMLParser(HTMLParser):
    """Parse observable on-page and technical SEO elements from raw HTML."""

    def __init__(self, base_url: str) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.base_host = urllib.parse.urlparse(base_url).netloc.lower()

        self.html_lang: str | None = None
        self.html_dir: str | None = None

        self.titles: list[str] = []
        self._in_title = False
        self._title_buf: list[str] = []

        self.meta_descriptions: list[str] = []
        self.meta_robots: list[str] = []
        self.meta_googlebot: list[str] = []
        self.meta_viewport: list[str] = []
        self.meta_generator: list[str] = []
        self.og_tags: dict[str, str] = {}

        self.canonicals: list[str] = []
        self.hreflangs: list[dict[str, str]] = []
        self.rel_prev: list[str] = []
        self.rel_next: list[str] = []

        self.headings: list[dict[str, str]] = []
        self._current_heading: str | None = None
        self._heading_buf: list[str] = []

        self.jsonld_blocks: list[dict[str, Any]] = []
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []

        self.images_total = 0
        self.images_missing_alt = 0
        self.images_empty_alt = 0
        self.images_missing_dimensions = 0
        self.images_lazy = 0

        self.links_internal = 0
        self.links_external = 0
        self.links_nofollow = 0
        self.links_empty_or_hash = 0

        self._skip_text_depth = 0
        self._visible_text_parts: list[str] = []
        self.raw_asset_urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v if v is not None else "") for k, v in attrs}

        if tag in {"script", "style", "noscript", "template"}:
            self._skip_text_depth += 1

        if tag == "html":
            if "lang" in attr_map:
                self.html_lang = attr_map["lang"].strip()
            if "dir" in attr_map:
                self.html_dir = attr_map["dir"].strip()

        elif tag == "title":
            self._in_title = True
            self._title_buf = []

        elif tag == "meta":
            name = attr_map.get("name", "").strip().lower()
            prop = attr_map.get("property", "").strip().lower()
            content = attr_map.get("content", "").strip()
            if name == "description":
                self.meta_descriptions.append(content)
            elif name == "robots":
                self.meta_robots.append(content)
            elif name == "googlebot":
                self.meta_googlebot.append(content)
            elif name == "viewport":
                self.meta_viewport.append(content)
            elif name == "generator" and content:
                self.meta_generator.append(content)
            if prop.startswith("og:") and content:
                self.og_tags[prop] = content

        elif tag == "link":
            rels = {r.strip().lower() for r in attr_map.get("rel", "").split() if r.strip()}
            href = attr_map.get("href", "").strip()
            if href:
                self.raw_asset_urls.append(href)
            if "canonical" in rels:
                self.canonicals.append(href)
            if "alternate" in rels and attr_map.get("hreflang", "").strip():
                self.hreflangs.append(
                    {"hreflang": attr_map["hreflang"].strip(), "href": href}
                )
            if "prev" in rels and href:
                self.rel_prev.append(href)
            if "next" in rels and href:
                self.rel_next.append(href)

        elif tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._current_heading = tag
            self._heading_buf = []

        elif tag == "script":
            src = attr_map.get("src", "").strip()
            if src:
                self.raw_asset_urls.append(src)
            script_type = attr_map.get("type", "").strip().lower()
            if script_type == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []

        elif tag == "img":
            self.images_total += 1
            if "alt" not in attr_map:
                self.images_missing_alt += 1
            elif not attr_map["alt"].strip():
                self.images_empty_alt += 1
            if not (attr_map.get("width", "").strip() and attr_map.get("height", "").strip()):
                self.images_missing_dimensions += 1
            if attr_map.get("loading", "").strip().lower() == "lazy":
                self.images_lazy += 1

        elif tag == "a":
            href = attr_map.get("href", "").strip()
            rels = {r.strip().lower() for r in attr_map.get("rel", "").split() if r.strip()}
            if "nofollow" in rels:
                self.links_nofollow += 1
            if not href or href.startswith("#") or href.lower().startswith("javascript:"):
                self.links_empty_or_hash += 1
            elif href.lower().startswith(("mailto:", "tel:")):
                pass
            else:
                resolved = urllib.parse.urljoin(self.base_url, href)
                host = urllib.parse.urlparse(resolved).netloc.lower()
                if host == self.base_host:
                    self.links_internal += 1
                elif host:
                    self.links_external += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript", "template"} and self._skip_text_depth > 0:
            self._skip_text_depth -= 1

        if tag == "title" and self._in_title:
            self._in_title = False
            self.titles.append(" ".join("".join(self._title_buf).split()))

        elif tag == self._current_heading:
            text = " ".join("".join(self._heading_buf).split())
            self.headings.append({"tag": tag.upper(), "text": text})
            self._current_heading = None
            self._heading_buf = []

        elif tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            raw = "".join(self._jsonld_buf).strip()
            self._parse_jsonld(raw)

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._title_buf.append(data)
        if self._current_heading:
            self._heading_buf.append(data)
        if self._in_jsonld:
            self._jsonld_buf.append(data)
        if self._skip_text_depth == 0:
            cleaned = data.strip()
            if cleaned:
                self._visible_text_parts.append(cleaned)

    def _parse_jsonld(self, raw: str) -> None:
        if not raw:
            self.jsonld_blocks.append({"valid": False, "error": "Empty JSON-LD block", "types": []})
            return
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            self.jsonld_blocks.append({"valid": False, "error": f"Invalid JSON: {exc}", "types": []})
            return

        types: list[str] = []

        def collect_types(node: Any) -> None:
            if isinstance(node, dict):
                t = node.get("@type")
                if isinstance(t, str):
                    types.append(t)
                elif isinstance(t, list):
                    types.extend(str(item) for item in t)
                for key, val in node.items():
                    if key == "@graph" or isinstance(val, (dict, list)):
                        collect_types(val)
            elif isinstance(node, list):
                for item in node:
                    collect_types(item)

        collect_types(parsed)
        self.jsonld_blocks.append({"valid": True, "error": None, "types": sorted(set(types))})

    @property
    def visible_text(self) -> str:
        return " ".join(self._visible_text_parts)


def decompress_body(
    raw_bytes: bytes, encoding: str, limit: int = MAX_BODY_BYTES
) -> bytes:
    """Decompress with an output cap, so a compressed response cannot expand
    without bound (a gzip bomb)."""
    enc = (encoding or "").lower().strip()
    if enc == "gzip":
        try:
            return zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw_bytes, limit)
        except zlib.error:
            return raw_bytes[:limit]
    if enc == "deflate":
        for wbits in (zlib.MAX_WBITS, -zlib.MAX_WBITS):
            try:
                return zlib.decompressobj(wbits).decompress(raw_bytes, limit)
            except zlib.error:
                continue
        return raw_bytes[:limit]
    return raw_bytes[:limit]


def decode_html(raw_bytes: bytes, content_type: str) -> str:
    charset_match = re.search(r"charset=([^\s;]+)", content_type or "", re.IGNORECASE)
    candidates: list[str] = []
    if charset_match:
        candidates.append(charset_match.group(1).strip("\"'"))
    # Sniff meta charset from first 2KB
    head_ascii = raw_bytes[:2048].decode("ascii", errors="ignore")
    meta_match = re.search(r'charset=["\']?([A-Za-z0-9._-]+)', head_ascii, re.IGNORECASE)
    if meta_match:
        candidates.append(meta_match.group(1))
    candidates.extend(["utf-8", "windows-1256", "latin-1"])

    for enc in candidates:
        try:
            return raw_bytes.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return raw_bytes.decode("utf-8", errors="replace")


def build_opener(ssl_context: ssl.SSLContext) -> urllib.request.OpenerDirector:
    """An opener with only HTTP and HTTPS handlers.

    urllib's default opener also registers FileHandler and FTPHandler, which
    would let a file:// or ftp:// URL, given directly or reached through a
    redirect, be read and echoed into the report.
    """
    opener = urllib.request.OpenerDirector()
    opener.add_handler(urllib.request.ProxyHandler())
    opener.add_handler(urllib.request.UnknownHandler())
    opener.add_handler(urllib.request.HTTPHandler())
    opener.add_handler(urllib.request.HTTPSHandler(context=ssl_context))
    opener.add_handler(NoRedirectHandler())
    opener.add_handler(urllib.request.HTTPDefaultErrorHandler())
    opener.add_handler(urllib.request.HTTPErrorProcessor())
    return opener


def fetch_single_hop(
    url: str, timeout: float, ssl_context: ssl.SSLContext
) -> dict[str, Any]:
    try:
        assert_public_http_url(url)
    except ValueError as exc:
        return {
            "url": url,
            "status": None,
            "headers": {},
            "body": b"",
            "body_truncated": False,
            "error": f"blocked: {exc}",
        }
    opener = build_opener(ssl_context)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Language": "ar,en;q=0.9",
        },
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            headers = {k.lower(): v for k, v in resp.headers.items()}
            chunk = resp.read(MAX_BODY_BYTES + 1)
            truncated = len(chunk) > MAX_BODY_BYTES
            raw = decompress_body(
                chunk[:MAX_BODY_BYTES], headers.get("content-encoding", "")
            )
            return {
                "url": url,
                "status": resp.status,
                "headers": headers,
                "body": raw,
                "body_truncated": truncated,
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        headers = {k.lower(): v for k, v in exc.headers.items()} if exc.headers else {}
        raw = b""
        truncated = False
        try:
            chunk = exc.read(MAX_BODY_BYTES + 1)
            truncated = len(chunk) > MAX_BODY_BYTES
            raw = decompress_body(
                chunk[:MAX_BODY_BYTES], headers.get("content-encoding", "")
            )
        except Exception:
            pass
        return {
            "url": url,
            "status": exc.code,
            "headers": headers,
            "body": raw,
            "body_truncated": truncated,
            "error": None if 300 <= exc.code < 400 else f"HTTP {exc.code}: {exc.reason}",
        }
    except Exception as exc:
        return {
            "url": url,
            "status": None,
            "headers": {},
            "body": b"",
            "body_truncated": False,
            "error": str(exc),
        }


def parse_http_link_header(link_header: str) -> tuple[list[str], list[dict[str, str]]]:
    canonicals: list[str] = []
    hreflangs: list[dict[str, str]] = []
    if not link_header:
        return canonicals, hreflangs
    for part in link_header.split(","):
        url_match = re.search(r"<([^>]+)>", part)
        if not url_match:
            continue
        href = url_match.group(1).strip()
        rel_match = re.search(r'rel=["\']?([^"\';,\s]+)', part, re.IGNORECASE)
        rel = rel_match.group(1).lower() if rel_match else ""
        if rel == "canonical":
            canonicals.append(href)
        elif rel == "alternate":
            hl_match = re.search(r'hreflang=["\']?([^"\';,\s]+)', part, re.IGNORECASE)
            if hl_match:
                hreflangs.append({"hreflang": hl_match.group(1), "href": href})
    return canonicals, hreflangs


def detect_platform(
    headers: dict[str, str], html_text: str, generators: list[str], asset_urls: list[str]
) -> list[str]:
    joined_assets = " ".join(asset_urls).lower()
    joined_gen = " ".join(generators).lower()
    lower_html = html_text[:120000].lower()
    header_str = json.dumps(headers).lower()

    signals: list[str] = []
    if (
        "woocommerce" in joined_gen
        or "woocommerce" in joined_assets
        or "wp-content/plugins/woocommerce" in joined_assets
        or "wc-block" in lower_html
    ):
        signals.append("WooCommerce")
    elif "wordpress" in joined_gen or "/wp-content/" in joined_assets:
        signals.append("WordPress")

    if (
        "cdn.salla.sa" in joined_assets
        or "salla.network" in joined_assets
        or "salla-theme" in lower_html
        or "salla.sa" in header_str
    ):
        signals.append("Salla")

    if (
        "zid.store" in joined_assets
        or "static.zid.store" in joined_assets
        or "zid.sa" in joined_assets
        or "window.zid" in lower_html
    ):
        signals.append("Zid")

    if not signals:
        signals.append("Custom / Unidentified")
    return signals


def inspect_url(
    start_url: str, timeout: float, max_redirects: int, ssl_context: ssl.SSLContext
) -> dict[str, Any]:
    hops: list[dict[str, Any]] = []
    visited: set[str] = set()
    current_url = start_url
    final_response: dict[str, Any] | None = None
    redirect_loop = False

    for _ in range(max_redirects + 1):
        if current_url in visited:
            redirect_loop = True
            break
        visited.add(current_url)
        resp = fetch_single_hop(current_url, timeout, ssl_context)
        hop_entry = {
            "url": resp["url"],
            "status": resp["status"],
            "location": resp["headers"].get("location"),
            "error": resp["error"],
        }
        hops.append(hop_entry)
        final_response = resp

        if resp["status"] in {301, 302, 303, 307, 308} and resp["headers"].get("location"):
            current_url = urllib.parse.urljoin(current_url, resp["headers"]["location"].strip())
            continue
        break

    result: dict[str, Any] = {
        "requested_url": start_url,
        "final_url": final_response["url"] if final_response else start_url,
        "status": final_response["status"] if final_response else None,
        "redirect_hops": len(hops) - 1,
        "redirect_chain": hops,
        "redirect_loop": redirect_loop,
        "error": final_response["error"] if final_response else "No response",
    }

    if not final_response or final_response["status"] is None:
        return result

    headers = final_response["headers"]
    content_type = headers.get("content-type", "")
    http_canonicals, http_hreflangs = parse_http_link_header(headers.get("link", ""))

    result["headers"] = {
        "content_type": content_type,
        "x_robots_tag": headers.get("x-robots-tag"),
        "cache_control": headers.get("cache-control"),
        "content_encoding": headers.get("content-encoding"),
        "server": headers.get("server"),
        "http_canonicals": http_canonicals,
        "http_hreflangs": http_hreflangs,
        "content_bytes": len(final_response["body"]),
    }

    if "html" not in content_type.lower() and not final_response["body"].lstrip().startswith(b"<"):
        result["html_parsed"] = False
        return result

    html_text = decode_html(final_response["body"], content_type)
    parser = SEOHTMLParser(result["final_url"])
    parser.feed(html_text)
    parser.close()

    visible = parser.visible_text
    words = visible.split()
    h1s = [h["text"] for h in parser.headings if h["tag"] == "H1"]
    h2s = [h["text"] for h in parser.headings if h["tag"] == "H2"]
    h3s = [h["text"] for h in parser.headings if h["tag"] == "H3"]

    resolved_canonicals = [
        urllib.parse.urljoin(result["final_url"], c) if c else "" for c in parser.canonicals
    ]
    canonical_self = (
        len(resolved_canonicals) == 1 and resolved_canonicals[0] == result["final_url"]
    )

    result["html_parsed"] = True
    result["platform_hints"] = detect_platform(
        headers, html_text, parser.meta_generator, parser.raw_asset_urls
    )
    result["document"] = {
        "html_lang": parser.html_lang,
        "html_dir": parser.html_dir,
        "has_arabic_text": bool(ARABIC_RE.search(visible)),
        "has_latin_text": bool(LATIN_RE.search(visible)),
        "visible_word_count": len(words),
    }
    result["metadata"] = {
        "titles": parser.titles,
        "title_length": len(parser.titles[0]) if parser.titles else 0,
        "meta_descriptions": parser.meta_descriptions,
        "meta_description_length": len(parser.meta_descriptions[0]) if parser.meta_descriptions else 0,
        "meta_robots": parser.meta_robots,
        "meta_googlebot": parser.meta_googlebot,
        "meta_viewport": parser.meta_viewport,
        "meta_generator": parser.meta_generator,
        "og_tags": parser.og_tags,
    }
    result["directives"] = {
        "html_canonicals": parser.canonicals,
        "resolved_canonicals": resolved_canonicals,
        "canonical_is_self": canonical_self,
        "hreflangs": parser.hreflangs,
        "rel_prev": parser.rel_prev,
        "rel_next": parser.rel_next,
    }
    result["headings"] = {
        "h1_count": len(h1s),
        "h2_count": len(h2s),
        "h3_count": len(h3s),
        "h1_texts": h1s[:10],
        "h2_texts": h2s[:20],
        "h3_texts": h3s[:20],
    }
    result["images"] = {
        "total": parser.images_total,
        "missing_alt_attr": parser.images_missing_alt,
        "empty_alt": parser.images_empty_alt,
        "missing_dimensions": parser.images_missing_dimensions,
        "lazy_loaded": parser.images_lazy,
    }
    result["links"] = {
        "internal": parser.links_internal,
        "external": parser.links_external,
        "nofollow": parser.links_nofollow,
        "empty_or_hash": parser.links_empty_or_hash,
    }
    result["structured_data"] = {
        "jsonld_block_count": len(parser.jsonld_blocks),
        "blocks": parser.jsonld_blocks,
    }

    return result


def inspect_site_files(
    origin: str, timeout: float, sitemap_sample: int, ssl_context: ssl.SSLContext
) -> dict[str, Any]:
    robots_url = f"{origin.rstrip('/')}/robots.txt"
    robots_resp = fetch_single_hop(robots_url, timeout, ssl_context)
    # Follow one redirect if robots.txt redirects (e.g., www/https)
    if robots_resp["status"] in {301, 302, 307, 308} and robots_resp["headers"].get("location"):
        redirected = urllib.parse.urljoin(robots_url, robots_resp["headers"]["location"].strip())
        robots_resp = fetch_single_hop(redirected, timeout, ssl_context)

    robots_text = ""
    sitemap_urls: list[str] = []
    unsupported_google_directives: list[str] = []

    if robots_resp["status"] == 200 and robots_resp["body"]:
        robots_text = robots_resp["body"].decode("utf-8", errors="replace")
        for line in robots_text.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            lower = stripped.lower()
            if lower.startswith("sitemap:"):
                sm = stripped.split(":", 1)[1].strip()
                if sm:
                    sitemap_urls.append(sm)
            elif lower.startswith(("noindex:", "crawl-delay:")):
                unsupported_google_directives.append(stripped)

    if not sitemap_urls:
        sitemap_urls.append(f"{origin.rstrip('/')}/sitemap.xml")

    sitemaps_checked: list[dict[str, Any]] = []
    for sm_url in sitemap_urls[:5]:
        sm_resp = fetch_single_hop(sm_url, timeout, ssl_context)
        if sm_resp["status"] in {301, 302, 307, 308} and sm_resp["headers"].get("location"):
            sm_resp = fetch_single_hop(
                urllib.parse.urljoin(sm_url, sm_resp["headers"]["location"].strip()),
                timeout,
                ssl_context,
            )
        entry: dict[str, Any] = {
            "url": sm_resp["url"],
            "status": sm_resp["status"],
            "error": sm_resp["error"],
            "type": None,
            "entry_count": 0,
            "sample_locs": [],
        }
        if sm_resp["status"] == 200 and sm_resp["body"]:
            body = sm_resp["body"]
            if sm_url.lower().endswith(".gz"):
                try:
                    body = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(
                        body, MAX_BODY_BYTES
                    )
                except zlib.error:
                    pass
            try:
                root = ET.fromstring(body)
                tag_name = root.tag.split("}")[-1].lower()
                entry["type"] = tag_name
                locs = [
                    el.text.strip()
                    for el in root.iter()
                    if el.tag.split("}")[-1].lower() == "loc" and el.text and el.text.strip()
                ]
                entry["entry_count"] = len(locs)
                entry["sample_locs"] = locs[:sitemap_sample]
            except ET.ParseError as exc:
                entry["error"] = f"XML parse error: {exc}"
        sitemaps_checked.append(entry)

    return {
        "origin": origin,
        "robots_txt": {
            "url": robots_resp["url"],
            "status": robots_resp["status"],
            "error": robots_resp["error"],
            "line_count": len(robots_text.splitlines()) if robots_text else 0,
            "sitemaps_declared": sitemap_urls if robots_text else [],
            "unsupported_google_directives": unsupported_google_directives,
            "preview": "\n".join(robots_text.splitlines()[:40]) if robots_text else "",
        },
        "sitemaps": sitemaps_checked,
    }


def format_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = ["# Live SEO Inspection Evidence", ""]

    if report.get("site_checks"):
        lines.append("## Site-Level Checks (robots.txt & Sitemaps)")
        lines.append("")
        for sc in report["site_checks"]:
            rb = sc["robots_txt"]
            lines.append(f"### Origin: `{sc['origin']}`")
            lines.append(f"- **robots.txt:** `{rb['url']}` — Status: `{rb['status']}`" + (f" (Error: {rb['error']})" if rb["error"] else ""))
            if rb["unsupported_google_directives"]:
                lines.append(f"- **Non-Googlebot directives in robots.txt:** {', '.join(rb['unsupported_google_directives'])}")
            if rb["preview"]:
                lines.append("```text")
                lines.append(rb["preview"])
                lines.append("```")
            for sm in sc["sitemaps"]:
                lines.append(
                    f"- **Sitemap:** `{sm['url']}` — Status: `{sm['status']}`, Type: `{sm['type']}`, Entries: `{sm['entry_count']}`"
                    + (f" (Error: {sm['error']})" if sm["error"] else "")
                )
            lines.append("")

    lines.append("## Inspected URLs")
    lines.append("")
    for item in report["urls"]:
        lines.append(f"### `{item['requested_url']}`")
        lines.append(f"- **Final URL:** `{item['final_url']}`")
        lines.append(f"- **HTTP Status:** `{item['status']}` | **Redirect Hops:** `{item['redirect_hops']}`" + (" | **REDIRECT LOOP DETECTED**" if item["redirect_loop"] else ""))
        if item["error"]:
            lines.append(f"- **Error:** {item['error']}")
        if item["redirect_hops"] > 0:
            chain_str = " -> ".join(f"{h['status']} {h['url']}" for h in item["redirect_chain"])
            lines.append(f"- **Redirect Chain:** {chain_str}")

        if not item.get("html_parsed"):
            lines.append("")
            continue

        hdr = item["headers"]
        doc = item["document"]
        meta = item["metadata"]
        dirs = item["directives"]
        hdg = item["headings"]
        imgs = item["images"]
        lnks = item["links"]
        sd = item["structured_data"]

        lines.append(f"- **Platform Hints:** {', '.join(item['platform_hints'])}")
        lines.append(f"- **HTTP Headers:** `Content-Type: {hdr['content_type']}` | `X-Robots-Tag: {hdr['x_robots_tag']}` | `Content-Encoding: {hdr['content_encoding']}` | `Bytes: {hdr['content_bytes']}`")
        lines.append(f"- **Document:** `lang={doc['html_lang']}` | `dir={doc['html_dir']}` | Arabic text: `{doc['has_arabic_text']}` | Latin text: `{doc['has_latin_text']}` | Visible words: `{doc['visible_word_count']}`")
        title_display = meta["titles"][0] if meta["titles"] else "(missing)"
        desc_display = meta["meta_descriptions"][0] if meta["meta_descriptions"] else "(missing)"
        lines.append(f"- **Title ({meta['title_length']} chars, count={len(meta['titles'])}):** {title_display}")
        lines.append(f"- **Meta Description ({meta['meta_description_length']} chars, count={len(meta['meta_descriptions'])}):** {desc_display}")
        lines.append(f"- **Meta Robots:** `{meta['meta_robots']}` | **Googlebot:** `{meta['meta_googlebot']}` | **Viewport:** `{meta['meta_viewport']}`")
        lines.append(f"- **Canonical (HTML):** `{dirs['html_canonicals']}` (self-referencing: `{dirs['canonical_is_self']}`) | **HTTP Link Canonical:** `{hdr['http_canonicals']}`")
        lines.append(f"- **Hreflang ({len(dirs['hreflangs'])}):** `{dirs['hreflangs']}`")
        if dirs["rel_prev"] or dirs["rel_next"]:
            lines.append(f"- **Pagination links:** `prev={dirs['rel_prev']}` `next={dirs['rel_next']}`")
        lines.append(f"- **Headings:** H1={hdg['h1_count']} {hdg['h1_texts']} | H2={hdg['h2_count']} | H3={hdg['h3_count']}")
        lines.append(f"- **Images:** total={imgs['total']}, missing_alt={imgs['missing_alt_attr']}, empty_alt={imgs['empty_alt']}, missing_dimensions={imgs['missing_dimensions']}, lazy={imgs['lazy_loaded']}")
        lines.append(f"- **Links:** internal={lnks['internal']}, external={lnks['external']}, nofollow={lnks['nofollow']}, empty_or_hash={lnks['empty_or_hash']}")
        lines.append(f"- **JSON-LD Blocks ({sd['jsonld_block_count']}):** `{sd['blocks']}`")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def normalize_url(raw: str) -> str:
    raw = raw.strip()
    if not raw:
        return ""
    if not re.match(r"^https?://", raw, re.IGNORECASE):
        return f"https://{raw}"
    return raw


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Inspect live URLs for observable technical and on-page SEO signals."
    )
    parser.add_argument("urls", nargs="*", help="One or more URLs to inspect")
    parser.add_argument("--file", type=Path, help="UTF-8 text file containing one URL per line")
    parser.add_argument(
        "--check-site",
        action="store_true",
        help="Also fetch /robots.txt and declared XML sitemaps for each unique origin",
    )
    parser.add_argument(
        "--sitemap-sample",
        type=int,
        default=10,
        help="Max sample <loc> entries to include per sitemap (default: 10)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=15.0,
        help="Per-request timeout in seconds (default: 15)",
    )
    parser.add_argument(
        "--max-redirects",
        type=int,
        default=10,
        help="Maximum redirect hops to follow (default: 10)",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument("--output", type=Path, help="Optional UTF-8 output file path")

    args = parser.parse_args(argv)

    raw_urls = list(args.urls)
    if args.file:
        text = args.file.read_text(encoding="utf-8-sig")
        for line in text.splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                raw_urls.append(line)

    urls = [u for u in (normalize_url(r) for r in raw_urls) if u]
    if not urls:
        parser.error("Provide at least one URL or --file containing URLs.")

    ssl_context = ssl.create_default_context()
    url_results = [
        inspect_url(u, timeout=args.timeout, max_redirects=args.max_redirects, ssl_context=ssl_context)
        for u in urls
    ]

    site_checks: list[dict[str, Any]] = []
    if args.check_site:
        seen_origins: set[str] = set()
        for res in url_results:
            parsed = urllib.parse.urlparse(res["final_url"])
            if parsed.scheme and parsed.netloc:
                origin = f"{parsed.scheme}://{parsed.netloc}"
                if origin not in seen_origins:
                    seen_origins.add(origin)
                    site_checks.append(
                        inspect_site_files(
                            origin,
                            timeout=args.timeout,
                            sitemap_sample=args.sitemap_sample,
                            ssl_context=ssl_context,
                        )
                    )

    report = {"site_checks": site_checks, "urls": url_results}
    rendered = (
        json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.format == "json"
        else format_markdown(report)
    )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.buffer.write(rendered.encode("utf-8"))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
