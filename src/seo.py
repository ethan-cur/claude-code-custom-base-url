"""Shared <head> extras: Open Graph + JSON-LD (TechArticle, BreadcrumbList, optional FAQPage)."""
import html
import json
import re

BASE = "https://ethan-cur.github.io/claude-code-custom-base-url"
SITE_NAME = "Custom Base URL guides"
DATE_PUBLISHED = "2026-12-05"
DATE_MODIFIED = "2026-12-05"
OG_LOCALE = {
    "en": "en_US",
    "zh": "zh_CN",
    "ru": "ru_RU",
    "pt": "pt_BR",
    "ko": "ko_KR",
    "de": "de_DE",
    "es": "es_ES",
    "id": "id_ID",
    "ja": "ja_JP",
    "tr": "tr_TR",
    "vi": "vi_VN",
}
CRUMB_LABELS = {
    "guides": "Setup cheat sheet",
    "zh": "中文",
    "ru": "Русский",
    "pt": "Português",
    "ko": "한국어",
    "de": "Deutsch",
    "es": "Español",
    "id": "Indonesia",
    "ja": "日本語",
    "tr": "Türkçe",
    "vi": "Tiếng Việt",
    "antigravity": "Antigravity CLI",
    "opencode": "OpenCode",
    "codex": "Codex CLI",
    "team": "Team plan",
    "partner-faq": "Partner FAQ",
    "gemini": "Gemini setup",
    "reseller": "Partner program",
    "troubleshooting": "Troubleshooting",
    "env-vars": "Environment variables",
    "cursor-cline": "Cursor and Cline",
    "compare": "Evaluate a relay",
}


def _path_parts(canonical):
    prefix = BASE + "/"
    if canonical.rstrip("/") == BASE:
        return []
    rest = canonical[len(prefix):].strip("/")
    return [p for p in rest.split("/") if p]


def breadcrumbs(canonical, title):
    items = [{
        "@type": "ListItem",
        "position": 1,
        "name": SITE_NAME,
        "item": BASE + "/",
    }]
    acc = BASE
    parts = _path_parts(canonical)
    for i, part in enumerate(parts):
        acc += "/" + part
        is_last = i == len(parts) - 1
        name = title if is_last else CRUMB_LABELS.get(part, part)
        items.append({
            "@type": "ListItem",
            "position": i + 2,
            "name": name,
            "item": acc + "/",
        })
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def tech_article(title, desc, canonical, lang):
    return {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": title,
        "description": desc,
        "inLanguage": lang,
        "url": canonical,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonical},
        "datePublished": DATE_PUBLISHED,
        "dateModified": DATE_MODIFIED,
        "author": {
            "@type": "Person",
            "name": "Ethan Lyu",
            "url": "https://github.com/ethan-cur",
        },
        "publisher": {
            "@type": "Organization",
            "name": "QCode",
            "url": "https://qcode.cc",
            "description": "Independent API service",
        },
        "isAccessibleForFree": True,
    }


def howto_page(name, desc, steps, url=None):
    """steps: list of (name, text)."""
    out = {
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": name,
        "description": desc,
        "step": [
            {
                "@type": "HowToStep",
                "position": i + 1,
                "name": n,
                "text": txt,
            }
            for i, (n, txt) in enumerate(steps)
            if (n or "").strip() and (txt or "").strip()
        ],
    }
    if url:
        out["url"] = url
    return out if out["step"] else None


def faq_page(pairs):
    """pairs: list of (question, answer_plain_text)."""
    entities = []
    for q, a in pairs:
        q, a = (q or "").strip(), (a or "").strip()
        if not q or not a:
            continue
        entities.append({
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a},
        })
    if not entities:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": entities}


def extract_faq_pairs(html_body):
    """Pull (h2 text, following block text) pairs from a page body."""
    parts = re.split(r"<h2[^>]*>", html_body, flags=re.I)
    pairs = []
    for chunk in parts[1:]:
        m = re.match(r"(.*?)</h2>(.*)", chunk, flags=re.I | re.S)
        if not m:
            continue
        q = _strip_tags(m.group(1))
        rest = m.group(2)
        nxt = re.search(r"<h2\b", rest, flags=re.I)
        ans_html = rest[:nxt.start()] if nxt else rest
        a = _strip_tags(ans_html)
        if q and a:
            pairs.append((q, a))
    return pairs


def _strip_tags(s):
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.I)
    s = re.sub(r"</(p|div|td|th|tr|li|h\d|blockquote)>", " ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def head_extras(title, desc, canonical, lang, alternates=None, faq=None, howto=None, add_self_hreflang=False):
    E = html.escape
    og_locale = OG_LOCALE.get(lang, "en_US")
    parts = []
    if add_self_hreflang and not alternates:
        parts.append(f'<link rel="alternate" hreflang="{E(lang)}" href="{E(canonical)}">')
        parts.append(f'<link rel="alternate" hreflang="x-default" href="{E(canonical)}">')
    parts += [
        '<meta property="og:type" content="article">',
        f'<meta property="og:site_name" content="{E(SITE_NAME)}">',
        f'<meta property="og:title" content="{E(title)}">',
        f'<meta property="og:description" content="{E(desc)}">',
        f'<meta property="og:url" content="{E(canonical)}">',
        f'<meta property="og:locale" content="{E(og_locale)}">',
    ]
    seen_loc = {og_locale}
    if alternates:
        for l, _u in alternates:
            if l in ("x-default", lang):
                continue
            loc = OG_LOCALE.get(l)
            if loc and loc not in seen_loc:
                parts.append(f'<meta property="og:locale:alternate" content="{E(loc)}">')
                seen_loc.add(loc)
    graph = [tech_article(title, desc, canonical, lang), breadcrumbs(canonical, title)]
    if faq:
        graph.append(faq)
    if howto:
        graph.append(howto)
    ld = json.dumps(graph, ensure_ascii=False, separators=(",", ":"))
    ld = ld.replace("<", "\\u003c")
    parts.append(f'<script type="application/ld+json">{ld}</script>')
    return "\n".join(parts) + "\n"
