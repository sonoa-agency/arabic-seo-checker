#!/usr/bin/env python3
"""seo_check.py - a small on-page SEO checker for Arabic and bilingual sites.

Checks one URL and reports: title and description length, H1, canonical,
hreflang alternates (including the English version and x-default), and
whether the page's dir attribute matches its language (RTL for Arabic).

Standard library only. No install, no API key, no dependencies.

Usage:
    python3 seo_check.py https://sonoa.online/
    python3 seo_check.py https://sonoa.online/ --json
    python3 seo_check.py https://sonoa.online/ --check-alternates
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

VERSION = "1.0"
USER_AGENT = (
    "arabic-seo-checker/" + VERSION
    + " (+https://github.com/sonoa-agency/arabic-seo-checker)"
)

# Languages written right to left.
RTL_LANGS = {
    "ar", "arc", "bal", "ckb", "dv", "fa", "he", "ks", "ku", "ps",
    "sd", "ug", "ur", "yi",
}

TITLE_MIN, TITLE_MAX = 15, 60
DESC_MIN, DESC_MAX = 50, 160

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"


class PageParser(HTMLParser):
    """Collects the head signals we care about from one HTML document."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_attrs = {}
        self.title = None
        self.metas = []
        self.links = []
        self.h1_texts = []
        self._in_head = False
        self._in_title = False
        self._title_parts = []
        self._in_h1 = False
        self._h1_parts = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.html_attrs = a
        elif tag == "head":
            self._in_head = True
        elif tag == "title" and self._in_head:
            self._in_title = True
            self._title_parts = []
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "link":
            self.links.append(a)
        elif tag == "h1":
            self._in_h1 = True
            self._h1_parts = []

    def handle_endtag(self, tag):
        if tag == "head":
            self._in_head = False
        if tag == "title" and self._in_title:
            self._in_title = False
            self.title = " ".join("".join(self._title_parts).split())
        elif tag == "h1" and self._in_h1:
            self._in_h1 = False
            self.h1_texts.append(" ".join("".join(self._h1_parts).split()))

    def handle_data(self, data):
        if self._in_title:
            self._title_parts.append(data)
        if self._in_h1:
            self._h1_parts.append(data)


def fetch(url, timeout):
    """Return (status, final_url, html_text)."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Encoding": "identity",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.status, resp.geturl(), raw.decode(charset, errors="replace")


def meta_content(metas, name):
    for m in metas:
        if (m.get("name") or "").lower() == name.lower():
            return m.get("content", "")
    return None


def link_hrefs(links, rel):
    return [l.get("href", "") for l in links if rel in (l.get("rel") or "").lower().split()]


def normalize(url):
    """Compare canonical URLs without trailing slash or query noise."""
    p = urllib.parse.urlsplit(url)
    path = p.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower(), path, p.query, ""))


def row(name, status, detail):
    return {"check": name, "status": status, "detail": detail}


def short(text, limit=58):
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def check_page(url, timeout=15, check_alternates=False):
    status_code, final_url, html = fetch(url, timeout)
    p = PageParser()
    p.feed(html)

    rows = []
    rows.append(row("HTTP", PASS if status_code == 200 else WARN, str(status_code)))

    lang = (p.html_attrs.get("lang") or "").strip()
    dir_attr = (p.html_attrs.get("dir") or "").strip().lower()
    base_lang = lang.split("-")[0].lower() if lang else ""
    expected_rtl = base_lang in RTL_LANGS

    # language
    if lang:
        rows.append(row("lang", PASS, lang))
    else:
        rows.append(row("lang", WARN, "missing <html lang>"))

    # dir / RTL
    if expected_rtl:
        if dir_attr == "rtl":
            rows.append(row("dir (RTL)", PASS, 'dir="rtl" on <html>'))
        elif dir_attr == "":
            rows.append(row("dir (RTL)", FAIL, 'lang="%s" but no dir="rtl"' % lang))
        else:
            rows.append(row("dir (RTL)", FAIL, 'lang="%s" but dir="%s"' % (lang, dir_attr)))
    else:
        if dir_attr in ("", "ltr"):
            rows.append(row("dir", PASS, dir_attr or "default (ltr)"))
        else:
            rows.append(row("dir", WARN, 'dir="%s" on a non-RTL page (lang="%s")' % (dir_attr, lang or "?")))

    # title
    title = p.title or ""
    if not title:
        rows.append(row("title", FAIL, "missing or empty"))
    else:
        rows.append(row("title", PASS, "%d chars - %s" % (len(title), short(title))))
        if len(title) < TITLE_MIN:
            rows.append(row("title length", WARN, "%d chars, aim for %d-%d" % (len(title), TITLE_MIN, TITLE_MAX)))
        elif len(title) > TITLE_MAX:
            rows.append(row("title length", WARN, "%d chars, over %d - search results may cut it" % (len(title), TITLE_MAX)))
        else:
            rows.append(row("title length", PASS, "%d chars, within %d-%d" % (len(title), TITLE_MIN, TITLE_MAX)))

    # meta description
    desc = meta_content(p.metas, "description")
    if desc is None:
        rows.append(row("meta description", FAIL, "missing"))
    elif not desc.strip():
        rows.append(row("meta description", FAIL, "present but empty"))
    else:
        rows.append(row("meta description", PASS, "%d chars" % len(desc)))
        if len(desc) < DESC_MIN:
            rows.append(row("description length", WARN, "%d chars, aim for %d-%d" % (len(desc), DESC_MIN, DESC_MAX)))
        elif len(desc) > DESC_MAX:
            rows.append(row("description length", WARN, "%d chars, over %d" % (len(desc), DESC_MAX)))
        else:
            rows.append(row("description length", PASS, "%d chars, within %d-%d" % (len(desc), DESC_MIN, DESC_MAX)))

    # h1
    n_h1 = len(p.h1_texts)
    if n_h1 == 1:
        rows.append(row("h1", PASS, "1 - %s" % short(p.h1_texts[0])))
    elif n_h1 == 0:
        rows.append(row("h1", FAIL, "no <h1> on the page"))
    else:
        rows.append(row("h1", WARN, "%d <h1> tags, keep it to one" % n_h1))

    # canonical
    canonicals = link_hrefs(p.links, "canonical")
    if not canonicals:
        rows.append(row("canonical", FAIL, "missing"))
    else:
        canonical = canonicals[0]
        if not urllib.parse.urlsplit(canonical).scheme:
            rows.append(row("canonical", FAIL, "not an absolute URL: %s" % canonical))
        elif normalize(canonical) == normalize(final_url):
            rows.append(row("canonical", PASS, "self-referencing - %s" % canonical))
        else:
            rows.append(row("canonical", WARN, "points elsewhere - %s (page is %s)" % (canonical, final_url)))

    # hreflang
    alternates = []
    for l in p.links:
        rels = (l.get("rel") or "").lower().split()
        hl = l.get("hreflang")
        if "alternate" in rels and hl:
            alternates.append({"lang": hl, "href": l.get("href", "")})
    if not alternates:
        rows.append(row("hreflang", WARN, "no hreflang alternates"))
    else:
        langs = [a["lang"] for a in alternates]
        others = [a["lang"] for a in alternates if a["lang"].lower() != lang.lower()]
        has_en = any(l.lower().startswith("en") for l in langs)
        has_x = any(l.lower() == "x-default" for l in langs)
        detail = "%d alternates (%s)" % (len(alternates), ", ".join(langs))
        if not others:
            rows.append(row("hreflang", WARN, detail + " - no other-language version"))
        else:
            rows.append(row("hreflang", PASS, detail))
        rows.append(row(
            "hreflang English",
            PASS if has_en else WARN,
            "en alternate present" if has_en else "no en alternate",
        ))
        rows.append(row(
            "hreflang x-default",
            PASS if has_x else WARN,
            "x-default present" if has_x else "no x-default",
        ))
        if check_alternates:
            rows.extend(check_reciprocal(alternates, final_url, timeout))

    # robots
    robots = meta_content(p.metas, "robots") or ""
    if "noindex" in robots.lower():
        rows.append(row("robots", WARN, "noindex - this page is kept out of search"))
    else:
        rows.append(row("robots", PASS, "indexable"))

    return {
        "url": url,
        "final_url": final_url,
        "checked_at": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z"),
        "lang": lang,
        "dir": dir_attr,
        "title": title,
        "description": desc or "",
        "h1": p.h1_texts,
        "canonical": canonicals[0] if canonicals else None,
        "hreflang": alternates,
        "checks": rows,
    }


def check_reciprocal(alternates, page_url, timeout):
    """Verify each alternate links back to this page."""
    rows = []
    for a in alternates:
        href = a["href"]
        if not href or a["lang"].lower() == "x-default":
            continue
        try:
            _, _, other_html = fetch(href, timeout)
            other = PageParser()
            other.feed(other_html)
            back = [
                l.get("href", "")
                for l in other.links
                if "alternate" in (l.get("rel") or "").lower().split() and l.get("hreflang")
            ]
            ok = any(normalize(b) == normalize(page_url) for b in back)
            rows.append(row(
                "hreflang back (%s)" % a["lang"],
                PASS if ok else WARN,
                "links back to this page" if ok else "no link back to %s" % page_url,
            ))
        except Exception as exc:  # network, timeout, bad URL
            rows.append(row("hreflang back (%s)" % a["lang"], WARN, "could not fetch: %s" % exc))
    return rows


def print_report(result):
    print("SEO check - %s" % result["final_url"])
    print("Checked %s  |  lang=%s  dir=%s" % (
        result["checked_at"], result["lang"] or "-", result["dir"] or "default"))
    print()
    width = max(len(r["check"]) for r in result["checks"]) + 2
    for r in result["checks"]:
        print("  %-6s %s %s" % (r["status"], r["check"].ljust(width), r["detail"]))
    counts = {s: sum(1 for r in result["checks"] if r["status"] == s) for s in (PASS, WARN, FAIL)}
    print()
    print("%d pass, %d warn, %d fail" % (counts[PASS], counts[WARN], counts[FAIL]))
    if counts[FAIL]:
        print("Fix the failures first: they cost you the basics in search and in sharing.")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Check one page for on-page SEO basics, with Arabic/RTL handling.")
    ap.add_argument("url", help="page URL to check")
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    ap.add_argument("--timeout", type=float, default=15, help="request timeout in seconds (default 15)")
    ap.add_argument("--check-alternates", action="store_true",
                    help="also fetch each hreflang alternate and check it links back")
    ap.add_argument("--version", action="version", version="seo_check " + VERSION)
    args = ap.parse_args(argv)

    if not urllib.parse.urlsplit(args.url).scheme:
        args.url = "https://" + args.url

    try:
        result = check_page(args.url, timeout=args.timeout,
                            check_alternates=args.check_alternates)
    except urllib.error.HTTPError as exc:
        print("HTTP error %s for %s" % (exc.code, args.url), file=sys.stderr)
        return 2
    except Exception as exc:
        print("Could not fetch %s: %s" % (args.url, exc), file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)

    return 1 if any(r["status"] == FAIL for r in result["checks"]) else 0


if __name__ == "__main__":
    sys.exit(main())
