#!/usr/bin/env python3
"""Read one public web page and summarise its brand tokens (colours, fonts, logo candidates).

Usage:
    python3 extract_site_tokens.py URL [--max-css 5] [--timeout 15] [--any-origin]
                                   [--json OUT.json | --json -]

What it reads (one page, no crawling):
  - the HTML page: title, meta description, og:* tags, theme-color, html lang,
    icons, og:image, JSON-LD "logo", <img>/<svg> that look like a logo, social links
  - CSS: <style> blocks, style="" attributes, SVG fill/stroke attributes, and up to
    --max-css linked stylesheets from the same site (or a known shop-builder CDN such
    as Shopify/Wix/Squarespace/Webflow). Other origins are listed, not fetched,
    unless --any-origin is given.
  - colours (hex, rgb[a], hsl[a]) counted per use (text / background / border / other),
    CSS custom properties that hold a colour, font-family stacks, @font-face files,
    Google Fonts / Adobe Fonts links.

Output: a Markdown summary (paste it into the brand-kit notes) and optional JSON.
Everything is a hint: website themes often keep platform default colours, so confirm
with the logo (extract_palette.py) and the owner.

Privacy and manners: plain GET requests with a generic user agent, no cookies, no
login, no personal data sent. Nothing is downloaded to disk except the optional JSON
report. Standard library only, Python 3.8+.
"""
from __future__ import annotations

import argparse
import colorsys
import datetime as _dt
import json
import re
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = "Mozilla/5.0 (compatible; brand-kit-builder/1.0)"
MAX_BYTES = 3_000_000
PLATFORM_CDNS = ("cdn.shopify.com", "myshopify.com", "wixstatic.com", "parastorage.com",
                 "squarespace.com", "squarespace-cdn.com", "website-files.com", "webflow.com",
                 "framerusercontent.com", "wp.com")
VENDOR_CSS = re.compile(r"(^|[-_.])(font-?awesome|bootstrap|swiper|slick|animate|aos|flickity|fancybox|select2|"
                        r"jquery-ui|normalize|glide|splide|owl|lightbox|photoswipe|katex|prism|hljs)([-_.]|$)", re.I)
THEME_CSS = re.compile(r"(theme|base|main|style|styles|global|custom|app|brand|variables|tokens|site)", re.I)
FONT_KEYWORDS = {"normal", "none", "italic", "oblique", "bold", "bolder", "lighter", "capitalize", "uppercase",
                 "lowercase", "small-caps", "inherit", "initial", "unset", "revert", "auto"}
TRIPLET_RE = re.compile(r"^\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*$")
SOCIAL = {"instagram.com": "Instagram", "tiktok.com": "TikTok", "facebook.com": "Facebook",
          "youtube.com": "YouTube", "x.com": "X", "twitter.com": "X", "wa.me": "WhatsApp",
          "api.whatsapp.com": "WhatsApp", "shopee.co.id": "Shopee", "tokopedia.com": "Tokopedia",
          "linkedin.com": "LinkedIn", "linktr.ee": "Linktree", "threads.net": "Threads",
          "pinterest.com": "Pinterest", "github.com": "GitHub"}
LOGIN_WALLED = ("instagram.com", "tiktok.com", "facebook.com", "threads.net", "x.com", "twitter.com",
                "shopee.co.id", "tokopedia.com", "linkedin.com")
GENERIC_FONTS = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif",
                 "ui-serif", "ui-monospace", "ui-rounded", "-apple-system", "blinkmacsystemfont",
                 "emoji", "math", "fangsong", "inherit", "initial", "unset", "revert", "apple color emoji",
                 "segoe ui emoji", "segoe ui symbol", "noto color emoji"}
SYSTEM_FONTS = {"segoe ui", "roboto", "helvetica neue", "helvetica", "arial", "ubuntu", "cantarell",
                "oxygen", "fira sans", "droid sans", "noto sans", "liberation sans", "sf pro text",
                "sf pro display", "menlo", "monaco", "consolas", "courier new", "courier",
                "liberation mono", "sfmono-regular", "times new roman", "times", "georgia", "verdana",
                "tahoma", "trebuchet ms"}
SECOND_LEVEL = {"co", "com", "ac", "or", "go", "net", "web", "my", "sch", "org", "gov", "edu", "biz", "mil"}


# ---------------------------------------------------------------- helpers
def site_key(host: str) -> str:
    parts = (host or "").lower().split(".")
    if len(parts) >= 3 and parts[-2] in SECOND_LEVEL and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def _lin(c: float) -> float:
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def contrast(a, b) -> float:
    la = 0.2126 * _lin(a[0]) + 0.7152 * _lin(a[1]) + 0.0722 * _lin(a[2])
    lb = 0.2126 * _lin(b[0]) + 0.7152 * _lin(b[1]) + 0.0722 * _lin(b[2])
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


NAMED_COLORS = {"white": "#FFFFFF", "black": "#000000"}
COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|hsla?\([^)]*\)", re.I)


def _num(x: str, scale: float = 1.0) -> float:
    x = x.strip()
    if x.endswith("%"):
        return float(x[:-1]) * scale / 100.0
    return float(x)


def parse_color(token: str):
    """Return (HEX, alpha) or None."""
    t = token.strip()
    low = t.lower()
    if low in NAMED_COLORS:
        return NAMED_COLORS[low], 1.0
    if t.startswith("#"):
        hx = t[1:]
        if len(hx) not in (3, 4, 6, 8):
            return None
        if len(hx) in (3, 4):
            hx = "".join(c * 2 for c in hx)
        a = int(hx[6:8], 16) / 255 if len(hx) == 8 else 1.0
        return "#" + hx[:6].upper(), a
    m = re.fullmatch(r"(rgba?|hsla?)\(([^)]*)\)", t, re.I)
    if not m:
        return None
    if "var(" in m.group(2) or "calc(" in m.group(2):
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
    try:
        a = _num(parts[3], 1.0) if len(parts) > 3 else 1.0
        if m.group(1).lower().startswith("rgb"):
            rgb = [_num(p, 255.0) for p in parts[:3]]
        else:
            h = float(re.sub(r"deg$", "", parts[0])) / 360.0
            s, l_ = _num(parts[1], 1.0), _num(parts[2], 1.0)
            if s > 1:
                s /= 100.0
            if l_ > 1:
                l_ /= 100.0
            r, g, b = colorsys.hls_to_rgb(h % 1.0, l_, s)
            rgb = [r * 255, g * 255, b * 255]
    except (ValueError, IndexError):
        return None
    rgb = [max(0, min(255, int(round(v)))) for v in rgb]
    return "#%02X%02X%02X" % tuple(rgb), a


def hex_rgb(hx: str):
    return tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))


# ---------------------------------------------------------------- fetching
class FetchError(Exception):
    pass


def fetch(url: str, timeout: float, accept: str = "text/html,application/xhtml+xml,*/*;q=0.8"):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": accept,
        "Accept-Language": "id,en;q=0.8",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(MAX_BYTES + 1)
            ctype = resp.headers.get("Content-Type", "")
            charset = resp.headers.get_content_charset() or "utf-8"
            final = resp.geturl()
            status = getattr(resp, "status", 200)
    except urllib.error.HTTPError as exc:
        hints = {
            401: "Halaman butuh login. Jangan login atas nama pemilik; minta screenshot atau pakai halaman publik lain.",
            403: "Situs menolak pembaca otomatis. Coba buka lewat browser tool (kalau ada), atau minta pemilik "
                 "mengirim screenshot halaman + file logo.",
            404: "Halaman tidak ditemukan. Cek ejaan URL atau pakai halaman utama.",
            429: "Terlalu banyak permintaan. Tunggu beberapa menit, jangan diulang terus.",
        }
        hint = hints.get(exc.code, "Server sedang bermasalah, coba lagi nanti." if exc.code >= 500 else "")
        raise FetchError(f"HTTP {exc.code} {exc.reason}. {hint}".strip())
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason, ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(reason):
            raise FetchError("sertifikat SSL tidak bisa diverifikasi di Python ini. Di macOS (Python dari "
                             "python.org) jalankan 'Install Certificates.command' sekali, lalu coba lagi. "
                             "Jangan mematikan verifikasi SSL.")
        if isinstance(reason, socket.gaierror):
            raise FetchError("nama domain tidak ditemukan atau tidak ada internet. Cek URL dan koneksi "
                             "(di Codex: minta izin akses jaringan kalau sandbox menolak).")
        if isinstance(reason, (socket.timeout, TimeoutError)):
            raise FetchError(f"tidak ada jawaban dalam {timeout:.0f} detik. Coba lagi atau naikkan --timeout.")
        raise FetchError(f"tidak bisa terhubung: {reason}")
    except (socket.timeout, TimeoutError):
        raise FetchError(f"tidak ada jawaban dalam {timeout:.0f} detik. Coba lagi atau naikkan --timeout.")
    except (ValueError, OSError) as exc:
        raise FetchError(f"permintaan gagal: {exc}")
    truncated = len(raw) > MAX_BYTES
    text = raw[:MAX_BYTES].decode(charset, errors="replace")
    return {"text": text, "ctype": ctype, "final": final, "status": status, "truncated": truncated,
            "bytes": min(len(raw), MAX_BYTES)}


# ---------------------------------------------------------------- HTML parsing
class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self.lang = ""
        self.meta = {}
        self.stylesheets = []
        self.font_links = []
        self.icons = []
        self.styles = []
        self.inline_styles = []
        self.svg_attrs = []
        self.logo_imgs = []
        self.header_imgs = []
        self.logo_svgs = 0
        self.links = []
        self.jsonld = []
        self._in_style = False
        self._in_jsonld = False
        self._buf = []
        self._header_depth = 0
        self._svg_depth = 0
        self._title_done = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"]
        elif tag == "title":
            self._in_title = self._svg_depth == 0 and not self._title_done
        elif tag == "meta":
            key = (a.get("property") or a.get("name") or "").lower()
            if key and "content" in a:
                self.meta.setdefault(key, a["content"])
        elif tag == "link":
            rel = a.get("rel", "").lower()
            href = a.get("href", "")
            if not href:
                return
            if "stylesheet" in rel or (rel == "preload" and a.get("as") == "style"):
                self.stylesheets.append(href)
            if "fonts.googleapis.com" in href or "use.typekit.net" in href or "fonts.bunny.net" in href:
                self.font_links.append(href)
            if "icon" in rel:
                self.icons.append({"rel": rel, "href": href, "sizes": a.get("sizes", ""),
                                   "color": a.get("color", "")})
        elif tag == "style":
            self._in_style, self._buf = True, []
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._in_jsonld, self._buf = True, []
        elif tag in ("header", "nav"):
            self._header_depth += 1
        elif tag == "img":
            src = a.get("src") or a.get("data-src") or ""
            hint = " ".join([src, a.get("alt", ""), a.get("class", ""), a.get("id", "")]).lower()
            if src and "logo" in hint:
                self.logo_imgs.append({"src": src, "alt": a.get("alt", "")})
            elif src and self._header_depth > 0 and len(self.header_imgs) < 3:
                self.header_imgs.append({"src": src, "alt": a.get("alt", "")})
        elif tag == "svg":
            self._svg_depth += 1
            hint = " ".join([a.get("class", ""), a.get("id", ""), a.get("aria-label", "")]).lower()
            if "logo" in hint:
                self.logo_svgs += 1
        elif tag == "a":
            href = a.get("href", "")
            if href.startswith("http"):
                self.links.append(href)
        if a.get("style"):
            self.inline_styles.append(a["style"])
        for attr in ("fill", "stroke", "stop-color", "bgcolor", "color"):
            if a.get(attr) and tag not in ("meta", "link"):
                self.svg_attrs.append((attr, a[attr]))

    def handle_endtag(self, tag):
        if tag == "title":
            if self._in_title:
                self._title_done = True
            self._in_title = False
        elif tag == "svg" and self._svg_depth:
            self._svg_depth -= 1
        elif tag == "style" and self._in_style:
            self.styles.append("".join(self._buf))
            self._in_style = False
        elif tag == "script" and self._in_jsonld:
            self.jsonld.append("".join(self._buf))
            self._in_jsonld = False
        elif tag in ("header", "nav") and self._header_depth:
            self._header_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_style or self._in_jsonld:
            self._buf.append(data)


def jsonld_facts(blobs):
    facts = {"logo": [], "name": [], "sameAs": []}

    def walk(node):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == "logo":
                    if isinstance(v, str):
                        facts["logo"].append(v)
                    elif isinstance(v, dict) and isinstance(v.get("url"), str):
                        facts["logo"].append(v["url"])
                elif k == "name" and isinstance(v, str) and str(node.get("@type", "")) in (
                        "Organization", "Brand", "LocalBusiness", "Store", "OnlineStore", "WebSite"):
                    facts["name"].append(v)
                elif k == "sameAs":
                    facts["sameAs"].extend([v] if isinstance(v, str) else [x for x in v if isinstance(x, str)])
                walk(v)
        elif isinstance(node, list):
            for x in node:
                walk(x)

    for blob in blobs:
        try:
            walk(json.loads(blob.strip()))
        except ValueError:
            continue
    return {k: list(dict.fromkeys(v)) for k, v in facts.items()}


def google_font_families(href: str):
    q = urllib.parse.urlparse(href).query
    fams = []
    for val in urllib.parse.parse_qs(q).get("family", []):
        for fam in val.split("|"):
            name, _, spec = fam.partition(":")
            fams.append((name.replace("+", " ").strip(), spec))
    return fams


# ---------------------------------------------------------------- CSS analysis
class CssStats:
    def __init__(self):
        self.colors = Counter()
        self.by_kind = defaultdict(Counter)
        self.low_alpha = 0
        self.vars = {}
        self.font_primary = Counter()
        self.font_vars = {}
        self.fontface = defaultdict(set)
        self.imports = []

    def add_color_value(self, kind: str, value: str, var_name: str = ""):
        for m in COLOR_RE.finditer(value):
            parsed = parse_color(m.group(0))
            if not parsed:
                continue
            hx, alpha = parsed
            if alpha < 0.35:
                self.low_alpha += 1
                continue
            self.colors[hx] += 1
            self.by_kind[hx][kind] += 1
            if var_name and var_name not in self.vars:
                self.vars[var_name] = hx
        if var_name and var_name not in self.vars:
            for word in re.findall(r"\b(white|black)\b", value.lower()):
                self.vars[var_name] = NAMED_COLORS[word]
                break

    def add_font_stack(self, value: str, var_name: str = ""):
        value = re.sub(r"var\([^)]*\)", "", value.replace("!important", ""))
        fams = []
        for part in value.split(","):
            name = part.strip().strip("'\"").strip()
            if not name or "(" in name or ")" in name or len(name) > 60 or name.lower() in FONT_KEYWORDS:
                continue
            fams.append(name)
        if not fams:
            return
        if var_name:
            self.font_vars.setdefault(var_name, ", ".join(fams))
        self.font_primary[fams[0]] += 1

    def feed(self, css: str):
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        for m in re.finditer(r"@import\s+(?:url\()?['\"]?([^'\")\s;]+)", css):
            self.imports.append(m.group(1))
        for m in re.finditer(r"@font-face\s*\{([^{}]*)\}", css, flags=re.I):
            body = m.group(1)
            fam = re.search(r"font-family\s*:\s*([^;]+)", body, re.I)
            if fam:
                name = fam.group(1).strip().strip("'\"")
                for src in re.findall(r"url\(\s*['\"]?([^'\")]+)", body):
                    src = src.strip()
                    self.fontface[name].add("(data-uri)" if src.startswith("data:")
                                            else src.split("?")[0].rsplit("/", 1)[-1])
        css = re.sub(r"@font-face\s*\{[^{}]*\}", "", css, flags=re.I)
        for block in re.findall(r"\{([^{}]*)\}", css):
            self.feed_declarations(block)

    def feed_declarations(self, block: str):
        for decl in block.split(";"):
            if ":" not in decl:
                continue
            prop, _, value = decl.partition(":")
            prop = prop.strip().lower()
            value = value.strip()
            if not prop or not value:
                continue
            if prop.startswith("--"):
                trip = TRIPLET_RE.match(value)
                if trip and all(int(x) <= 255 for x in trip.groups()):
                    # Shopify-style themes store colours as "179,78,51"
                    self.add_color_value("variabel", "rgb(%s,%s,%s)" % trip.groups(), prop)
                    continue
                fontish = ("font" in prop and "family" in prop) or (
                    re.search(r"--font(-|$)", prop) and ("," in value or "'" in value or '"' in value))
                if fontish and not COLOR_RE.search(value) and not re.search(r"\d(px|rem|em|%)", value):
                    self.add_font_stack(value, prop)
                    continue
                self.add_color_value("variabel", value, prop)
            elif prop == "font-family":
                self.add_font_stack(value)
            elif prop == "color":
                self.add_color_value("teks", value)
            elif prop.startswith("background"):
                self.add_color_value("latar", value)
            elif prop.startswith(("border", "outline")):
                self.add_color_value("border", value)
            elif prop in ("box-shadow", "text-shadow", "filter"):
                continue
            else:
                self.add_color_value("lainnya", value)


VAR_PRIORITY = re.compile(r"primary|secondary|brand|accent|main|base|background|bg|foreground|text|"
                          r"heading|link|button|btn|cta|surface|ink|paper", re.I)
FRAMEWORK_VAR = re.compile(r"^--(docsearch|ifm-|tw-|bs-|swiper|toastify|plyr|fa-|rsbs|chakra|mantine|"
                           r"mui|radix|wp--preset--color--(black|white|cyan|vivid|light-green|luminous|pale))", re.I)


def var_rank(name: str) -> tuple:
    return (1 if FRAMEWORK_VAR.search(name) else 0, 0 if VAR_PRIORITY.search(name) else 1, name)


# ---------------------------------------------------------------- main flow
def absolute(base: str, href: str) -> str:
    return urllib.parse.urljoin(base, href.strip())


def run(url: str, max_css: int, timeout: float, any_origin: bool) -> dict:
    report = {"input": url, "fetched_at": _dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
              "notes": [], "files": []}
    if re.match(r"^[a-z][a-z0-9+.-]*://", url, re.I) and not re.match(r"^https?://", url, re.I):
        report["error"] = "hanya alamat http:// atau https:// yang bisa dibaca."
        return report
    if not re.match(r"^https?://", url, re.I):
        url = "https://" + url
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        report["error"] = "URL tidak valid. Contoh: https://namabrand.com"
        return report
    host = parsed.hostname or ""
    if any(host == d or host.endswith("." + d) for d in LOGIN_WALLED):
        report["notes"].append(
            "Halaman sosmed/marketplace sering butuh login atau JavaScript, jadi hasilnya bisa kosong. "
            "Jangan login atas nama pemilik. Lebih baik: website brand, atau 6-9 screenshot postingan "
            "terbaik dari pemilik lalu jalankan extract_palette.py pada screenshot itu.")
    try:
        page = fetch(url, timeout)
    except FetchError as exc:
        report["error"] = str(exc)
        return report
    report.update({"final_url": page["final"], "status": page["status"]})
    report["files"].append({"url": page["final"], "status": f"OK {page['bytes'] // 1024} KB" +
                            (" (dipotong 3 MB)" if page["truncated"] else "")})
    if "html" not in page["ctype"].lower() and "<html" not in page["text"][:2000].lower():
        report["error"] = f"bukan halaman HTML (Content-Type: {page['ctype'] or 'tidak ada'})."
        return report

    p = PageParser()
    try:
        p.feed(page["text"])
    except Exception as exc:  # malformed HTML should not kill the report
        report["notes"].append(f"HTML tidak rapi, sebagian dilewati ({exc.__class__.__name__}).")
    base = page["final"]
    base_site = site_key(urllib.parse.urlparse(base).hostname or "")

    stats = CssStats()
    for css in p.styles:
        stats.feed(css)
    for decl in p.inline_styles:
        stats.feed_declarations(decl)
    for attr, val in p.svg_attrs:
        stats.add_color_value("svg/atribut" if attr in ("fill", "stroke", "stop-color") else "lainnya", val)

    # Linked stylesheets: same site first, then platform CDNs, vendor CSS skipped.
    candidates = []
    for href in dict.fromkeys(p.stylesheets):
        full = absolute(base, href)
        h = urllib.parse.urlparse(full).hostname or ""
        if "fonts.googleapis.com" in full or "use.typekit.net" in full or "fonts.bunny.net" in full:
            continue
        fname = urllib.parse.urlparse(full).path.rsplit("/", 1)[-1]
        if VENDOR_CSS.search(fname.rsplit(".", 1)[0]):
            report["files"].append({"url": full, "status": "dilewati (CSS vendor/library)"})
            continue
        bonus = 0 if THEME_CSS.search(fname) else 1
        bonus = 2 if re.search(r"vendor|plugin|lib", fname, re.I) else bonus
        if site_key(h) == base_site:
            candidates.append((0 + bonus, full))
        elif any(h == c or h.endswith("." + c) or h.endswith(c) for c in PLATFORM_CDNS):
            candidates.append((0 + bonus, full))
        elif any_origin:
            candidates.append((3 + bonus, full))
        else:
            report["files"].append({"url": full, "status": "dilewati (origin lain; pakai --any-origin)"})
    candidates.sort(key=lambda x: x[0])
    for i, (_prio, full) in enumerate(candidates):
        if i >= max_css:
            report["files"].append({"url": full, "status": f"dilewati (batas --max-css {max_css})"})
            continue
        try:
            css = fetch(full, timeout, accept="text/css,*/*;q=0.1")
            stats.feed(css["text"])
            report["files"].append({"url": full, "status": f"OK {css['bytes'] // 1024} KB"})
        except FetchError as exc:
            report["files"].append({"url": full, "status": f"gagal: {exc}"})

    font_links = list(dict.fromkeys(p.font_links + [absolute(base, i) for i in stats.imports
                                                     if "fonts.googleapis.com" in i or "typekit" in i]))
    google = []
    for href in font_links:
        if "fonts.googleapis.com" in href:
            google.extend(google_font_families(href))
    google_names = {g[0].lower() for g in google}

    # Colours
    colors = []
    for hx, n in stats.colors.most_common(14):
        kinds = stats.by_kind[hx]
        rgb = hex_rgb(hx)
        colors.append({"hex": hx, "uses": n, "text": kinds.get("teks", 0), "background": kinds.get("latar", 0),
                       "border": kinds.get("border", 0), "variable": kinds.get("variabel", 0),
                       "other": kinds.get("lainnya", 0) + kinds.get("svg/atribut", 0),
                       "contrast_white": round(contrast(rgb, (255, 255, 255)), 2),
                       "contrast_black": round(contrast(rgb, (0, 0, 0)), 2)})
    var_items = sorted(stats.vars.items(), key=lambda kv: var_rank(kv[0]))

    # Fonts
    fonts = []
    for name, n in stats.font_primary.most_common(10):
        low = name.lower()
        if low in GENERIC_FONTS:
            continue
        if low in google_names:
            src, lic = "Google Fonts", "OFL/Apache: bebas komersial (cek halaman font)"
        elif name in stats.fontface or low in {k.lower() for k in stats.fontface}:
            src, lic = "@font-face (file di server situs)", "tanya pemilik: lisensi web belum tentu boleh untuk desain/cetak"
        elif low in SYSTEM_FONTS:
            src, lic = "font sistem", "tidak dibawa; pilih font brand sendiri"
        elif any("typekit" in f for f in font_links):
            src, lic = "kemungkinan Adobe Fonts", "hanya untuk pelanggan Adobe; jangan disalin"
        else:
            src, lic = "tidak jelas", "cek nama font + lisensinya"
        fonts.append({"family": name, "uses": n, "source": src, "license": lic})

    # Logo / images
    logos = []
    facts = jsonld_facts(p.jsonld)
    for u in facts["logo"]:
        logos.append({"kind": "JSON-LD logo", "url": absolute(base, u)})
    for img in p.logo_imgs[:5]:
        logos.append({"kind": "img logo" + (f" (alt: {img['alt'][:40]})" if img["alt"] else ""),
                      "url": absolute(base, img["src"])})
    for img in p.header_imgs:
        logos.append({"kind": "gambar di header/nav", "url": absolute(base, img["src"])})
    if p.logo_svgs:
        logos.append({"kind": f"SVG inline bertanda logo ({p.logo_svgs}x)",
                      "url": "di dalam HTML; warnanya ikut terhitung di tabel warna (svg/atribut)"})
    for key in ("og:image", "twitter:image"):
        if p.meta.get(key):
            logos.append({"kind": key, "url": absolute(base, p.meta[key])})
    for ic in p.icons[:4]:
        extra = f" {ic['sizes']}" if ic["sizes"] else ""
        extra += f" color {ic['color']}" if ic["color"] else ""
        logos.append({"kind": f"icon ({ic['rel']}{extra})", "url": absolute(base, ic["href"])})
    seen = set()
    logos = [x for x in logos if not (x["url"] in seen or seen.add(x["url"]))]

    social = {}
    for href in p.links + facts["sameAs"]:
        h = (urllib.parse.urlparse(href).hostname or "").lower()
        for dom, label in SOCIAL.items():
            if (h == dom or h.endswith("." + dom)) and site_key(h) != base_site:
                social.setdefault(label, href)

    skipped_origin = sum(1 for f in report["files"] if "origin lain" in f["status"])
    if skipped_origin and not candidates:
        report["notes"].append(f"{skipped_origin} stylesheet ada di domain lain (CDN) dan belum dibaca, jadi font dan "
                               "warna utama bisa terlewat. Jalankan lagi dengan --any-origin kalau perlu.")
    if len(stats.colors) < 3 and not candidates:
        report["notes"].append("Sedikit sekali CSS terbaca: halaman mungkin dirender JavaScript atau CSS-nya "
                               "di domain lain. Pakai browser tool, --any-origin, atau screenshot.")
    if stats.low_alpha:
        report["notes"].append(f"{stats.low_alpha} warna transparan (alpha < 0.35, biasanya bayangan/overlay) diabaikan.")
    if any("shopify" in f["url"] or "wix" in f["url"] for f in report["files"]):
        report["notes"].append("Situs memakai platform toko online: sebagian warna bisa warna bawaan tema, bukan "
                               "warna brand. Cocokkan dengan logo.")

    report.update({
        "title": " ".join(p.title.split()),
        "lang": p.lang,
        "description": p.meta.get("description") or p.meta.get("og:description", ""),
        "site_name": p.meta.get("og:site_name", "") or (facts["name"][0] if facts["name"] else ""),
        "theme_color": p.meta.get("theme-color", ""),
        "colors": colors,
        "color_vars": [{"name": k, "hex": v} for k, v in var_items[:25]],
        "color_vars_total": len(var_items),
        "fonts": fonts,
        "font_vars": [{"name": k, "value": v} for k, v in list(stats.font_vars.items())[:8]],
        "fontface": {k: sorted(v)[:4] for k, v in stats.fontface.items()},
        "google_fonts": [{"family": f, "spec": s} for f, s in google],
        "font_links": font_links,
        "logo_candidates": logos[:12],
        "social": social,
    })
    return report


def to_markdown(r: dict) -> str:
    out = [f"# Site tokens: {r.get('final_url') or r['input']}", ""]
    out.append(f"Diambil: {r['fetched_at']} · 1 halaman + CSS (lihat tabel file) · alat: extract_site_tokens.py")
    if r.get("error"):
        out += ["", f"**GAGAL:** {r['error']}", ""]
        for n in r.get("notes", []):
            out.append(f"- {n}")
        out.append("- Jalan lain: minta pemilik mengirim file logo + 3-5 screenshot website/postingan, "
                   "lalu jalankan extract_palette.py pada file itu.")
        return "\n".join(out)
    out += ["", "| Hal | Isi |", "|---|---|"]
    for label, key in (("Judul", "title"), ("Nama situs", "site_name"), ("Deskripsi (meta)", "description"),
                       ("Bahasa (html lang)", "lang"), ("theme-color", "theme_color")):
        val = (r.get(key) or "-").replace("|", "/")
        out.append(f"| {label} | {val[:220]} |")

    out += ["", "## Warna dari CSS (urut jumlah pemakaian)", "",
            "| # | HEX | Dipakai | Teks | Latar | Border | Variabel | Lainnya | Kontras vs putih | vs hitam |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for i, c in enumerate(r["colors"], 1):
        out.append(f"| {i} | `{c['hex']}` | {c['uses']} | {c['text']} | {c['background']} | {c['border']} | "
                   f"{c['variable']} | {c['other']} | {c['contrast_white']}:1 | {c['contrast_black']}:1 |")
    if not r["colors"]:
        out.append("| - | tidak ada warna terbaca | | | | | | | | |")

    if r["color_vars"]:
        out += ["", f"## Variabel CSS berwarna ({len(r['color_vars'])} dari {r['color_vars_total']}; "
                    "nama brand/primary/accent/bg/text didahulukan, variabel framework terakhir)", "",
                "| Variabel | HEX |", "|---|---|"]
        for v in r["color_vars"]:
            out.append(f"| `{v['name']}` | `{v['hex']}` |")

    out += ["", "## Font", "", "| Font (pilihan pertama di stack) | Dipakai | Sumber | Lisensi |", "|---|---|---|---|"]
    for f in r["fonts"]:
        out.append(f"| {f['family']} | {f['uses']} | {f['source']} | {f['license']} |")
    if not r["fonts"]:
        out.append("| - | tidak ada font khusus terbaca | | |")
    if r["google_fonts"]:
        out.append("")
        out.append("Google Fonts dimuat: " + ", ".join(
            f"{g['family']}" + (f" ({g['spec']})" if g["spec"] else "") for g in r["google_fonts"]))
    if r["fontface"]:
        out.append("")
        out.append("@font-face (self-hosted): " + "; ".join(
            f"{k}: {', '.join(v)}" for k, v in r["fontface"].items()))
    if r["font_vars"]:
        out.append("")
        out.append("Variabel font: " + "; ".join(f"`{v['name']}` = {v['value'][:80]}" for v in r["font_vars"]))
    if any("typekit" in u for u in r["font_links"]):
        out.append("")
        out.append("Adobe Fonts (Typekit) terdeteksi: font ini tidak boleh disalin; pilih padanan Google Fonts.")

    out += ["", "## Kandidat logo & gambar (belum diunduh)", "", "| Jenis | URL |", "|---|---|"]
    for lg in r["logo_candidates"]:
        out.append(f"| {lg['kind']} | {lg['url']} |")
    if not r["logo_candidates"]:
        out.append("| - | tidak ada |")

    if r["social"]:
        out += ["", "## Tautan sosial/toko", ""]
        for label, href in r["social"].items():
            out.append(f"- {label}: {href}")

    out += ["", "## File yang dibaca", "", "| URL | Status |", "|---|---|"]
    for f in r["files"]:
        out.append(f"| {f['url'][:120]} | {f['status']} |")

    out += ["", "## Catatan", ""]
    for n in r["notes"]:
        out.append(f"- {n}")
    out.append("- Semua angka di atas = petunjuk. Warna primary diambil dari logo dulu (extract_palette.py); "
               "warna web yang paling sering biasanya teks/latar. Tulis sumber: URL + tanggal akses.")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Summarise brand tokens (colours, fonts, logo) of one public web page.")
    ap.add_argument("url", help="public page, e.g. https://namabrand.com")
    ap.add_argument("--max-css", type=int, default=5, help="max linked stylesheets to read (default 5)")
    ap.add_argument("--timeout", type=float, default=15.0, help="seconds per request (default 15)")
    ap.add_argument("--any-origin", action="store_true", help="also read stylesheets from other origins")
    ap.add_argument("--json", metavar="OUT", help="also write JSON to OUT ('-' = print JSON only)")
    args = ap.parse_args(argv)

    report = run(args.url, max(0, args.max_css), args.timeout, args.any_origin)
    if args.json == "-":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(to_markdown(report))
        if args.json:
            Path(args.json).parent.mkdir(parents=True, exist_ok=True)
            Path(args.json).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"\nJSON: {args.json}")
    return 1 if report.get("error") else 0


if __name__ == "__main__":
    sys.exit(main())
