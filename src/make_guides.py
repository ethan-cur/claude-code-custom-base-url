#!/usr/bin/env python3
"""Generate the multilingual cheat sheet (guides/), English deep-dive pages and sitemap.xml.
Run from the repo root: python3 src/make_guides.py"""
import html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from guides_data import T, LANGS, NAMES, BASE
from seo import extract_faq_pairs, faq_page, head_extras
from topic_pages import register as register_topic_pages
E = html.escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = "2026-12-05"
STYLE = '''body{margin:0;font:16px/1.65 system-ui,-apple-system,Segoe UI,Roboto,"Noto Sans",sans-serif;color:#1f2328}main{max-width:920px;margin:0 auto;padding:22px 18px 60px}
a{color:#0969da}nav{font-size:14px;padding:8px 0;border-bottom:1px solid #d8dee4;margin-bottom:8px}pre{background:#f6f8fa;padding:12px;border-radius:6px;overflow:auto;font:13px/1.45 ui-monospace,Menlo,Consolas,monospace}
code{background:#f6f8fa;padding:1px 4px;border-radius:4px;font-size:90%}pre code{background:none;padding:0}table{border-collapse:collapse;display:block;overflow:auto}
td,th{border:1px solid #d0d7de;padding:6px 10px;vertical-align:top}th{background:#f6f8fa}h1,h2{border-bottom:1px solid #d8dee4;padding-bottom:.3em}'''

def url_of(lang): return f"{BASE}/guides/" if lang == "en" else f"{BASE}/guides/{lang}/"

CLAUDE = '''export ANTHROPIC_BASE_URL="https://api.qcode.cc/api"
export ANTHROPIC_AUTH_TOKEN="cr_your_key"
# optional: export ANTHROPIC_MODEL="claude-opus-5-5"'''
CODEX = '''# ~/.codex/config.toml
model_provider = "qcode"
model = "gpt-6.2-sol"

[model_providers.qcode]
name = "qcode"
base_url = "https://api.qcode.cc/openai"
wire_api = "responses"
requires_openai_auth = true

# ~/.codex/auth.json
{ "OPENAI_API_KEY": "cr_your_key" }'''
AGY = '''export GOOGLE_GEMINI_BASE_URL="https://api.qcode.cc/gemini"
export GEMINI_API_KEY="cr_your_key"

# ~/.gemini/antigravity-cli/settings.json
{
  "modelProvider": "gemini",
  "model": "Gemini 4 Neon (High)"
}'''
OPENCODE = '''{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "google": {
      "options": { "baseURL": "https://api.qcode.cc/gemini/v1beta" }
    }
  }
}'''
CURL = '''KEY="cr_your_key"
curl -s https://api.qcode.cc/gemini/v1beta/models -H "x-goog-api-key: $KEY"
curl -s -o /dev/null -w '%{http_code}\\n' -X POST https://api.qcode.cc/api/v1/messages -H "x-api-key: $KEY"
curl -s -o /dev/null -w '%{http_code}\\n' -X POST https://api.qcode.cc/openai/v1/responses -H "Authorization: Bearer $KEY"'''
ROWS = [("Claude Code","ANTHROPIC_BASE_URL","https://api.qcode.cc/api"),
        ("Codex CLI","base_url + wire_api = \"responses\"","https://api.qcode.cc/openai"),
        ("OpenAI SDK / chat clients","base_url","https://api.qcode.cc/openai/v1"),
        ("Antigravity CLI (agy), Gemini CLI, @google/genai","GOOGLE_GEMINI_BASE_URL","https://api.qcode.cc/gemini"),
        ("OpenCode (google provider)","baseURL","https://api.qcode.cc/gemini/v1beta")]

def pre(s): return f"<pre><code>{E(s)}</code></pre>"

def page(title, desc, canonical, body, alternates=None, lang="en", faq=None, howto=None):
    alt = ""
    if alternates:
        for l, u in alternates: alt += f'<link rel="alternate" hreflang="{l}" href="{u}">\n'
        alt += f'<link rel="alternate" hreflang="x-default" href="{alternates[0][1]}">\n'
    extras = head_extras(title, desc, canonical, lang, alternates=alternates, faq=faq, howto=howto, add_self_hreflang=not alternates)
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{canonical}">
{alt}{extras}<style>{STYLE}</style></head>
<body><main>
{body}
</main></body></html>
'''

def write(rel, content):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(content)

URLS = [f"{BASE}/", f"{BASE}/zh/", f"{BASE}/ru/", f"{BASE}/pt/", f"{BASE}/ko/"]

# ---------- localized cheat sheet ----------
alts = [(l, url_of(l)) for l in LANGS]
SITE_NAV = f'<a href="{BASE}/">Base URL guide</a> · <a href="{BASE}/gemini/">Gemini</a> · <a href="{BASE}/antigravity/">Antigravity</a> · <a href="{BASE}/opencode/">OpenCode</a> · <a href="{BASE}/codex/">Codex</a> · <a href="{BASE}/team/">Team</a> · <a href="{BASE}/partner-faq/">Partner FAQ</a>'
for lang in LANGS:
    t = T[lang]
    langnav = " · ".join(f"<b>{NAMES[l]}</b>" if l == lang else f'<a href="{url_of(l)}" hreflang="{l}">{NAMES[l]}</a>' for l in LANGS)
    rows = "".join(f"<tr><td>{E(a)}</td><td><code>{E(b)}</code></td><td><code>{E(c)}</code></td></tr>" for a,b,c in ROWS)
    ai = f"<p><em>{t['ai']}</em></p>" if t["ai"] else ""
    if lang == "zh":
        more_topics = f'<a href="{BASE}/zh/troubleshooting/">排查报错</a> · <a href="{BASE}/zh/env-vars/">环境变量</a> · <a href="{BASE}/zh/cursor-cline/">Cursor / Cline</a> · <a href="{BASE}/zh/compare/">评估中转</a>'
    else:
        more_topics = f'<a href="{BASE}/troubleshooting/">Troubleshooting</a> · <a href="{BASE}/env-vars/">Env vars</a> · <a href="{BASE}/cursor-cline/">Cursor / Cline</a> · <a href="{BASE}/compare/">Evaluate a relay</a>'
    body = f'''<nav>{langnav}</nav>
<h1>{t['h1']}</h1>
<p>{t['intro']}</p>
<h2>{t['h_tbl']}</h2>
<table><thead><tr><th>{t['th'][0]}</th><th>{t['th'][1]}</th><th>{t['th'][2]}</th></tr></thead><tbody>{rows}</tbody></table>
<p>{t['note_tbl']}</p>
<h2>{t['h_claude']}</h2><p>{t['p_claude']}</p>{pre(CLAUDE)}
<h2>{t['h_codex']}</h2><p>{t['p_codex']}</p>{pre(CODEX)}
<h2>{t['h_agy']}</h2><p>{t['p_agy']}</p>{pre(AGY)}
<h2>{t['h_opencode']}</h2><p>{t['p_opencode']}</p>{pre(OPENCODE)}
<h2>{t['h_check']}</h2><p>{t['p_check']}</p>{pre(CURL)}
<h2>{t['h_team']}</h2><p>{t['p_team']}</p>
<h2>{t['h_partner']}</h2><p>{t['p_partner'].replace('__B__', BASE)}</p>
<p>{t['more']}: {more_topics} · <a href="{BASE}/gemini/">Gemini</a> · <a href="{BASE}/antigravity/">Antigravity CLI</a> · <a href="{BASE}/opencode/">OpenCode</a> · <a href="{BASE}/codex/">Codex</a> · <a href="https://docs.qcode.cc">docs.qcode.cc</a></p>
<p><em>{t['foot']}</em></p>{ai}'''
    rel = "guides/index.html" if lang == "en" else f"guides/{lang}/index.html"
    write(rel, page(t["title"], t["desc"], url_of(lang), body, alts, lang))
    URLS.append(url_of(lang))

# ---------- English deep-dive pages ----------
def en_nav(cur, alt_zh=None):
    items = [("", "Base URL guide"), ("guides/", "Cheat sheet"), ("troubleshooting/", "Troubleshooting"), ("env-vars/", "Env vars"), ("cursor-cline/", "Cursor / Cline"), ("models/", "New models"), ("gemini/", "Gemini"), ("antigravity/", "Antigravity"), ("opencode/", "OpenCode"), ("codex/", "Codex"), ("compare/", "Compare"), ("team/", "Team"), ("partner-faq/", "Partner FAQ")]
    out = []
    for path, label in items:
        out.append(f"<b>{label}</b>" if path == cur else f'<a href="{BASE}/{path}">{label}</a>')
    tail = f' · <a href="https://github.com/ethan-cur/claude-code-custom-base-url">GitHub</a></nav>'
    if alt_zh:
        tail = f' · <a href="{BASE}/{alt_zh}" hreflang="zh">中文</a>' + tail
    return "<nav>" + " · ".join(out) + tail

def zh_topic_nav(cur):
    items = [("zh/", "Base URL 指南"), ("guides/zh/", "速查表"), ("zh/troubleshooting/", "排查报错"), ("zh/env-vars/", "环境变量"), ("zh/cursor-cline/", "Cursor / Cline"), ("zh/compare/", "评估中转"), ("gemini/", "Gemini"), ("antigravity/", "Antigravity"), ("opencode/", "OpenCode"), ("codex/", "Codex")]
    out = []
    for path, label in items:
        out.append(f"<b>{label}</b>" if path == cur else f'<a href="{BASE}/{path}">{label}</a>')
    en_cur = cur[3:] if cur.startswith("zh/") else cur
    return "<nav>" + " · ".join(out) + f' · <a href="{BASE}/{en_cur}" hreflang="en">English</a> · <b>中文</b> · <a href="https://github.com/ethan-cur/claude-code-custom-base-url">GitHub</a></nav>'

DISC = '<p>I run <a href="https://qcode.cc">qcode.cc</a>, an independent API service (not official Anthropic, OpenAI or Google). The examples use QCode paths; swap the host for any compatible gateway.</p>'
FOOT = f'<p><em>Facts checked against docs.qcode.cc on {DATE}. I run qcode.cc. Pricing: <a href="https://qcode.cc/pricing">qcode.cc/pricing</a> (no free quota). Contact: hi@qcode.cc.</em></p>'
DISC_ZH = '<p>我是 <a href="https://qcode.cc">qcode.cc</a> 的运营者。qcode.cc 是独立 API 服务，与 Anthropic、OpenAI、Google 没有从属或代销关系。文中示例用的是 QCode 路径，换掉主机名即可用于兼容的网关。</p>'
FOOT_ZH = f'<p><em>内容于 {DATE} 对照 docs.qcode.cc 核对。我是 qcode.cc 的运营者。价格见 <a href="https://qcode.cc/pricing">qcode.cc/pricing</a>（无免费额度）。联系：hi@qcode.cc。</em></p>'

def en_page(rel, title, desc, h1, inner, faq=None, howto=None, alternates=None, lang="en", foot_override=None):
    cur = rel.replace("index.html", "")
    if lang == "zh":
        nav, disc, foot = zh_topic_nav(cur), DISC_ZH, FOOT_ZH
    else:
        zh_cur = None
        if alternates:
            for l, u in alternates:
                if l == "zh" and u.startswith(BASE + "/"):
                    zh_cur = u[len(BASE) + 1:]
        nav, disc, foot = en_nav(cur, alt_zh=zh_cur), DISC, FOOT
    if foot_override: foot = foot_override
    body = f"{nav}\n<h1>{h1}</h1>\n{disc}\n{inner}\n{foot}"
    if faq is None and "partner-faq" in rel:
        faq = faq_page(extract_faq_pairs(inner))
    write(rel, page(title, desc, f"{BASE}/{cur}", body, alternates=alternates, lang=lang, faq=faq, howto=howto))
    URLS.append(f"{BASE}/{cur}")

en_page("antigravity/index.html",
 "Antigravity CLI (agy) with a custom Gemini endpoint: settings.json and env vars",
 "Configure Google Antigravity CLI (agy) to use a custom Gemini-native endpoint: GOOGLE_GEMINI_BASE_URL, GEMINI_API_KEY, settings.json modelProvider and the exact model display name, plus the 404 fix.",
 "Antigravity CLI (agy) with a custom Gemini endpoint",
 f'''<h2>What agy accepts</h2>
<ul><li>Custom endpoints speak the <strong>Gemini native protocol only</strong>. The <code>modelProvider</code> field accepts just <code>"gemini"</code>, so agy cannot be pointed at OpenAI-compatible or Anthropic endpoints.</li>
<li>The credential comes from the <code>GEMINI_API_KEY</code> environment variable. <code>GOOGLE_API_KEY</code> is ignored and agy does not load <code>.env</code> files.</li>
<li>The desktop Antigravity IDE (2.0) has no custom-provider setting. Only the CLI works with a custom endpoint.</li></ul>
<h2>Config</h2>
<p>Base URL <em>without</em> <code>/v1beta</code> (the client appends it):</p>
{pre('export GOOGLE_GEMINI_BASE_URL="https://api.qcode.cc/gemini"\nexport GEMINI_API_KEY="cr_your_key"')}
<p><code>~/.gemini/antigravity-cli/settings.json</code> (Windows: <code>%USERPROFILE%\\.gemini\\antigravity-cli\\settings.json</code>):</p>
{pre('{\n  "modelProvider": "gemini",\n  "model": "Gemini 4 Neon (High)"\n}')}
<p>Use the display name exactly. <code>Gemini 4 Neon (Medium)</code>, <code>(XHigh)</code> and <code>(Low)</code> also work; they map to <code>/gemini/v1beta/models/gemini-4-neon:streamGenerateContent</code>.</p>
<h2>Troubleshooting</h2>
<table><thead><tr><th>Symptom</th><th>Cause</th><th>Fix</th></tr></thead><tbody>
<tr><td>404 on the first request</td><td><code>model</code> missing, or the raw id <code>gemini-4-neon</code> used. agy falls back to a default Gemini preview model that the endpoint does not serve.</td><td>Set <code>"model": "Gemini 4 Neon (High)"</code> together with <code>"modelProvider": "gemini"</code>.</td></tr>
<tr><td>404 with <code>/v1beta/v1beta</code> in the URL</td><td><code>/v1beta</code> was put on the Base URL.</td><td>End the Base URL at <code>/gemini</code>.</td></tr>
<tr><td>401</td><td>Key not read.</td><td>Export <code>GEMINI_API_KEY</code> (not <code>GOOGLE_API_KEY</code>) and open a new terminal.</td></tr>
<tr><td>Want Claude or GPT in agy</td><td>Not possible through agy's custom endpoint.</td><td>Use Claude Code for Claude and Codex CLI for GPT; the same <code>cr_</code> key works on their paths.</td></tr>
</tbody></table>
<p>One-command setup for agy, Claude Code and Codex: <a href="https://docs.qcode.cc/docs/getting-started/one-click-install">one-click install</a>. Full page: <a href="https://docs.qcode.cc/docs/ide/antigravity">docs.qcode.cc Antigravity CLI</a>. Gemini CLI personal and Pro login plans stopped on 2026-06-18 (Google's announcement); an API-key setup like the one above is unaffected. More: <a href="{BASE}/gemini/">Gemini setup overview</a>.</p>''')

en_page("opencode/index.html",
 "OpenCode with a custom API endpoint: Anthropic, OpenAI and google providers",
 "Point OpenCode at a custom API gateway: baseURL for the anthropic, openai and google providers, why the google provider needs /v1beta, and a separate provider for Chinese models.",
 "OpenCode with a custom API endpoint",
 f'''<h2>Provider Base URLs</h2>
<p>Each OpenCode provider appends its own path, so each needs a different Base URL:</p>
<table><thead><tr><th>Provider</th><th>baseURL</th><th>Why</th></tr></thead><tbody>
<tr><td><code>anthropic</code></td><td><code>https://api.qcode.cc/claude/v1</code></td><td>The SDK appends <code>/messages</code>. <code>/claude</code> and <code>/api</code> are equivalent prefixes on QCode.</td></tr>
<tr><td><code>openai</code></td><td><code>https://api.qcode.cc/openai/v1</code></td><td>Built-in provider uses the Responses API for <code>gpt-*</code> models.</td></tr>
<tr><td><code>google</code></td><td><code>https://api.qcode.cc/gemini/v1beta</code></td><td>The google provider does <em>not</em> append <code>/v1beta</code>, unlike the Gemini CLI and <code>@google/genai</code>.</td></tr>
</tbody></table>
<h2>opencode.json</h2>
{pre('{\n  "$schema": "https://opencode.ai/config.json",\n  "provider": {\n    "anthropic": { "options": { "baseURL": "https://api.qcode.cc/claude/v1" } },\n    "openai":    { "options": { "baseURL": "https://api.qcode.cc/openai/v1" } },\n    "google":    { "options": { "baseURL": "https://api.qcode.cc/gemini/v1beta" } }\n  },\n  "model": "anthropic/claude-opus-5-5"\n}')}
<p>Config lives at <code>~/.config/opencode/opencode.json</code> (Windows: <code>%USERPROFILE%\\.config\\opencode\\opencode.json</code>). Add the <code>cr_</code> key through OpenCode's credential flow (<code>/connect</code>) for each provider you use; a missing key shows up as "API key is missing".</p>
<h2>Which models go where</h2>
<ul><li>Claude models: Anthropic provider only. Putting a <code>claude-*</code> id on the OpenAI path returns <code>model_not_available_on_endpoint</code>.</li>
<li>GPT models (<code>gpt-6.2-sol</code>, <code>gpt-6.2-astra</code>): OpenAI provider.</li>
<li>Gemini (<code>gemini-4-neon</code>): google provider only.</li>
<li>GLM, Kimi, DeepSeek, Qwen: work on Anthropic and OpenAI Chat, <em>not</em> on Responses. Add a separate <code>@ai-sdk/openai-compatible</code> provider with <code>baseURL</code> <code>https://api.qcode.cc/openai/v1</code> and a <code>models</code> map for them.</li></ul>
<p>Live model list and prices: <a href="https://qcode.cc/models">qcode.cc/models</a>. Full OpenCode walkthrough: <a href="https://docs.qcode.cc/docs/ide/opencode">docs.qcode.cc OpenCode</a>. Endpoint reference: <a href="https://docs.qcode.cc/docs/getting-started/endpoints-and-api-paths">endpoints and API paths</a>. See also the <a href="{BASE}/gemini/">Gemini setup guide</a>.</p>''')

en_page("codex/index.html",
 "Codex CLI custom provider config.toml: Responses API base_url and auth",
 "Configure Codex CLI with a custom model provider: config.toml, wire_api = responses, base_url, auth.json versus env_key, regional hosts and common errors.",
 "Codex CLI with a custom provider (config.toml)",
 f'''<h2>The short version</h2>
<p>Codex talks the OpenAI <strong>Responses</strong> protocol and appends <code>/responses</code> to <code>base_url</code>. A gateway that only implements Chat Completions will not work with <code>wire_api = "responses"</code>.</p>
{pre('# ~/.codex/config.toml\nmodel_provider = "qcode"\nmodel = "gpt-6.2-sol"\nmodel_reasoning_effort = "high"\n\n[model_providers.qcode]\nname = "qcode"\nbase_url = "https://api.qcode.cc/openai"\nwire_api = "responses"\nrequires_openai_auth = true')}
<p>With <code>requires_openai_auth = true</code> the key is read from <code>~/.codex/auth.json</code>:</p>
{pre('{ "OPENAI_API_KEY": "cr_your_key" }')}
<p>Prefer an environment variable? Replace <code>requires_openai_auth = true</code> with <code>env_key = "QCODE_API_KEY"</code> and <code>export QCODE_API_KEY=cr_your_key</code>. Pick one of the two: Codex ignores <code>env_key</code> when <code>requires_openai_auth</code> is true.</p>
<h2>Details that trip people up</h2>
<ul><li>On QCode, <code>/openai/responses</code> and <code>/openai/v1/responses</code> are equivalent; the docs say this was tested on 2026-10-27.</li>
<li>Regional hosts with the same paths: <code>https://asia.qcode.cc</code> (mainland China side) and <code>https://us.qcode.cc</code> (North America and Europe).</li>
<li>Do not put a trailing slash on <code>base_url</code>.</li>
<li><code>gpt-6.2-*</code> models reject <code>model_reasoning_effort = "none"</code>; keep <code>high</code> or <code>xhigh</code>.</li>
<li>Chinese models (GLM, Kimi, DeepSeek, Qwen) are not served on the Responses endpoint, so they will not work in Codex; use a Chat Completions client for them.</li>
<li>Claude models are not available on the OpenAI paths; use <a href="{BASE}/">Claude Code with <code>ANTHROPIC_BASE_URL</code></a> with the same key.</li></ul>
<h2>Check it</h2>
{pre("curl -s -o /dev/null -w '%{http_code}\\n' -X POST https://api.qcode.cc/openai/v1/responses -H \"Authorization: Bearer $KEY\"\n# 400 = path and key accepted (no body), 401 = bad key, 404 = wrong prefix")}
<p>Docs: <a href="https://docs.qcode.cc/docs/getting-started/codex-quick-start">Codex quick start</a> · <a href="https://docs.qcode.cc/docs/getting-started/one-click-install">one-click install</a>. Troubleshooting any gateway: <a href="https://ethan-cur.github.io/llm-endpoint-check/">endpoint checker</a>.</p>''')

en_page("team/index.html",
 "QCode team plan: multi-seat API access with sub-keys and one bill",
 "How the QCode team plan works: per-seat quota and concurrency, published seat tiers, one-time setup fee, sub-keys, domain, invoices, and when to choose the partner program instead.",
 "QCode team plan (multi-seat) explained",
 f'''<h2>What a seat is</h2>
<ul><li>Per seat: <strong>$4,000 of quota per month</strong> and <strong>35 concurrent requests</strong>. The monthly quota resets and does not roll over.</li>
<li>Meant to be shared by roughly 3 to 5 people.</li>
<li>Admin console to hand out sub-keys with their own limits, see usage per key, and pay one consolidated bill.</li>
<li>A separate domain of the form <code>e-xxx.qcode.cc</code>.</li></ul>
<h2>Published price steps</h2>
<table><thead><tr><th>Seats</th><th>Per seat per month</th></tr></thead><tbody>
<tr><td>1–2</td><td>¥1,800 (about $257)</td></tr><tr><td>3+</td><td>¥1,760</td></tr><tr><td>7+</td><td>¥1,720</td></tr><tr><td>11+</td><td>¥1,680</td></tr></tbody></table>
<p>Plus a one-time ¥200 setup fee, charged only the first time.</p>
<h2>Billing and invoices</h2>
<p>The invoice is an ordinary electronic invoice (item: technical service fee). Corporate bank transfer and VAT special invoices are not offered. Per the enterprise guide, an invoice under ¥2,000 carries an ¥80 handling fee and one of ¥2,000 or more is charged at 5% of the face value, deducted from the CNY balance. Check the enterprise page before relying on this.</p>
<h2>How to start</h2>
<p>The enterprise page describes an online application or an email to hi@qcode.cc, with set-up taking roughly an hour in working time. Another docs page describes buying online like a personal plan, so confirm the current flow on <a href="https://qcode.cc/enterprise">qcode.cc/enterprise</a> before paying.</p>
<h2>Team plan or partner program?</h2>
<p>Choose the team plan when your own people use the API. Choose the <a href="{BASE}/partner-faq/">partner program</a> when you want to resell access under your own brand with a storefront, redeem codes and an API.</p>
<p>Docs: <a href="https://docs.qcode.cc/docs/reference/enterprise-guide">enterprise guide</a> · <a href="https://qcode.cc/pricing">pricing</a>. Setup for each tool: <a href="{BASE}/guides/">cheat sheet</a>.</p>''')

en_page("partner-faq/index.html",
 "QCode partner / white-label program FAQ: wholesale quota, tiers, storefront, redeem codes",
 "Questions and answers about QCode's partner program at reseller.qcode.cc: wholesale quota, 8% fee, tiers E to A, white-label storefront, CNAME, redeem codes and the rsk_ API.",
 "QCode partner / white-label program: FAQ",
 f'''<p>Official site: <a href="https://reseller.qcode.cc">reseller.qcode.cc</a>. Some figures differ between pages (see the notes below), so check the console before paying.</p>
<h2>What is it?</h2>
<p>A program for people who want to sell API access under their own brand. You buy wholesale quota, then give customers their own keys or redeem codes through a storefront that carries your branding.</p>
<h2>What does it cost?</h2>
<p>100% of the principal you pay is converted into wholesale USD quota that does not expire (it is not a franchise fee). The published anchor is about ¥0.40 (or $0.0571) per $1 of quota. Each top-up also carries an <strong>8% technical service fee</strong>. Example from the program page: Tier E principal ¥3,000 plus ¥240 fee is ¥3,240 paid for $7,500 of wholesale quota.</p>
<h2>What are the tiers?</h2>
<table><thead><tr><th>Tier</th><th>Multiplier</th><th>Principal</th></tr></thead><tbody>
<tr><td>E</td><td>0.95x</td><td>¥3,000 ($428)</td></tr><tr><td>D</td><td>0.90x</td><td>¥5,000 ($714)</td></tr><tr><td>C</td><td>0.85x</td><td>¥7,500 ($1,071)</td></tr><tr><td>B</td><td>0.80x</td><td>¥10,000 ($1,428)</td></tr><tr><td>A</td><td>0.75x</td><td>¥20,000 ($2,857)</td></tr></tbody></table>
<p>A is the lowest multiplier, so A is the best price. After the 8% fee the program page shows about ¥0.41 per $1 at E and about ¥0.32 per $1 at A. One page says tiers rise with cumulative principal and another says they follow the current reload; confirm in the console.</p>
<h2>What do I get?</h2>
<ul><li>A storefront at <code>r-yourname.qcode.cc</code> with HTTPS, or your own domain by CNAME to <code>asia.r.qcode.cc</code> (Asia-Pacific) or <code>us.r.qcode.cc</code> (North America). One account is bound to one region.</li>
<li>Redeem codes, 1 to 500 per batch, format <code>RSL-XXXX-XXXX-XXXX</code>; buyers claim keys without a QCode account.</li>
<li>Per-key limits: total quota, daily limit, concurrency (1 to 50) and validity days. Up to 500 active sub-keys per reseller by default.</li>
<li>An <code>rsk_</code> API at <code>https://reseller.qcode.cc/api/v1/reseller</code> for account, balance, usage, keys and codes. Docs: <a href="https://docs.qcode.cc/docs/reference/partner-api">Partner API</a>.</li>
<li>Customer keys work on all three protocols: Anthropic, OpenAI and Gemini. See the <a href="{BASE}/guides/">setup cheat sheet</a> your customers can follow.</li></ul>
<h2>Is it affiliated with Anthropic, OpenAI or Google?</h2>
<p>No. QCode is an independent third-party API service. The program is not an endorsed or authorized channel of any model vendor, and nothing here is legal advice. Check the terms of the services you build on.</p>
<h2>Refunds and tier changes</h2>
<p>The FAQ states that quota already credited is not refunded when a tier changes or the account is cancelled.</p>
<h2>What does "0 commission" mean?</h2>
<p>If you collect payment from your customers through your own channel, the page says the platform takes no cut of that. It says nothing about payment-network or cryptocurrency fees.</p>
<h2>Which models can my customers use?</h2>
<p>The partner FAQ on qcode.cc says customer keys reach the same catalog as the main service, and new models need no action on your side. As of 2026-12-08 the live list at <a href="https://qcode.cc/models">qcode.cc/models</a> includes Claude (Opus 5.5, Sonnet 5.5, Fable 5.2, Haiku 5.5 and older), GPT (<code>gpt-6.2-sol</code>, <code>gpt-6.2-astra</code>, <code>gpt-6.1-terra</code>), <code>gemini-4-neon</code>, GPT Image 2.6 and Chinese models. Details and endpoint rules: <a href="{BASE}/models/">new models on QCode</a>. Partner multipliers (0.95x to 0.75x) apply to Claude and GPT; the program page says Chinese models are priced separately, so ask before quoting them.</p>
<h2>How do I sign up?</h2>
<p>As of 2026-12-08 the reseller site lists an application form at <a href="https://reseller.qcode.cc/apply">reseller.qcode.cc/apply</a> (region, currency, tier, domain, optional brand name; it checks wallet balance and does not debit) in addition to instant activation. The reseller site describes a self-serve flow at <a href="https://reseller.qcode.cc/onboarding">reseller.qcode.cc/onboarding</a>; some main-site pages still mention an email review. Try the no-login <a href="https://reseller.qcode.cc/demo">demo</a> first. Contact: hi@qcode.cc.</p>
<p>Overview page: <a href="{BASE}/reseller/">partner / white-label overview</a>. Long-form guide: <a href="https://qcode.cc/en/ai-api-whitelabel-reseller-storefront-openapi-guide">qcode.cc guide</a>. Team use instead of resale: <a href="{BASE}/team/">team plan</a>.</p>''')


MODELS_FOOT = '<p><em>Checked against <a href="https://qcode.cc/models">qcode.cc/models</a> and docs.qcode.cc on 2026-12-08. Prices change; the live page is the source of truth. I run qcode.cc, an independent API service. Pricing: <a href="https://qcode.cc/pricing">qcode.cc/pricing</a> (no free quota). Contact: hi@qcode.cc.</em></p>'
en_page("models/index.html",
 "New models on QCode (Dec 2026): GPT-6.2 Sol and Astra, Gemini 4 Neon, GPT Image 2.6 and which endpoint each uses",
 "Which models QCode lists as new in December 2026 (gpt-6.2-sol, gpt-6.2-astra, gpt-6.1-terra, gemini-4-neon, gpt-image-2.6-sunburst), their listed prices, and the Base URL each tool needs.",
 "New models on QCode (December 2026)",
 f'''<p>The <a href="https://qcode.cc/models">qcode.cc/models</a> page tags six models as new. The page says they are open to every plan from day one at the same service rate (x1.0 against the official price for Claude, GPT and Gemini). Prices are per 1M tokens unless noted.</p>
<table><thead><tr><th>Model</th><th>Input / output</th><th>Cache read</th><th>Context (in / out)</th><th>Works with</th></tr></thead><tbody>
<tr><td><code>gpt-6.2-sol</code></td><td>$2 / $10 (over 272K input: $4 / $15)</td><td>$0.10</td><td>922K / 128K</td><td>Codex CLI (Responses), OpenAI Chat clients</td></tr>
<tr><td><code>gpt-6.2-astra</code></td><td>$8 / $40 (over 272K: $16 / $60)</td><td>$0.40</td><td>922K / 128K</td><td>Codex CLI, OpenAI Chat clients</td></tr>
<tr><td><code>gpt-6.1-terra</code></td><td>$1 / $5 (over 272K: $2 / $7.50)</td><td>$0.05</td><td>922K / 128K</td><td>Codex CLI, OpenAI Chat clients</td></tr>
<tr><td><code>gemini-4-neon</code></td><td>$3 / $15</td><td>$0.75 in the table ($0.15 in the card text)</td><td>1M / 1M</td><td>Antigravity CLI (agy), Gemini CLI, <code>@google/genai</code>, OpenCode google provider</td></tr>
<tr><td><code>gpt-image-2.6-sunburst</code></td><td>$0.30 per image</td><td>n/a</td><td>2K, transparent PNG</td><td><code>/v1/images/generations</code> and <code>/v1/images/edits</code></td></tr>
<tr><td><code>gpt-image-2.6-sunburst-pro</code></td><td>$1.20 per image</td><td>n/a</td><td>native 2K, keeps OpenAI C2PA credentials</td><td>same image endpoints</td></tr>
</tbody></table>
<p>The cache-read figure for <code>gemini-4-neon</code> differs between two parts of the models page, so read the live row before budgeting. <code>-pro</code> is QCode's own suffix, not an official OpenAI model ID. <code>gpt-image-2</code> is marked retiring (docs: 2027-02-10).</p>
<h2>Still listed, not new</h2>
<ul><li>Claude: Haiku 5.5 ($0.10 / $0.50), Opus 5.5 ($4 / $20, cache read $0.20), Sonnet 5.5 ($2 / $10, cache read $0.10), Fable 5.2 ($8 / $40), plus Opus 5, Sonnet 5, Fable 5 and 5.1, and the 4.x Opus and Sonnet rows. All list 1M context and 128K output.</li>
<li>GPT: <code>gpt-6.1-sol</code>, <code>gpt-6-sol</code>, <code>gpt-6-astra</code>, <code>gpt-5.6-sol</code>, <code>gpt-5.6-terra</code>.</li>
<li>Chinese and other models: GLM 5.3 / 5.4, Kimi K3.1 Pro, DeepSeek V4 / V4.1, Qwen 3.8 Flash / Qwen 4 Max, MiniMax M4, StepFun Step 5.</li></ul>
<h2>Which Base URL for which model</h2>
<table><thead><tr><th>Model family</th><th>Base URL</th><th>Typical tools</th></tr></thead><tbody>
<tr><td>Claude</td><td><code>https://api.qcode.cc/api</code> (or <code>/claude</code>)</td><td>Claude Code, Cline, Zed, Aider</td></tr>
<tr><td>GPT (chat)</td><td><code>https://api.qcode.cc/openai/v1</code></td><td>OpenAI SDK, LangChain, generic clients, Cursor OpenAI override</td></tr>
<tr><td>GPT (Responses)</td><td><code>https://api.qcode.cc/openai</code></td><td>Codex CLI with <code>wire_api = "responses"</code></td></tr>
<tr><td>Gemini</td><td><code>https://api.qcode.cc/gemini</code> (OpenCode: <code>/gemini/v1beta</code>)</td><td>Antigravity CLI, Gemini CLI, <code>@google/genai</code></td></tr>
<tr><td>GLM, Kimi, DeepSeek, Qwen</td><td>Anthropic or OpenAI Chat path</td><td>not on the Responses path</td></tr>
</tbody></table>
<p>Claude models on an OpenAI path return <code>model_not_available_on_endpoint</code>; that error means wrong protocol, not a bad key. Codex example for the new default:</p>
{pre('# ~/.codex/config.toml\nmodel_provider = "qcode"\nmodel = "gpt-6.2-sol"\n\n[model_providers.qcode]\nname = "qcode"\nbase_url = "https://api.qcode.cc/openai"\nwire_api = "responses"\nrequires_openai_auth = true')}
<h2>Billing details worth knowing</h2>
<ul><li>GPT models: when a single request has more than 272K input tokens (cached tokens included), the whole request bills input and cache reads at 2x and output at 1.5x.</li>
<li>Haiku models carry extra per-key request and rolling-usage caps; the page recommends Sonnet for long sessions and batch jobs.</li>
<li>Price data comes from the LiteLLM price database and the page says it syncs about every 10 minutes. QCode's own token-volume figures on that page are estimates, not guarantees.</li>
<li>Reselling these models under your own brand: see the <a href="{BASE}/reseller/">partner program overview</a> and <a href="https://reseller.qcode.cc">reseller.qcode.cc</a>.</li></ul>
<p>Related: <a href="{BASE}/gemini/">Gemini setup</a> · <a href="{BASE}/codex/">Codex CLI</a> · <a href="{BASE}/guides/">cheat sheet</a> · <a href="https://docs.qcode.cc/docs/usage/image-2">GPT Image 2.6 guide</a> · <a href="https://docs.qcode.cc/docs/getting-started/endpoints-and-api-paths">endpoints and API paths</a>.</p>''',
 foot_override=MODELS_FOOT)

# ---------- search-intent topic pages ----------
register_topic_pages(en_page, pre, BASE)

# ---------- sitemap ----------
URLS += [f"{BASE}/gemini/", f"{BASE}/reseller/"]
TOUCHED = {f"{BASE}/models/", f"{BASE}/gemini/", f"{BASE}/reseller/", f"{BASE}/partner-faq/"}
DATE2 = "2026-12-08"
seen, ordered = set(), []
for u in URLS:
    if u not in seen: seen.add(u); ordered.append(u)
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc><lastmod>{DATE2 if u in TOUCHED else DATE}</lastmod></url>\n" for u in ordered) + "</urlset>\n"
write("sitemap.xml", sm)
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print(len(ordered), "URLs in sitemap")
