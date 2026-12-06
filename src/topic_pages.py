"""English search-intent topic pages: troubleshooting, env-vars, cursor-cline, compare."""
from seo import faq_page, howto_page

CLAUDE_DOCS = "https://code.claude.com/docs/en/env-vars"
CODEX_ADV = "https://learn.chatgpt.com/docs/config-file/config-advanced"
CODEX_REF = "https://learn.chatgpt.com/docs/config-file/config-reference"
GEMINI_CFG = "https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/configuration.md"
OPENCODE_DOCS = "https://opencode.ai/docs/providers/"
CLINE_DOCS = "https://docs.cline.bot/provider-config/openai-compatible"
OPENAI_CURSOR = "https://help.openai.com/en/articles/20001506-using-openai-models-in-cursor"
QCODE_ENDPOINTS = "https://docs.qcode.cc/docs/getting-started/endpoints-and-api-paths"
QCODE_CURSOR = "https://docs.qcode.cc/en/docs/ide/cursor"
QCODE_CLINE = "https://docs.qcode.cc/en/docs/ide/cline"
BENCH = "https://github.com/ethan-cur/llm-relay-bench"
CHECK = "https://github.com/ethan-cur/llm-endpoint-check"
MODELS = "https://qcode.cc/en/models"
PRICING = "https://qcode.cc/en/pricing"


def register(en_page, pre, BASE):
    _troubleshooting(en_page, pre, BASE)
    _env_vars(en_page, pre, BASE)
    _cursor_cline(en_page, pre, BASE)
    _compare(en_page, pre, BASE)


def _troubleshooting(en_page, pre, BASE):
    curl = '''# Replace the host with your gateway. A useful result is JSON (401/400/200), not HTML.
KEY="YOUR_API_KEY"

# Anthropic path (what Claude Code calls). Base URL should NOT include /v1.
curl -sS -D- -o /tmp/cc-body -X POST "$ANTHROPIC_BASE_URL/v1/messages" \\
  -H "Authorization: Bearer $KEY" -H "anthropic-version: 2023-06-01" \\
  -H "content-type: application/json" \\
  -d '{"model":"MODEL_ID","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}'
head -n 20 /tmp/cc-body

# OpenAI Chat Completions (SDKs, Cursor, Cline OpenAI-compatible). Base URL usually includes /v1.
curl -sS "$OPENAI_BASE_URL/models" -H "Authorization: Bearer $KEY"

# Codex CLI Responses API. Codex posts to {base_url}/responses.
curl -sS -o /dev/null -w '%{http_code} %{content_type}\\n' -X POST "$CODEX_BASE_URL/responses" \\
  -H "Authorization: Bearer $KEY" -H "content-type: application/json" \\
  -d '{"model":"MODEL_ID","input":"ping"}' '''

    claude_env = '''export ANTHROPIC_BASE_URL="https://gateway.example.com"   # no /v1, no trailing slash
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"               # Authorization: Bearer …
# If the gateway wants X-Api-Key instead, unset AUTH_TOKEN and use:
# export ANTHROPIC_API_KEY="YOUR_API_KEY"
# optional:
# export ANTHROPIC_MODEL="claude-opus-5-5"
# export API_TIMEOUT_MS="1200000"'''

    claude_settings = '''{
  "env": {
    "ANTHROPIC_BASE_URL": "https://gateway.example.com",
    "ANTHROPIC_AUTH_TOKEN": "YOUR_API_KEY",
    "API_TIMEOUT_MS": "1200000"
  }
}'''

    codex_toml = '''# ~/.codex/config.toml  (user-level — not a project .codex/config.toml)
model_provider = "mygateway"
model = "MODEL_ID"

[model_providers.mygateway]
name = "mygateway"
base_url = "https://gateway.example.com/v1"
wire_api = "responses"
env_key = "MYGATEWAY_API_KEY"
request_max_retries = 4
stream_max_retries = 5
stream_idle_timeout_ms = 300000'''

    qcode_claude = '''export ANTHROPIC_BASE_URL="https://api.qcode.cc/api"
export ANTHROPIC_AUTH_TOKEN="cr_your_key"'''

    qcode_codex = '''# ~/.codex/config.toml
model_provider = "qcode"
model = "gpt-6.2-sol"

[model_providers.qcode]
name = "qcode"
base_url = "https://api.qcode.cc/openai"
wire_api = "responses"
requires_openai_auth = true

# ~/.codex/auth.json
# { "OPENAI_API_KEY": "cr_your_key" }'''

    timeout_env = '''# Claude Code — official names from the env-vars docs
export API_TIMEOUT_MS="1200000"            # time to receive response headers (default 600000)
export API_FORCE_IDLE_TIMEOUT="0"          # turn off the 5-minute body-idle abort on a slow stream
# optional finer control (byte-level watchdog, 10s–30min, Claude Code v2.1.210+)
# export CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS="600000"

# Codex CLI — official [model_providers] keys
# stream_idle_timeout_ms = 600000
# stream_max_retries = 8
# request_max_retries = 6'''

    howto = howto_page(
        "Diagnose a custom Base URL error in Claude Code or Codex CLI",
        "Test the gateway with curl, confirm the path the client appends, check the auth header, then fix config.toml or environment variables.",
        [
            ("Test the endpoint with curl",
             "POST the exact path your client uses (Claude Code: {base}/v1/messages, Codex: {base}/responses, OpenAI SDKs: {base}/chat/completions). A healthy API returns JSON, not an HTML page. Note the HTTP status and whether a redirect occurred."),
            ("Match the path prefix",
             "Claude Code's ANTHROPIC_BASE_URL should not include /v1. Codex and most OpenAI SDKs usually do include /v1, unless the gateway documents a different prefix such as /api or /openai."),
            ("Match the credential header",
             "ANTHROPIC_AUTH_TOKEN is sent as Authorization: Bearer. ANTHROPIC_API_KEY is sent as X-Api-Key. For Codex, use env_key or requires_openai_auth plus auth.json — not both."),
            ("Use a model ID served on that protocol",
             "Get IDs from GET /models, and do not send a Claude model to an OpenAI Chat Completions path (or the reverse) unless the gateway documents that mapping."),
            ("Check where the client actually reads config",
             "Claude Code: shell vs ~/.claude/settings.json env. Codex: put model_providers in ~/.codex/config.toml; a project-local file cannot override those keys."),
        ],
        url=f"{BASE}/troubleshooting/",
    )
    faq = faq_page([
        ("Why do I get 404 after setting ANTHROPIC_BASE_URL?",
         "The usual cause is a wrong path prefix. Claude Code appends /v1/messages to ANTHROPIC_BASE_URL, so the value should not already end in /v1. A doubled /v1/v1/ or a trailing slash can also 404. Confirm with curl on the exact URL."),
        ("What is the difference between ANTHROPIC_AUTH_TOKEN and ANTHROPIC_API_KEY?",
         "Official Claude Code docs: ANTHROPIC_AUTH_TOKEN is sent as Authorization: Bearer <value>. ANTHROPIC_API_KEY is sent as the X-Api-Key header and, when set, is used instead of a Claude subscription. Most third-party gateways expect the Bearer form. Use one unless the gateway documents both."),
        ("Why does Codex fail with a wire_api or /chat/completions error?",
         "Current Codex official docs accept only wire_api = \"responses\" (that is also the default). Codex posts to {base_url}/responses. A Chat-Completions-only gateway will not work. An old config with wire_api = \"chat\" should be updated."),
        ("The request returns HTTP 200 but the body is HTML. Is the endpoint up?",
         "Often no: many gateways serve a landing page on a prefix that is not an API route, or when no key is attached. Use a POST to the full API path with the key in the same shell, and expect JSON."),
        ("Claude Code still bills my Anthropic subscription after I set a Base URL. Why?",
         "The Base URL or key was not picked up. Official docs: a settings.json env value replaces the same variable from the shell in most sessions. Check both places, restart claude, and on Windows open a new terminal after setting User environment variables."),
    ])

    inner = f'''
<p>A short table also lives on the <a href="{BASE}/">Base URL guide</a>. This page is the longer checklist: exact snippets, official variable names, and the order to test in. I run qcode.cc, an independent API service; examples use QCode paths you can swap for any compatible gateway.</p>
<p>Sources: <a href="{CLAUDE_DOCS}">Claude Code environment variables</a>, <a href="{CODEX_ADV}">Codex advanced configuration</a>, <a href="{CODEX_REF}">Codex configuration reference</a>, and <a href="{QCODE_ENDPOINTS}">QCode endpoints and API paths</a> (for the worked example only).</p>

<h2>1. Test the endpoint before blaming the client</h2>
<p>Run these in the same terminal you will launch the tool from, so the key is actually set. Or use <a href="{CHECK}">llm-endpoint-check</a>, which reports status, content type, redirects and time to first byte in one pass.</p>
{pre(curl)}
<p>How to read the result:</p>
<ul>
<li>JSON plus <code>401</code> / <code>400</code> usually means the path is reachable (missing or invalid key, or missing body).</li>
<li>JSON plus <code>200</code> on <code>GET /models</code> or a small completion means the path and key work.</li>
<li>HTML with HTTP 200 means you hit a landing page, not an API route — or the key was not sent.</li>
<li>A <code>301</code> / <code>302</code> is a problem: many clients drop the POST body on a redirect. Use the final <code>https</code> URL, with no redirect.</li>
<li><code>404</code> is almost always the prefix (missing, doubled <code>/v1</code>, or a trailing slash).</li>
</ul>

<h2>2. 404 and <code>/v1/v1/</code> — wrong path prefix</h2>
<p>Every client appends its own path. The Base URL is the prefix only.</p>
<table><thead><tr><th>Client</th><th>Setting</th><th>Client appends</th><th>Typical Base URL</th></tr></thead><tbody>
<tr><td>Claude Code</td><td><code>ANTHROPIC_BASE_URL</code></td><td><code>/v1/messages</code></td><td><code>https://gateway.example.com</code> (no <code>/v1</code>)</td></tr>
<tr><td>Codex CLI</td><td><code>base_url</code> in <code>[model_providers.&lt;id&gt;]</code></td><td><code>/responses</code></td><td><code>https://gateway.example.com/v1</code></td></tr>
<tr><td>OpenAI SDKs, Cursor, Cline (OpenAI Compatible)</td><td><code>base_url</code> / Base URL</td><td><code>/chat/completions</code>, <code>/models</code></td><td>usually <code>https://gateway.example.com/v1</code></td></tr>
</tbody></table>
<p>Your gateway's docs win over the typical column. QCode, for example, uses <code>https://api.qcode.cc/api</code> for Claude Code (the client then calls <code>/api/v1/messages</code>) and <code>https://api.qcode.cc/openai</code> for Codex (which calls <code>/openai/responses</code>; QCode treats that as equivalent to <code>/openai/v1/responses</code>).</p>
<p>If the error URL contains <code>/v1/v1/</code>, remove <code>/v1</code> from the Base URL. Do not add a trailing slash — that can produce <code>//v1/messages</code>.</p>

<h2>3. 401 and <code>invalid x-api-key</code> — the wrong header or an unset key</h2>
<p>From the official Claude Code list:</p>
<ul>
<li><code>ANTHROPIC_AUTH_TOKEN</code> — value is sent as <code>Authorization: Bearer &lt;value&gt;</code>. This is what most relays expect.</li>
<li><code>ANTHROPIC_API_KEY</code> — sent as <code>X-Api-Key</code>. When set, Claude Code uses this key instead of a Claude Pro / Max / Team / Enterprise subscription (in <code>-p</code> mode always; in interactive mode after you approve the key once). To go back to the subscription, <code>unset ANTHROPIC_API_KEY</code>.</li>
</ul>
<p>Set only one of those two unless the gateway documents both. Check for quotes, spaces or a truncated key. Confirm with <code>echo "$ANTHROPIC_AUTH_TOKEN"</code> in the <em>same</em> shell. A settings-file <code>env</code> value replaces the shell value in most sessions (see <a href="{BASE}/env-vars/">environment variables</a>).</p>
{pre(claude_env)}
<p>Or <code>~/.claude/settings.json</code>, which applies however <code>claude</code> is launched (terminal, VS Code, JetBrains):</p>
{pre(claude_settings)}

<h2>4. <code>model not found</code> / model not available on this endpoint</h2>
<p>The ID is wrong, retired, or not served on that protocol. List models with <code>GET /models</code> (or the gateway's model page) and use an ID from that list, exactly.</p>
<p>On QCode this is a protocol mismatch, not a bad key: Claude models are served only on the Anthropic path, GPT models only on the OpenAI path, Gemini models only on the Gemini path. A <code>claude-*</code> ID sent to <code>/openai/v1/chat/completions</code> returns <code>model_not_available_on_endpoint</code> even with an invalid key — so do not treat that error as an auth failure. Details: <a href="{QCODE_ENDPOINTS}">endpoints and API paths</a>. Live IDs: <a href="{MODELS}">qcode.cc/en/models</a>.</p>
<p>For a gateway-specific Claude ID that is not a built-in alias, official Claude Code docs provide <code>ANTHROPIC_CUSTOM_MODEL_OPTION</code> so the ID appears in the <code>/model</code> picker.</p>

<h2>5. Codex CLI: the <code>config.toml</code> provider block</h2>
<p>Official docs: define a custom provider under <code>[model_providers.&lt;id&gt;]</code> and point <code>model_provider</code> at that id. Reserved IDs you must not use: <code>openai</code>, <code>ollama</code>, <code>lmstudio</code>, <code>amazon-bedrock</code>, <code>amazon-bedrock-runtime</code>, and <code>gcp</code>.</p>
{pre(codex_toml)}
<p>Then <code>export MYGATEWAY_API_KEY="YOUR_API_KEY"</code> and run <code>codex</code>.</p>
<ul>
<li><code>wire_api</code> — official reference: the only supported value is <code>responses</code>, and that is the default if omitted. Current Codex posts <code>POST {{base_url}}/responses</code>. Chat-Completions-only gateways will not work. If an old file still has <code>wire_api = "chat"</code>, change it.</li>
<li>Auth — use <code>env_key</code>, <em>or</em> <code>requires_openai_auth = true</code> plus <code>~/.codex/auth.json</code> containing <code>{{"OPENAI_API_KEY": "YOUR_API_KEY"}}</code>. Official docs also warn not to combine command-backed <code>[model_providers.&lt;id&gt;.auth]</code> with <code>env_key</code>, <code>experimental_bearer_token</code>, or <code>requires_openai_auth</code>.</li>
<li>Where the file lives — user-level config is <code>~/.codex/config.toml</code>. Official reference: a project-local <code>.codex/config.toml</code> cannot override <code>model_provider</code>, <code>model_providers</code>, or <code>openai_base_url</code>. Put the provider block in the user-level file.</li>
</ul>
<p>QCode worked example (one method only — here <code>requires_openai_auth</code> + <code>auth.json</code>):</p>
{pre(qcode_codex)}
<p>More: <a href="{BASE}/codex/">Codex CLI page</a>.</p>

<h2>6. Streaming stalls and timeouts</h2>
<p>If the first token never arrives, or the stream dies after a long pause, raise the documented idle and header timeouts rather than inventing client flags.</p>
{pre(timeout_env)}
<ul>
<li><code>API_TIMEOUT_MS</code> (Claude Code): milliseconds allowed for each attempt to receive response <em>headers</em>. It does not cap how long a stream may run after that. Official default 600000 (10 minutes). Increase it on a slow network or proxy. <code>0</code> removes this limit (Claude Code v2.1.305+); a non-streaming local attempt still times out after 300 seconds.</li>
<li><code>API_FORCE_IDLE_TIMEOUT</code>: official docs describe a 5-minute body-idle abort that is active on providers other than the direct Anthropic API (and some AWS paths). Set to <code>0</code> to turn that abort off when a slow gateway pauses longer than five minutes between chunks. Stream watchdogs can still abort a long silent pause; <code>CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS</code> (v2.1.210+, clamped between 10 seconds and 30 minutes) adjusts the byte-level watchdog. Official docs also mention <code>CLAUDE_STREAM_IDLE_TIMEOUT_MS</code> as the event-level counterpart.</li>
<li>Codex official defaults: <code>request_max_retries</code> 4, <code>stream_max_retries</code> 5, <code>stream_idle_timeout_ms</code> 300000 (5 minutes). Raise <code>stream_idle_timeout_ms</code> if SSE goes idle on a slow path.</li>
</ul>
<p>If every request hangs, try another region hostname of the same gateway, or check a corporate proxy (next section). <code>429</code> is a rate limit; <code>402</code> is usually quota — wait, lower concurrency, or top up. Neither is a path bug.</p>

<h2>7. Corporate proxy (<code>HTTPS_PROXY</code>)</h2>
<p>Claude Code's official env-vars list documents <code>HTTPS_PROXY</code> / <code>https_proxy</code> in the description of <code>CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR</code>: Claude Code reads that variable, and by default it can repair a bare <code>host:port</code> value that is missing a scheme. Set a full URL if your network requires a proxy:</p>
{pre('export HTTPS_PROXY="http://proxy.example.com:8080"\\n# optional, if the repair of a bare host:port is in the way:\\n# export CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR=1')}
<p>If the gateway itself rejects requests because of pre-release <code>anthropic-beta</code> headers or unexpected body fields, official docs offer <code>CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1</code> to strip those. If a mid-stream failure plus a non-streaming fallback causes duplicate tool runs through a proxy, <code>CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK=1</code> turns that fallback off.</p>

<h2>8. Claude Code still uses the subscription, or settings "do nothing"</h2>
<ul>
<li>Official precedence: when the same variable is set in the shell and in a settings file <code>env</code> block, the settings file value applies in most sessions. If an export "does nothing", look in <code>~/.claude/settings.json</code>, <code>.claude/settings.json</code>, and <code>.claude/settings.local.json</code>.</li>
<li>On Windows, User-level environment variables apply only after you open a new terminal.</li>
<li>A running session may keep a startup value for some features; relaunch <code>claude</code> after a change.</li>
<li>As of Claude Code v2.1.196, Remote Control is disabled when <code>ANTHROPIC_BASE_URL</code> points at a host other than <code>api.anthropic.com</code>. That is documented behavior, not a misconfiguration.</li>
</ul>
<p>QCode worked example:</p>
{pre(qcode_claude)}

<h2>Related pages</h2>
<p><a href="{BASE}/env-vars/">Environment variable reference</a> · <a href="{BASE}/cursor-cline/">Cursor and Cline</a> · <a href="{BASE}/compare/">How to evaluate a relay</a> · <a href="{BASE}/guides/">Setup cheat sheet</a> · <a href="{BASE}/codex/">Codex</a> · <a href="{BASE}/gemini/">Gemini</a> · <a href="{BASE}/opencode/">OpenCode</a></p>
'''
    en_page(
        "troubleshooting/index.html",
        "Fix Claude Code and Codex CLI custom Base URL errors (401, 404, model not found)",
        "Troubleshoot custom Base URL errors in Claude Code and Codex CLI: 401 vs ANTHROPIC_AUTH_TOKEN / ANTHROPIC_API_KEY, 404 and /v1/v1/, model not found, config.toml wire_api = responses, streaming timeouts and HTTPS_PROXY.",
        "Fix Claude Code and Codex CLI custom Base URL errors",
        inner,
        faq=faq,
        howto=howto,
    )


def _env_vars(en_page, pre, BASE):
    claude_snip = '''# shell (this session)
export ANTHROPIC_BASE_URL="https://gateway.example.com"
export ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"

# or ~/.claude/settings.json — applied however claude is launched
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://gateway.example.com",
    "ANTHROPIC_AUTH_TOKEN": "YOUR_API_KEY"
  }
}'''
    codex_snip = '''# ~/.codex/config.toml
model_provider = "mygateway"
model = "MODEL_ID"

[model_providers.mygateway]
name = "mygateway"
base_url = "https://gateway.example.com/v1"
wire_api = "responses"
env_key = "MYGATEWAY_API_KEY"'''
    gemini_snip = '''export GOOGLE_GEMINI_BASE_URL="https://gateway.example.com"
export GEMINI_API_KEY="YOUR_API_KEY"
# HTTPS required except for localhost / 127.0.0.1 / [::1]'''
    opencode_snip = '''{
  "$schema": "https://opencode.ai/config.json",
  "providers": {
    "anthropic": {
      "settings": { "baseURL": "https://gateway.example.com/anthropic" }
    },
    "openai": {
      "settings": { "baseURL": "https://gateway.example.com/v1" }
    },
    "google": {
      "settings": { "baseURL": "https://gateway.example.com/v1beta" }
    }
  }
}'''
    faq = faq_page([
        ("Should I set ANTHROPIC_AUTH_TOKEN or ANTHROPIC_API_KEY?",
         "ANTHROPIC_AUTH_TOKEN becomes Authorization: Bearer, which most third-party gateways expect. ANTHROPIC_API_KEY is sent as X-Api-Key and, when set, overrides a Claude subscription. Set one unless the gateway documents both. Source: Claude Code env-vars docs."),
        ("Does Claude Code settings.json override my shell exports?",
         "Yes, in most sessions. Official docs: when the same variable is in the shell and in a settings file env block, the settings file value applies. Check ~/.claude/settings.json if a shell export seems ignored."),
        ("Where should a Codex custom provider be defined?",
         "In the user-level ~/.codex/config.toml. Official configuration reference: a project-local .codex/config.toml cannot override model_provider, model_providers, or openai_base_url."),
        ("Does Gemini CLI take GOOGLE_GEMINI_BASE_URL without /v1beta?",
         "Gemini CLI and the official @google/genai SDK append /v1beta themselves, so the Base URL should not include it. OpenCode's google provider does not auto-append /v1beta, so that baseURL must include it. Official Gemini CLI docs describe the variable; the /v1beta split is documented in the QCode endpoints guide and the OpenCode / Gemini pages on this site."),
    ])
    inner = f'''
<p>A compact reference for pointing Claude Code, Codex CLI, Gemini CLI and OpenCode at a third-party endpoint. This is not a copy of every official variable — only the keys that matter for a custom Base URL, auth header, model id, timeout or proxy. Full lists stay on the official pages, which win if anything here drifts.</p>
<p>I run qcode.cc, an independent API service. QCode values are a worked example at the end.</p>

<h2>Claude Code</h2>
<p>Official source: <a href="{CLAUDE_DOCS}">code.claude.com/docs/en/env-vars</a> (checked 2026-12-05). Variables can be set in the shell or under the <code>env</code> key in <code>~/.claude/settings.json</code>, <code>.claude/settings.json</code>, or <code>.claude/settings.local.json</code>. In a settings file, values are copied as written — <code>~</code> and <code>$HOME</code> are not expanded, so paths must be absolute. When the same variable is set in the shell and in a settings <code>env</code> block, the settings file value applies in most sessions.</p>
{pre(claude_snip)}
<table><thead><tr><th>Variable / key</th><th>What official docs say</th></tr></thead><tbody>
<tr><td><code>ANTHROPIC_BASE_URL</code></td><td>Override the API endpoint to route requests through a proxy or gateway. As of v2.1.196, Remote Control is disabled when this points at a host other than <code>api.anthropic.com</code>. Claude Code appends <code>/v1/messages</code> — do not put <code>/v1</code> on the value unless your gateway documents that.</td></tr>
<tr><td><code>ANTHROPIC_AUTH_TOKEN</code></td><td>Custom value for the <code>Authorization</code> header; Claude Code prefixes it with <code>Bearer </code>.</td></tr>
<tr><td><code>ANTHROPIC_API_KEY</code></td><td>API key sent as <code>X-Api-Key</code>. When set, this key is used instead of a Claude subscription (always in <code>-p</code> mode; in interactive mode after you approve the key once). <code>unset ANTHROPIC_API_KEY</code> to use the subscription again.</td></tr>
<tr><td><code>ANTHROPIC_MODEL</code></td><td>Name of the model setting to start with. <code>--model</code> and <code>/model</code> override it. Official docs: for this variable, the environment value is read first and the <code>model</code> settings key is used only when the variable is unset.</td></tr>
<tr><td><code>ANTHROPIC_CUSTOM_MODEL_OPTION</code></td><td>Model ID to add as a custom entry in the <code>/model</code> picker (optional name, description and capabilities variables also exist). Useful for a gateway-specific ID.</td></tr>
<tr><td><code>API_TIMEOUT_MS</code></td><td>Milliseconds each attempt has to receive response headers (default 600000). Does not limit how long a stream may run after headers. Set <code>0</code> to remove this limit (v2.1.305+).</td></tr>
<tr><td><code>API_FORCE_IDLE_TIMEOUT</code></td><td>Override the 5-minute body-idle abort on streamed responses. <code>0</code> turns it off (useful when a slow gateway pauses between chunks); <code>1</code> keeps it on for every provider.</td></tr>
<tr><td><code>CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS</code></td><td>Byte-level streaming idle watchdog, 10 seconds to 30 minutes (v2.1.210+). Official docs also refer to <code>CLAUDE_STREAM_IDLE_TIMEOUT_MS</code> for the event-level watchdog.</td></tr>
<tr><td><code>CLAUDE_CODE_MAX_RETRIES</code></td><td>Retry count for failed API requests (default 10; later versions also document <code>CLAUDE_CODE_RETRY_WATCHDOG</code>).</td></tr>
<tr><td><code>CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS</code></td><td>Set to <code>1</code> to strip pre-release <code>anthropic-beta</code> headers and related body fields — use when a gateway rejects those with "Unexpected value(s)" or "Extra inputs are not permitted".</td></tr>
<tr><td><code>CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK</code></td><td>Set to <code>1</code> to disable the non-streaming fallback after a mid-stream failure (can prevent duplicate tool execution through a proxy).</td></tr>
<tr><td><code>HTTPS_PROXY</code> / <code>https_proxy</code></td><td>Documented as read by Claude Code (see <code>CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR</code>, which can stop startup on a bare <code>host:port</code> value). Prefer a full URL such as <code>http://proxy.example.com:8080</code>.</td></tr>
</tbody></table>
<p>Related official variables for cloud providers (not a third-party OpenAI-style relay) include <code>ANTHROPIC_BEDROCK_BASE_URL</code>, <code>ANTHROPIC_VERTEX_BASE_URL</code>, <code>ANTHROPIC_FOUNDRY_BASE_URL</code>, and <code>CLAUDE_CODE_USE_BEDROCK</code> / Vertex / Foundry flags. See the official list rather than mixing them with <code>ANTHROPIC_BASE_URL</code>.</p>

<h2>Codex CLI</h2>
<p>Official sources: <a href="{CODEX_ADV}">Advanced configuration</a> and <a href="{CODEX_REF}">configuration reference</a> (checked 2026-12-05). User-level file: <code>~/.codex/config.toml</code>. Project-local <code>.codex/config.toml</code> is loaded only in a trusted project and, per the official reference, cannot override <code>model_provider</code>, <code>model_providers</code>, or <code>openai_base_url</code> — put a custom provider in the user-level file.</p>
{pre(codex_snip)}
<table><thead><tr><th>Key</th><th>What official docs say</th></tr></thead><tbody>
<tr><td><code>model_provider</code></td><td>Id of the provider to use (must match a <code>[model_providers.&lt;id&gt;]</code> table, or a built-in id).</td></tr>
<tr><td><code>model</code></td><td>Model id sent to that provider.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.name</code></td><td>Display name.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.base_url</code></td><td>API base URL. Codex sends <code>POST {{base_url}}/responses</code>.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.wire_api</code></td><td>Protocol. Official reference: <code>responses</code> is the only supported value, and the default if omitted.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.env_key</code></td><td>Environment variable that supplies the API key.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.requires_openai_auth</code></td><td>Provider uses OpenAI authentication (default false). Some gateways pair this with <code>~/.codex/auth.json</code> and <code>OPENAI_API_KEY</code>. Do not combine with <code>env_key</code> or command-backed <code>auth</code>.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.http_headers</code> / <code>env_http_headers</code></td><td>Static headers, or headers filled from environment variables when present.</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.request_max_retries</code></td><td>HTTP request retries (default 4).</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.stream_max_retries</code></td><td>Retries after an SSE interruption (default 5).</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.stream_idle_timeout_ms</code></td><td>Idle timeout for SSE streams in milliseconds (default 300000).</td></tr>
</tbody></table>
<p>Reserved provider IDs: <code>openai</code>, <code>ollama</code>, <code>lmstudio</code>, <code>amazon-bedrock</code>, <code>amazon-bedrock-runtime</code>, <code>gcp</code>. Pick a different id for a custom gateway.</p>

<h2>Gemini CLI (and Antigravity CLI)</h2>
<p>Official source for Gemini CLI: <a href="{GEMINI_CFG}">docs/reference/configuration.md</a> in the <code>google-gemini/gemini-cli</code> repository (checked 2026-12-05). Environment variables override settings files; CLI flags override both. Gemini CLI also loads <code>.env</code> files (cwd, then parents, then <code>~/.env</code>).</p>
{pre(gemini_snip)}
<table><thead><tr><th>Variable</th><th>What official docs say</th></tr></thead><tbody>
<tr><td><code>GOOGLE_GEMINI_BASE_URL</code></td><td>Overrides the default base URL for Gemini API requests when using <code>gemini-api-key</code> authentication. Must be a valid URL; HTTPS is required unless the host is <code>localhost</code>, <code>127.0.0.1</code> or <code>[::1]</code>.</td></tr>
<tr><td><code>GEMINI_API_KEY</code></td><td>API key for the Gemini API. Set in the shell or a <code>.env</code> file.</td></tr>
<tr><td><code>GEMINI_MODEL</code></td><td>Default model id; overrides the hardcoded default.</td></tr>
<tr><td><code>GOOGLE_GENAI_API_VERSION</code></td><td>API version string (for example <code>v1</code>) when you need to override the SDK default.</td></tr>
<tr><td><code>GOOGLE_VERTEX_BASE_URL</code></td><td>Base URL for Vertex AI requests (Vertex authentication only). Same HTTPS rule as <code>GOOGLE_GEMINI_BASE_URL</code>.</td></tr>
<tr><td><code>GOOGLE_API_KEY</code></td><td>Google Cloud API key, required for Vertex AI express mode — not a substitute for <code>GEMINI_API_KEY</code> on a Gemini-API-key custom endpoint.</td></tr>
</tbody></table>
<p>The official Gemini CLI / <code>@google/genai</code> clients append <code>/v1beta</code> themselves, so the Base URL should stop before that segment. Putting <code>/v1beta</code> on the value produces <code>/v1beta/v1beta/…</code> and a 404. Antigravity CLI (<code>agy</code>) uses the same <code>GOOGLE_GEMINI_BASE_URL</code> + <code>GEMINI_API_KEY</code> pair; see the <a href="{BASE}/antigravity/">Antigravity page</a> for <code>settings.json</code> display names. <code>agy</code> does not load <code>.env</code> files and ignores <code>GOOGLE_API_KEY</code> (documented on that page).</p>

<h2>OpenCode</h2>
<p>Official source: <a href="{OPENCODE_DOCS}">opencode.ai/docs/providers</a> (checked 2026-12-05). Current docs use a <code>providers</code> object and override <code>settings.baseURL</code> to send a catalog provider through a proxy. <code>settings</code> is package-specific — a field only applies if the selected package supports it.</p>
{pre(opencode_snip)}
<table><thead><tr><th>Key</th><th>What official docs say</th></tr></thead><tbody>
<tr><td><code>providers.&lt;id&gt;.settings.baseURL</code></td><td>Endpoint override for a catalog provider (anthropic, openai, google, or a custom id).</td></tr>
<tr><td><code>providers.&lt;id&gt;.env</code></td><td>Ordered environment variable names that can supply the credential (custom providers).</td></tr>
<tr><td><code>providers.&lt;id&gt;.package</code></td><td>Runtime package, for example <code>@opencode/ai/providers/openai-compatible</code> or <code>@opencode/ai/providers/anthropic</code>.</td></tr>
<tr><td><code>providers.&lt;id&gt;.headers</code> / <code>body</code></td><td>Extra HTTP headers, or JSON fields merged into every request body.</td></tr>
</tbody></table>
<p>Older OpenCode configs (and some third-party integration guides) used a <code>provider</code> object with <code>options.baseURL</code>. If you are on a current V2 build, follow the official <code>providers</code> / <code>settings.baseURL</code> shape above. For QCode's <code>google</code> provider the <code>baseURL</code> must include <code>/v1beta</code> (OpenCode does not append it): <code>https://api.qcode.cc/gemini/v1beta</code>. See the <a href="{BASE}/opencode/">OpenCode page</a>.</p>

<h2>QCode worked example (one key, three prefixes)</h2>
<p>From <a href="{QCODE_ENDPOINTS}">docs.qcode.cc endpoints</a>. Swap the hostname for <code>asia.qcode.cc</code> or <code>us.qcode.cc</code> if you need a closer route; the path stays the same.</p>
<table><thead><tr><th>Client</th><th>Setting</th><th>Value</th></tr></thead><tbody>
<tr><td>Claude Code</td><td><code>ANTHROPIC_BASE_URL</code></td><td><code>https://api.qcode.cc/api</code></td></tr>
<tr><td>Codex CLI</td><td><code>base_url</code></td><td><code>https://api.qcode.cc/openai</code></td></tr>
<tr><td>OpenAI SDK / Cursor / Cline OpenAI Compatible</td><td><code>base_url</code> / Base URL</td><td><code>https://api.qcode.cc/openai/v1</code></td></tr>
<tr><td>Gemini CLI, Antigravity CLI, <code>@google/genai</code></td><td><code>GOOGLE_GEMINI_BASE_URL</code></td><td><code>https://api.qcode.cc/gemini</code></td></tr>
<tr><td>OpenCode <code>google</code> provider</td><td><code>settings.baseURL</code></td><td><code>https://api.qcode.cc/gemini/v1beta</code></td></tr>
</tbody></table>

<h2>Related pages</h2>
<p><a href="{BASE}/troubleshooting/">Troubleshooting</a> · <a href="{BASE}/cursor-cline/">Cursor and Cline</a> · <a href="{BASE}/guides/">Setup cheat sheet</a> · <a href="{BASE}/">Base URL guide</a></p>
'''
    en_page(
        "env-vars/index.html",
        "Claude Code, Codex CLI, Gemini CLI and OpenCode environment variables for a custom endpoint",
        "Reference table of environment variables and config keys for third-party API endpoints: ANTHROPIC_BASE_URL, ANTHROPIC_AUTH_TOKEN, Codex config.toml model_providers, GOOGLE_GEMINI_BASE_URL, OpenCode settings.baseURL. Cited from official docs.",
        "Environment variables and config keys for a custom API endpoint",
        inner,
        faq=faq,
    )


def _cursor_cline(en_page, pre, BASE):
    curl_oa = '''# Confirm the OpenAI-compatible path before pasting into the editor
curl -sS -H "Authorization: Bearer YOUR_API_KEY" \\
  https://api.qcode.cc/openai/v1/models'''
    curl_ant = '''# Confirm the Anthropic path
curl -sS -X POST https://api.qcode.cc/api/v1/messages \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "anthropic-version: 2023-06-01" \\
  -H "content-type: application/json" \\
  -d '{"model":"claude-sonnet-5-5","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}' '''
    howto = howto_page(
        "Point Cursor or Cline at one third-party API key",
        "Pick the Anthropic or OpenAI-compatible provider in the editor, paste the key, set the matching Base URL, add a model ID that the endpoint actually serves, then verify with curl if the editor test fails.",
        [
            ("Decide which protocol the model needs",
             "Claude models on many relays, including QCode, require the Anthropic Messages path. GPT and many Chinese-family models use the OpenAI-compatible path. Do not send a claude-* id to /chat/completions unless the gateway documents that."),
            ("Set one override at a time in Cursor",
             "Cursor Settings → Models: for Claude, fill Anthropic API Key and Override Anthropic Base URL, and leave the OpenAI override off. For GPT or Chinese models, use OpenAI API Key and Override OpenAI Base URL."),
            ("Configure Cline's API Provider",
             "Cline Settings → API Configuration: Anthropic + Use custom base URL for Claude, or OpenAI Compatible (Base URL, API Key, Model ID) for GPT and Chinese models. Official Cline docs describe the OpenAI Compatible fields."),
            ("Add the exact model ID and test",
             "Use an ID the endpoint lists. If the editor's Verify button fails, replay the same path with curl; a JSON 200/401 from curl means the problem is the editor setting, not the key."),
        ],
        url=f"{BASE}/cursor-cline/",
    )
    faq = faq_page([
        ("Can I turn on Cursor's OpenAI and Anthropic Base URL overrides at the same time?",
         "On Cursor 3.31.15 as documented in the QCode Cursor guide (checked 2026-12-04), enabling both at once can send Claude traffic to the OpenAI endpoint and fail (422 / model_not_available_on_endpoint). Use one override at a time: Anthropic for Claude, OpenAI for GPT and Chinese models."),
        ("Why doesn't Cursor Tab use my custom key?",
         "OpenAI's help article on using OpenAI models in Cursor states that bring-your-own-key covers local Chat and Agent features, not Cursor Tab, Auto, Cloud or Background Agents, Automations, the Cursor CLI, or Cursor's API and SDK. Tab continues to use Cursor-supplied models."),
        ("Which Cline provider should I pick for Claude?",
         "Anthropic, with a custom base URL. Official Cline docs cover the separate OpenAI Compatible provider (Base URL, API Key, Model ID) for OpenAI-compatible endpoints. A claude-* ID on the OpenAI Compatible route will fail on gateways that serve Claude only on the Anthropic path."),
        ("Cline OpenAI Compatible returns 404 after I set the host without /v1. Why?",
         "Cline's official OpenAI Compatible doc says the Base URL is the provider's endpoint, not https://api.openai.com/v1. Starting with Cline v4.1.25, the OpenAI Compatible provider uses the Base URL string verbatim and does not append /v1, so QCode users must enter https://api.qcode.cc/openai/v1."),
    ])
    inner = f'''
<p>The same third-party key can drive Cursor and the Cline VS Code extension if you set the matching OpenAI-compatible or Anthropic Base URL. This page is the short, vendor-neutral version of that setup, plus the mistakes that produce 404, 401 and <code>model_not_available_on_endpoint</code>.</p>
<p>Sources: <a href="{CLINE_DOCS}">Cline official OpenAI Compatible docs</a>, <a href="{OPENAI_CURSOR}">OpenAI help: using OpenAI models in Cursor</a> (BYOK scope), and — for the QCode worked example and Cursor 3.31.15 field names — <a href="{QCODE_CURSOR}">QCode's Cursor guide</a> and <a href="{QCODE_CLINE}">Cline guide</a> (checked 2026-12-04). Cursor's own docs may change labels; confirm in <code>Cursor Settings → Models</code> and in Cursor's documentation. I run qcode.cc, an independent API service.</p>

<h2>Which Base URL to paste</h2>
<p>Editors append the API path for you. Paste only the prefix, with no trailing slash and without <code>/chat/completions</code> or <code>/v1/messages</code>.</p>
<table><thead><tr><th>What you want to call</th><th>Typical setting</th><th>QCode worked example</th></tr></thead><tbody>
<tr><td>Claude models (Anthropic Messages)</td><td>Anthropic Base URL — client appends <code>/v1/messages</code></td><td><code>https://api.qcode.cc/api</code></td></tr>
<tr><td>GPT and many Chinese-family models (OpenAI Chat Completions)</td><td>OpenAI-compatible Base URL — client appends <code>/chat/completions</code> or <code>/models</code></td><td><code>https://api.qcode.cc/openai/v1</code></td></tr>
</tbody></table>
<p>On QCode, Claude IDs are not served on the OpenAI path and GPT IDs are not served on the Anthropic path. Sending the wrong family produces <code>model_not_available_on_endpoint</code>, which is a protocol error, not a bad key. Live IDs: <a href="{MODELS}">qcode.cc/en/models</a>. Other gateways may differ — follow their docs.</p>
{pre(curl_oa)}
{pre(curl_ant)}

<h2>Cursor</h2>
<p>Open <code>Cursor Settings → Models</code> (on many builds, <code>Ctrl+,</code> / <code>Cmd+,</code>, or <code>Ctrl/Cmd+Shift+J</code>). You will typically see separate OpenAI and Anthropic API key fields, each with an "Override … Base URL" toggle.</p>
<ol>
<li>Sign in to your Cursor account first. Recent Cursor builds show a login gate before Models settings are usable; that is a Cursor account requirement, not something a third-party key replaces.</li>
<li><strong>For Claude:</strong> paste the key under Anthropic API, turn on <code>Override Anthropic Base URL</code>, and enter the Anthropic prefix (QCode: <code>https://api.qcode.cc/api</code>). Leave <code>Override OpenAI Base URL</code> off and empty. Add a Claude model id (for example <code>claude-sonnet-5-5</code> or <code>claude-opus-5-5</code>) with <code>+ Add model</code> if it is not already listed, enable it, then use Verify if the build still has that button.</li>
<li><strong>For GPT or Chinese models:</strong> paste the same key under OpenAI API, turn on <code>Override OpenAI Base URL</code>, and enter the OpenAI-compatible prefix (QCode: <code>https://api.qcode.cc/openai/v1</code>). Add the exact model id (for example <code>gpt-6.2-sol</code> or <code>glm-5.3</code>).</li>
<li>Do not enable both overrides at once if you are calling Claude. On Cursor 3.31.15, that combination can route Claude requests to the OpenAI endpoint and fail with 422 / <code>model_not_available_on_endpoint</code>. Switch the override when you switch families.</li>
</ol>
<p>Limits you should expect (from <a href="{OPENAI_CURSOR}">OpenAI's Cursor help article</a> and Cursor BYOK behavior documented there):</p>
<ul>
<li>Bring-your-own-key applies to local Chat and Agent features. It does <em>not</em> apply to Cursor Tab, Auto, Cloud or Background Agents, Automations, the Cursor CLI, or Cursor's API and SDK. Tab will not start using your gateway after you set a Base URL — that is intended.</li>
<li>Requests still go through Cursor's backend for prompt building; a custom key is not a direct editor-to-gateway connection. If you need a client that talks to the gateway itself, use Claude Code, Codex CLI, Cline or a similar local client.</li>
<li>On Cursor Teams / Enterprise plans, third-party model requests may still be billed at Cursor's token rate in addition to your gateway. Check Cursor's current plan terms.</li>
<li>If Verify fails but the curl commands above return JSON, look for a trailing slash, a missing <code>/v1</code> on the OpenAI path, or a model id that the protocol does not serve.</li>
</ul>
<p>Step-by-step screenshots for QCode: <a href="{QCODE_CURSOR}">docs.qcode.cc Cursor guide</a>.</p>

<h2>Cline (VS Code extension)</h2>
<p>Official setup for an OpenAI-compatible provider is in <a href="{CLINE_DOCS}">Cline's OpenAI Compatible documentation</a>: open the Cline settings panel (gear), set <strong>API Provider</strong> to <strong>OpenAI Compatible</strong>, then fill <strong>Base URL</strong>, <strong>API Key</strong> and <strong>Model ID</strong>. The Base URL is the provider's endpoint, not <code>https://api.openai.com/v1</code>.</p>
<p>For Claude, use Cline's <strong>Anthropic</strong> provider instead, enable <strong>Use custom base URL</strong>, and paste the Anthropic prefix.</p>
<table><thead><tr><th>Goal</th><th>API Provider</th><th>QCode Base URL</th><th>Model ID examples</th></tr></thead><tbody>
<tr><td>Claude</td><td>Anthropic, with "Use custom base URL"</td><td><code>https://api.qcode.cc/api</code></td><td><code>claude-opus-5-5</code>, <code>claude-sonnet-5-5</code></td></tr>
<tr><td>GPT or Chinese models</td><td>OpenAI Compatible</td><td><code>https://api.qcode.cc/openai/v1</code></td><td><code>gpt-6.2-sol</code>, <code>glm-5.3</code></td></tr>
</tbody></table>
<ul>
<li><strong>Include <code>/v1</code> on the OpenAI Compatible URL.</strong> From Cline v4.1.25 the OpenAI Compatible provider uses the Base URL string verbatim and does not append <code>/v1</code>. Omitting it against QCode returns HTTP 404. (Older mental models of "the client always adds /v1" do not apply here.)</li>
<li>Do not put <code>/v1</code> or <code>/v1/messages</code> on the Anthropic custom base URL. Cline appends <code>/v1/messages</code>; a doubled path returns <code>Invalid URL (POST /v1/v1/messages)</code>.</li>
<li>In OpenAI Compatible mode the model list may be empty — type the id by hand. In Anthropic mode, pick an id from the list when you can, so it matches what the extension expects.</li>
<li>Cline 4.1.27's Anthropic stream parser does not accept a <code>web_search_tool_result</code> block. If you see a red "Type validation failed" error mentioning that type, turn <strong>Web Search</strong> off under Feature Settings → AGENT and reload the window. The key and Base URL are not the cause.</li>
<li>Cline Desktop uses the same idea (provider + custom base URL) but different chrome; this page describes the VS Code extension. Current Cline builds have removed a custom Base URL field from the built-in Google Gemini provider UI, so this page does not claim a native Gemini setup inside Cline.</li>
</ul>
<p>Screenshots for QCode: <a href="{QCODE_CLINE}">docs.qcode.cc Cline guide</a>.</p>

<h2>Using Cursor and Claude Code side by side</h2>
<p>Cursor Chat / Composer follows the Models settings above. The <code>claude</code> CLI in the integrated terminal follows <code>ANTHROPIC_BASE_URL</code> and <code>ANTHROPIC_AUTH_TOKEN</code> (or a <code>~/.claude/settings.json</code> <code>env</code> block). The two configs are independent and can share one key. See the <a href="{BASE}/env-vars/">environment variable reference</a> and <a href="{BASE}/troubleshooting/">troubleshooting</a>.</p>

<h2>Related pages</h2>
<p><a href="{BASE}/troubleshooting/">Troubleshooting</a> · <a href="{BASE}/env-vars/">Environment variables</a> · <a href="{BASE}/guides/">Setup cheat sheet</a> · <a href="{BASE}/compare/">How to evaluate a relay</a></p>
'''
    en_page(
        "cursor-cline/index.html",
        "Use one API key in Cursor and Cline (OpenAI-compatible and Anthropic Base URL)",
        "Point Cursor and the Cline VS Code extension at a third-party API: Override OpenAI / Anthropic Base URL in Cursor Settings → Models, and Cline's Anthropic or OpenAI Compatible provider. Includes path rules, model IDs and limits such as Cursor Tab.",
        "Use one API key in Cursor and Cline",
        inner,
        faq=faq,
        howto=howto,
    )


def _compare(en_page, pre, BASE):
    bench = '''curl -fsSLO https://raw.githubusercontent.com/ethan-cur/llm-relay-bench/main/relay_bench.py
export LLM_API_KEY="YOUR_API_KEY"   # read from the environment, never passed on the command line

# Anthropic path (what Claude Code uses). Use a model id the endpoint actually serves.
python3 relay_bench.py --anthropic https://gateway.example.com --anthropic-model MODEL_ID \\
  --runs 10 --label "city, ISP, wired-or-wifi" --out result.json

# OpenAI Chat Completions + Codex Responses
python3 relay_bench.py --openai https://gateway.example.com/v1 --openai-model MODEL_ID \\
  --responses https://gateway.example.com/v1 --responses-model MODEL_ID \\
  --runs 10 --label "city, ISP, wired-or-wifi" --out result.json'''
    howto = howto_page(
        "Evaluate an LLM API relay before you depend on it",
        "Measure time to first token yourself, confirm each protocol path, read billing rules, and treat model-id echo as a signal rather than proof.",
        [
            ("Measure latency from where you work",
             "Run the same short streamed prompt many times against the candidate endpoint. Report median and p90 time to first token and the error rate, and label the city and network. Geography often dominates the number."),
            ("Check every protocol you need",
             "Claude Code needs Anthropic Messages, Codex CLI needs the OpenAI Responses API, most IDE plugins need Chat Completions, and Gemini clients need the Gemini native path. A 200 on one path does not prove the others."),
            ("Read how billing is published",
             "Look for a public per-model rate, a stated service multiplier against the official price, and a usage log you can reconcile line by line. Prefer numbers you can replay over slogans."),
            ("Treat fidelity checks as signals",
             "A matching model field and working prompt-cache accounting are consistent with a genuine upstream model; they cannot prove it. Publish the raw JSON rather than a single screenshot."),
        ],
        url=f"{BASE}/compare/",
    )
    faq = faq_page([
        ("What should I measure first on a new relay?",
         "Time to first token (median and p90) and error rate, from the network you will actually use, on the protocol your tool speaks. A fast endpoint that fails one request in five is not fast. llm-relay-bench is one way to do that."),
        ("Does a correct model name in the response prove the model is authentic?",
         "No. Officially, even llm-relay-bench treats a matching model field and prompt-cache accounting as signals, not proof. Anyone who claims a single test proves authenticity is overselling."),
        ("Why run the test myself instead of trusting a published leaderboard?",
         "Latency is mostly geography and last-mile network. A number from another city or a vendor's own lab will not match yours. The method in llm-relay-bench is designed to be rerun and the JSON published."),
    ])
    inner = f'''
<p>Every API relay claims to be fast and stable. The useful question is whether you can measure that yourself, on the protocols your tools actually use, and whether billing is published in a form you can check. This page is a method, not a ranking, and it does not name or disparage other providers.</p>
<p>I run qcode.cc, an independent API service. The open tools linked here were written so people can test relays — including ours — from their own network. They ship with no built-in provider list.</p>

<h2>1. Latency, from where you sit</h2>
<p>Time to first token (TTFT) on a short streamed request is the number coding tools feel. Measure it yourself:</p>
<ul>
<li>Use the same small prompt and a tiny <code>max_tokens</code> everywhere, with streaming on.</li>
<li>Give each run a unique nonce so a response cache cannot make the relay look faster than it is.</li>
<li>Report the <strong>median and p90</strong>, never the best run, and report the <strong>error rate</strong> next to latency.</li>
<li>Label the city, ISP, and whether you were on wired or Wi-Fi. A number from another continent is a different test.</li>
</ul>
<p><a href="{BENCH}">llm-relay-bench</a> is a one-file, standard-library Python probe that does this for Anthropic Messages, OpenAI Chat Completions, and OpenAI Responses (the API Codex CLI uses with <code>wire_api = "responses"</code>). For a quicker "is the path even right?" pass, use <a href="{CHECK}">llm-endpoint-check</a>.</p>
{pre(bench)}

<h2>2. Protocol coverage</h2>
<p>A relay can be healthy on one path and missing on another. Check the ones your tools need:</p>
<table><thead><tr><th>Tool family</th><th>Protocol to probe</th></tr></thead><tbody>
<tr><td>Claude Code, Cline Anthropic, many Claude clients</td><td>Anthropic Messages <code>POST /v1/messages</code></td></tr>
<tr><td>Codex CLI</td><td>OpenAI Responses <code>POST /responses</code> (<code>wire_api = "responses"</code> only, in current official Codex docs)</td></tr>
<tr><td>OpenAI SDKs, Cursor OpenAI override, Cline OpenAI Compatible</td><td>Chat Completions <code>POST /chat/completions</code> and usually <code>GET /models</code></td></tr>
<tr><td>Gemini CLI, Antigravity CLI, OpenCode <code>google</code></td><td>Gemini native path (often <code>/v1beta/models/…</code>)</td></tr>
</tbody></table>
<p>Also look at failure shape: a wrong path should return JSON 404, not an HTML landing page with HTTP 200. Redirects (<code>http</code> → <code>https</code>, trailing slash) matter because many clients drop the POST body. See <a href="{BASE}/troubleshooting/">troubleshooting</a>.</p>

<h2>3. Model IDs and "authenticity"</h2>
<p>Two separate questions get mixed together:</p>
<ul>
<li><strong>Is this id served on this path?</strong> That is a directory problem. If <code>GET /models</code> (or the vendor's model page) does not list the id, or a request returns <code>model not found</code> / <code>model_not_available_on_endpoint</code>, you have the wrong protocol or a typo. On some relays, including QCode, Claude IDs work only on the Anthropic path.</li>
<li><strong>Is the model behind that id what the name suggests?</strong> A matching <code>model</code> field in the JSON, working prompt-cache usage fields, and consistent token accounting are <em>signals</em>. They are not proof. The llm-relay-bench README states this explicitly: fidelity results cannot prove a genuine upstream model, and a single test that claims to prove authenticity is overselling.</li>
</ul>
<p>When you publish a comparison, publish the raw JSON and say if you work for the relay you tested.</p>

<h2>4. Billing transparency</h2>
<p>Prefer a provider that lets you reconcile a bill without a slogan:</p>
<ul>
<li>A public per-model input / output / cache rate, with a stated service multiplier against the official vendor price when one is used.</li>
<li>A usage log or invoice line that you can match to an individual request (model, tokens, cache writes and reads).</li>
<li>Clear product rules: daily quota vs a one-off pack, what happens at month end, concurrency, and how upgrades work.</li>
<li>Prompt-cache accounting that includes cache writes and reads, not only <code>input_tokens</code>. On Anthropic-style caching, <code>input_tokens</code> is often only the uncached part; a self-check that ignores cache fields will flag honest providers. llm-relay-bench sums the cache fields for that reason.</li>
</ul>
<p>Worked example for the service I operate: QCode publishes per-model rates and a service rate of <strong>×1.0</strong> for Anthropic Claude, OpenAI / Codex, and Google Gemini (official price × service rate, checked on <a href="{MODELS}">qcode.cc/en/models</a> on 2026-12-05). Plan shapes and pack prices are on <a href="{PRICING}">qcode.cc/en/pricing</a> (Starter is listed at $9.00/mo for $5 of quota per day; a small pay-as-you-go pack is listed at $4 for $30 of quota). Those figures will change — read the live pages. This is not a comparison against anyone else.</p>

<h2>5. What this page will not do</h2>
<p>It will not rank named competitors, quote unnamed benchmarks as fact, or claim that any relay is official, authorized, or a partner of Anthropic, OpenAI or Google. If you need a client config after you have picked an endpoint, use the <a href="{BASE}/guides/">cheat sheet</a>, the <a href="{BASE}/env-vars/">environment variable reference</a>, or the <a href="https://ethan-cur.github.io/claude-code-config-generator/">config generator</a>.</p>
'''
    en_page(
        "compare/index.html",
        "How to evaluate an LLM API relay: latency, protocols and billing",
        "A vendor-neutral method for evaluating any API relay or gateway: measure time to first token with llm-relay-bench, confirm Claude / Codex / OpenAI / Gemini protocol coverage, and read published rates. No competitor ranking.",
        "How to evaluate an LLM API relay",
        inner,
        faq=faq,
        howto=howto,
    )
