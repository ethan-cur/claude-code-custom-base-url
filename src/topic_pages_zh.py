"""Simplified Chinese versions of the four search-intent topic pages."""
from seo import faq_page, howto_page
import topic_snippets as snip
from topic_pages import (
    CLAUDE_DOCS, CODEX_ADV, CODEX_REF, GEMINI_CFG, OPENCODE_DOCS,
    CLINE_DOCS, OPENAI_CURSOR, QCODE_ENDPOINTS, QCODE_CURSOR, QCODE_CLINE,
    BENCH, CHECK, MODELS, PRICING, lang_alts,
)


def register(en_page, pre, BASE):
    _troubleshooting(en_page, pre, BASE)
    _env_vars(en_page, pre, BASE)
    _cursor_cline(en_page, pre, BASE)
    _compare(en_page, pre, BASE)


def _troubleshooting(en_page, pre, BASE):
    curl, claude_env, claude_settings, codex_toml, qcode_claude, qcode_codex, timeout_env = (
        snip.curl, snip.claude_env, snip.claude_settings, snip.codex_toml,
        snip.qcode_claude, snip.qcode_codex, snip.timeout_env,
    )
    howto = howto_page(
        "排查 Claude Code 或 Codex CLI 的自定义 Base URL 报错",
        "先用 curl 打网关，确认客户端会拼接的路径和认证请求头，再改 config.toml 或环境变量。",
        [
            ("用 curl 测端点",
             "对客户端实际请求的路径发 POST（Claude Code：{base}/v1/messages，Codex：{base}/responses，OpenAI SDK：{base}/chat/completions）。正常的 API 应返回 JSON，而不是 HTML 页面。记下 HTTP 状态码，以及有没有发生跳转。"),
            ("核对路径前缀",
             "Claude Code 的 ANTHROPIC_BASE_URL 不要带 /v1。Codex 和多数 OpenAI SDK 通常要带 /v1，除非网关文档写了别的前缀，例如 /api 或 /openai。"),
            ("核对认证请求头",
             "ANTHROPIC_AUTH_TOKEN 会以 Authorization: Bearer 发出。ANTHROPIC_API_KEY 会以 X-Api-Key 发出。Codex 用 env_key，或 requires_openai_auth 加上 auth.json，不要两种一起用。"),
            ("只用该协议实际提供的模型 ID",
             "ID 以 GET /models 为准。不要把 Claude 模型发到 OpenAI Chat Completions 路径（反过来也不行），除非网关文档写明支持这种映射。"),
            ("确认客户端真正读取的配置位置",
             "Claude Code：检查 shell 和 ~/.claude/settings.json 的 env。Codex：把 model_providers 写在 ~/.codex/config.toml；项目目录里的文件覆盖不了这些项。"),
        ],
        url=f"{BASE}/zh/troubleshooting/",
    )
    faq = faq_page([
        ("设置了 ANTHROPIC_BASE_URL 为什么还是 404？",
         "最常见是路径前缀填错。Claude Code 会在 ANTHROPIC_BASE_URL 后面拼接 /v1/messages，所以这个值本身不要再以 /v1 结尾。/v1/v1/ 重复，或末尾多了斜杠，也会 404。用 curl 打最终完整地址确认。"),
        ("ANTHROPIC_AUTH_TOKEN 和 ANTHROPIC_API_KEY 有什么区别？",
         "按 Claude Code 环境变量文档：ANTHROPIC_AUTH_TOKEN 会变成 Authorization: Bearer <值>；ANTHROPIC_API_KEY 则以 X-Api-Key 发送，设置后会替代 Claude 订阅账号。多数第三方网关用 Bearer。除非网关要求两个都带，只设其中一个。"),
        ("Codex 报 wire_api 或 /chat/completions 相关错误是为什么？",
         "当前 Codex 开发者文档只支持 wire_api = \"responses\"（不写时也是这个默认值）。Codex 会向 {base_url}/responses 发 POST。只实现了 Chat Completions 的网关接不上。旧配置里的 wire_api = \"chat\" 需要改掉。"),
        ("请求返回 HTTP 200，但正文是 HTML，说明端点是好的吗？",
         "往往不是：很多网关在前缀不是 API 路由、或没带 Key 时，会返回介绍页。应对完整 API 路径做 POST，并在同一个终端里带上 Key，期望看到 JSON。"),
        ("已经设了 Base URL，Claude Code 怎么还在走订阅账号？",
         "Base URL 或 Key 没有被读到。按文档，settings.json 里 env 的值在多数会话中会覆盖 shell 里的同名变量。两处都查一下，重启 claude；Windows 改了用户环境变量后要新开终端。"),
    ])
    inner = f'''
<p>首页的 <a href="{BASE}/zh/">Base URL 指南</a>里有一张简表。本页是更完整的排查顺序：可直接复制的配置、文档里的变量名，以及建议的检查步骤。我是 qcode.cc 的运营者，qcode.cc 是独立 API 服务；示例用的是 QCode 路径，换主机名即可用于其他兼容网关。</p>
<p>依据：<a href="{CLAUDE_DOCS}">Claude Code 环境变量文档</a>、<a href="{CODEX_ADV}">Codex 高级配置</a>、<a href="{CODEX_REF}">Codex 配置参考</a>，以及示例所用的 <a href="{QCODE_ENDPOINTS}">QCode 端点与路径说明</a>。</p>
<p>配置片段与<a href="{BASE}/troubleshooting/" hreflang="en">英文版</a>完全相同。</p>

<h2>1. 先测端点，再怀疑客户端</h2>
<p>在即将启动工具的同一个终端里跑下面的命令，确保 Key 真的已导出。也可以用 <a href="{CHECK}">llm-endpoint-check</a>，一次给出状态码、Content-Type、是否跳转，以及首字节时间。</p>
{pre(curl)}
<p>怎么看结果：</p>
<ul>
<li>返回 JSON，状态码是 <code>401</code> / <code>400</code>，通常说明路径已经打通（Key 无效或没带请求体）。</li>
<li><code>GET /models</code> 或一次小补全返回 JSON 且 <code>200</code>，说明路径和 Key 都可用。</li>
<li>HTTP 200 但正文是 HTML，多半打到了介绍页，而不是 API 路由——或者根本没带上 Key。</li>
<li>出现 <code>301</code> / <code>302</code> 要当心：不少客户端遇到跳转会丢掉 POST 请求体。请直接填最终的 <code>https</code> 地址，避免再跳一次。</li>
<li><code>404</code> 几乎都是前缀问题（少写、写成 <code>/v1/v1</code>，或末尾多了斜杠）。</li>
</ul>

<h2>2. 404 和 <code>/v1/v1/</code>：路径前缀填错</h2>
<p>客户端会自己拼接路径，Base URL 只填前缀。</p>
<table><thead><tr><th>客户端</th><th>配置项</th><th>客户端会拼接</th><th>常见写法</th></tr></thead><tbody>
<tr><td>Claude Code</td><td><code>ANTHROPIC_BASE_URL</code></td><td><code>/v1/messages</code></td><td><code>https://gateway.example.com</code>（不要带 <code>/v1</code>）</td></tr>
<tr><td>Codex CLI</td><td><code>[model_providers.&lt;id&gt;]</code> 里的 <code>base_url</code></td><td><code>/responses</code></td><td><code>https://gateway.example.com/v1</code></td></tr>
<tr><td>OpenAI SDK、Cursor、Cline（OpenAI Compatible）</td><td><code>base_url</code> / Base URL</td><td><code>/chat/completions</code>、<code>/models</code></td><td>一般是 <code>https://gateway.example.com/v1</code></td></tr>
</tbody></table>
<p>以网关自己的文档为准，不必死套「常见写法」。例如 QCode：Claude Code 填 <code>https://api.qcode.cc/api</code>（实际请求 <code>/api/v1/messages</code>），Codex 填 <code>https://api.qcode.cc/openai</code>（请求 <code>/openai/responses</code>；QCode 把它和 <code>/openai/v1/responses</code> 视为同一条路径）。</p>
<p>如果报错地址里出现 <code>/v1/v1/</code>，从 Base URL 里去掉 <code>/v1</code>。末尾也不要加斜杠，否则可能变成 <code>//v1/messages</code>。</p>

<h2>3. 401 和 <code>invalid x-api-key</code>：请求头不对，或 Key 没带上</h2>
<p>Claude Code 环境变量文档里写的是：</p>
<ul>
<li><code>ANTHROPIC_AUTH_TOKEN</code> —— 以 <code>Authorization: Bearer &lt;值&gt;</code> 发送。多数中转站用这种。</li>
<li><code>ANTHROPIC_API_KEY</code> —— 以 <code>X-Api-Key</code> 发送。设置之后，会替代 Claude Pro / Max / Team / Enterprise 订阅（<code>-p</code> 模式始终如此；交互模式需你同意一次）。要改回订阅，执行 <code>unset ANTHROPIC_API_KEY</code>。</li>
</ul>
<p>除非网关要求两个都带，只设其中一个。留意引号、空格和被截断的 Key。在<strong>同一个</strong>终端里用 <code>echo "$ANTHROPIC_AUTH_TOKEN"</code> 确认。settings 文件里的 <code>env</code> 在多数会话中会覆盖 shell 变量（详见 <a href="{BASE}/zh/env-vars/">环境变量说明</a>）。</p>
{pre(claude_env)}
<p>或者写进 <code>~/.claude/settings.json</code>，从终端、VS Code、JetBrains 启动都会生效：</p>
{pre(claude_settings)}

<h2>4. <code>model not found</code> / 该端点不提供此模型</h2>
<p>ID 写错、已经下线，或这条协议根本不提供这个模型。用 <code>GET /models</code>（或网关的模型页）列出的 ID，原样填写。</p>
<p>在 QCode 上，这是协议用错，不是 Key 无效：Claude 模型只走 Anthropic 路径，GPT 只走 OpenAI 路径，Gemini 只走 Gemini 路径。把 <code>claude-*</code> 发到 <code>/openai/v1/chat/completions</code>，会返回 <code>model_not_available_on_endpoint</code>，即使 Key 是错的也一样——所以不要把它当成认证失败。说明见 <a href="{QCODE_ENDPOINTS}">端点与路径</a>。在线型号列表：<a href="{MODELS}">qcode.cc/en/models</a>。</p>
<p>如果网关用了 Claude Code 内置别名以外的 ID，文档提供了 <code>ANTHROPIC_CUSTOM_MODEL_OPTION</code>，可以把这个 ID 加进 <code>/model</code> 列表。</p>

<h2>5. Codex CLI：<code>config.toml</code> 里的 provider 段</h2>
<p>按文档：在 <code>[model_providers.&lt;id&gt;]</code> 下定义自定义 provider，再用 <code>model_provider</code> 指向这个 id。不要占用这些保留 id：<code>openai</code>、<code>ollama</code>、<code>lmstudio</code>、<code>amazon-bedrock</code>、<code>amazon-bedrock-runtime</code>、<code>gcp</code>。</p>
{pre(codex_toml)}
<p>然后执行 <code>export MYGATEWAY_API_KEY="YOUR_API_KEY"</code>，再运行 <code>codex</code>。</p>
<ul>
<li><code>wire_api</code> —— 配置参考写明：当前只支持 <code>responses</code>，不写则用这个默认值。Codex 会请求 <code>POST {{base_url}}/responses</code>。只支持 Chat Completions 的网关接不上。如果旧文件里还有 <code>wire_api = "chat"</code>，请改掉。</li>
<li>认证 —— 用 <code>env_key</code>，<em>或</em> <code>requires_openai_auth = true</code> 并在 <code>~/.codex/auth.json</code> 里写 <code>{{"OPENAI_API_KEY": "YOUR_API_KEY"}}</code>。文档还提醒：不要把命令式的 <code>[model_providers.&lt;id&gt;.auth]</code> 和 <code>env_key</code>、<code>experimental_bearer_token</code>、<code>requires_openai_auth</code> 混用。</li>
<li>文件位置 —— 用户级配置是 <code>~/.codex/config.toml</code>。配置参考写明：项目里的 <code>.codex/config.toml</code> 覆盖不了 <code>model_provider</code>、<code>model_providers</code>、<code>openai_base_url</code>。把 provider 段写在用户级文件里。</li>
</ul>
<p>QCode 示例（只选一种认证方式，这里用 <code>requires_openai_auth</code> + <code>auth.json</code>）：</p>
{pre(qcode_codex)}
<p>更多说明见 <a href="{BASE}/codex/">Codex CLI 页面</a>（英文）。</p>

<h2>6. 流式卡住和超时</h2>
<p>如果一直等不到首个 token，或流在长时间停顿后断开，请调文档里已经写明的空闲 / 响应头超时，不要自己发明客户端参数。</p>
{pre(timeout_env)}
<ul>
<li><code>API_TIMEOUT_MS</code>（Claude Code）：每次尝试等待响应<em>头</em>的毫秒数。响应头到达之后，流可以继续跑。文档中的默认值是 600000（10 分钟）。网络或代理较慢时可以调大。设为 <code>0</code> 可取消这项限制（Claude Code v2.1.305+）；本地非流式请求仍会在 300 秒后超时。</li>
<li><code>API_FORCE_IDLE_TIMEOUT</code>：文档描述了一个 5 分钟的响应体空闲中止，在直连 Anthropic API 以外的提供方上默认启用（部分 AWS 路径除外）。网关在分块之间停顿超过五分钟时，可设为 <code>0</code> 关闭这项中止。流式看门狗仍可能在长时间无数据时断开；<code>CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS</code>（v2.1.210+，限制在 10 秒到 30 分钟）用于调整字节级看门狗。文档里还提到事件级的 <code>CLAUDE_STREAM_IDLE_TIMEOUT_MS</code>。</li>
<li>Codex 文档中的默认值：<code>request_max_retries</code> 为 4，<code>stream_max_retries</code> 为 5，<code>stream_idle_timeout_ms</code> 为 300000（5 分钟）。SSE 在慢链路上空闲时，可增大 <code>stream_idle_timeout_ms</code>。</li>
</ul>
<p>如果所有请求都卡住，可换同一网关的其他地区域名，或检查公司代理（下一节）。<code>429</code> 是限流，<code>402</code> 多半是额度用完——等一会、降低并发或充值。这和路径填错不是一类问题。</p>

<h2>7. 公司代理（<code>HTTPS_PROXY</code>）</h2>
<p>Claude Code 的环境变量列表在 <code>CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR</code> 的说明里提到了 <code>HTTPS_PROXY</code> / <code>https_proxy</code>：Claude Code 会读取它，并且默认会给缺少协议前缀的 <code>host:port</code> 做补全。如果必须走代理，建议写成完整 URL：</p>
{pre('export HTTPS_PROXY="http://proxy.example.com:8080"\\n# optional, if the repair of a bare host:port is in the way:\\n# export CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR=1')}
<p>若网关因为预发布的 <code>anthropic-beta</code> 请求头或额外字段而拒请求，文档提供了 <code>CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS=1</code> 来去掉这些内容。若流式中途失败后的非流式回退导致工具被执行两次，可用 <code>CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK=1</code> 关闭回退。</p>

<h2>8. Claude Code 仍走订阅，或改了配置却「没反应」</h2>
<ul>
<li>文档中的优先级：同一变量同时出现在 shell 和 settings 文件的 <code>env</code> 里时，多数会话以 settings 为准。export「没用」时，检查 <code>~/.claude/settings.json</code>、<code>.claude/settings.json</code> 和 <code>.claude/settings.local.json</code>。</li>
<li>Windows 上，用户级环境变量要新开终端才生效。</li>
<li>有些功能在启动时读取一次配置，改完后需要重新启动 <code>claude</code>。</li>
<li>从 Claude Code v2.1.196 起，当 <code>ANTHROPIC_BASE_URL</code> 指向 <code>api.anthropic.com</code> 以外的主机时，Remote Control 不可用。这是文档写明的行为，不是配置错误。</li>
</ul>
<p>QCode 示例：</p>
{pre(qcode_claude)}

<h2>相关页面</h2>
<p><a href="{BASE}/zh/env-vars/">环境变量说明</a> · <a href="{BASE}/zh/cursor-cline/">Cursor 和 Cline</a> · <a href="{BASE}/zh/compare/">如何评估中转</a> · <a href="{BASE}/guides/zh/">配置速查表</a> · <a href="{BASE}/codex/">Codex</a> · <a href="{BASE}/gemini/">Gemini</a> · <a href="{BASE}/opencode/">OpenCode</a> · <a href="{BASE}/troubleshooting/" hreflang="en">English</a></p>
'''
    en_page(
        "zh/troubleshooting/index.html",
        "排查 Claude Code 与 Codex CLI 自定义 Base URL 报错（401、404、模型找不到）",
        "排查 Claude Code 和 Codex CLI 的自定义 Base URL 报错：401 与 ANTHROPIC_AUTH_TOKEN / ANTHROPIC_API_KEY，404 和 /v1/v1/，模型找不到，Codex config.toml 与 wire_api = responses，流式超时和 HTTPS_PROXY。",
        "排查 Claude Code 与 Codex CLI 自定义 Base URL 报错",
        inner,
        faq=faq,
        howto=howto,
        alternates=lang_alts(BASE, "troubleshooting"),
        lang="zh",
    )


def _env_vars(en_page, pre, BASE):
    claude_snip, codex_snip, gemini_snip, opencode_snip = (
        snip.claude_snip, snip.codex_snip, snip.gemini_snip, snip.opencode_snip,
    )
    faq = faq_page([
        ("该设 ANTHROPIC_AUTH_TOKEN 还是 ANTHROPIC_API_KEY？",
         "ANTHROPIC_AUTH_TOKEN 会变成 Authorization: Bearer，多数第三方网关用这个。ANTHROPIC_API_KEY 以 X-Api-Key 发送，设置后会替代 Claude 订阅。除非网关要求两个都带，只设一个。依据：Claude Code 环境变量文档。"),
        ("Claude Code 的 settings.json 会覆盖我在 shell 里 export 的值吗？",
         "多数会话会。文档写明：同一变量同时出现在 shell 和 settings 的 env 里时，以 settings 为准。export 看起来没生效时，先看 ~/.claude/settings.json。"),
        ("Codex 的自定义 provider 应该写在哪儿？",
         "写在用户级的 ~/.codex/config.toml。配置参考写明：项目里的 .codex/config.toml 覆盖不了 model_provider、model_providers 和 openai_base_url。"),
        ("Gemini CLI 的 GOOGLE_GEMINI_BASE_URL 要不要带 /v1beta？",
         "Gemini CLI 和 @google/genai SDK 会自己拼接 /v1beta，Base URL 里不要再写。OpenCode 的 google provider 不会自动加 /v1beta，所以它的 baseURL 必须带上。变量本身见 Gemini CLI 文档；要不要加 /v1beta，见 QCode 端点说明以及本站的 OpenCode / Gemini 页面。"),
    ])
    inner = f'''
<p>把 Claude Code、Codex CLI、Gemini CLI 和 OpenCode 指到第三方端点时，常用的环境变量和配置项都在这页。这里不是把文档里的每一个变量都抄过来，只收录和自定义 Base URL、认证请求头、模型 ID、超时、代理相关的项。完整列表以各产品文档为准，若有出入以文档为准。</p>
<p>我是 qcode.cc 的运营者，qcode.cc 是独立 API 服务。文末的 QCode 取值只是示例。配置片段与<a href="{BASE}/env-vars/" hreflang="en">英文版</a>完全相同。</p>

<h2>Claude Code</h2>
<p>文档：<a href="{CLAUDE_DOCS}">code.claude.com/docs/en/env-vars</a>（2026-12-05 核对）。变量可以写在 shell 里，也可以写在 <code>~/.claude/settings.json</code>、<code>.claude/settings.json</code> 或 <code>.claude/settings.local.json</code> 的 <code>env</code> 下。settings 文件里的值会按原样拷贝，<code>~</code> 和 <code>$HOME</code> 不会展开，路径必须写绝对路径。同一变量同时出现在 shell 和 settings 的 <code>env</code> 里时，多数会话以 settings 为准。</p>
{pre(claude_snip)}
<table><thead><tr><th>变量 / 配置项</th><th>文档说明</th></tr></thead><tbody>
<tr><td><code>ANTHROPIC_BASE_URL</code></td><td>覆盖 API 端点，把请求转到代理或网关。从 v2.1.196 起，指向 <code>api.anthropic.com</code> 以外的主机时，Remote Control 不可用。Claude Code 会拼接 <code>/v1/messages</code>——除非网关另有说明，值本身不要带 <code>/v1</code>。</td></tr>
<tr><td><code>ANTHROPIC_AUTH_TOKEN</code></td><td>用于 <code>Authorization</code> 请求头的值；Claude Code 会自动加上 <code>Bearer </code> 前缀。</td></tr>
<tr><td><code>ANTHROPIC_API_KEY</code></td><td>以 <code>X-Api-Key</code> 发送。设置后会替代 Claude 订阅（<code>-p</code> 模式始终如此；交互模式需你同意一次）。要改回订阅，执行 <code>unset ANTHROPIC_API_KEY</code>。</td></tr>
<tr><td><code>ANTHROPIC_MODEL</code></td><td>启动时使用的模型设置名。<code>--model</code> 和 <code>/model</code> 会覆盖它。文档写明：这个变量优先于 settings 里的 <code>model</code> 项，只有变量未设置时才用 settings。</td></tr>
<tr><td><code>ANTHROPIC_CUSTOM_MODEL_OPTION</code></td><td>在 <code>/model</code> 列表里增加一条自定义模型（另有名称、说明、能力等相关变量）。适合网关专用的 ID。</td></tr>
<tr><td><code>API_TIMEOUT_MS</code></td><td>每次尝试等待响应头的毫秒数（默认 600000）。不限制响应头到达之后流还能跑多久。设为 <code>0</code> 可取消这项限制（v2.1.305+）。</td></tr>
<tr><td><code>API_FORCE_IDLE_TIMEOUT</code></td><td>覆盖流式响应 5 分钟的响应体空闲中止。<code>0</code> 关闭（网关分块间隔较长时有用）；<code>1</code> 对所有提供方都保持开启。</td></tr>
<tr><td><code>CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS</code></td><td>字节级流式空闲看门狗，范围 10 秒到 30 分钟（v2.1.210+）。文档中事件级对应项是 <code>CLAUDE_STREAM_IDLE_TIMEOUT_MS</code>。</td></tr>
<tr><td><code>CLAUDE_CODE_MAX_RETRIES</code></td><td>失败请求的重试次数（默认 10；较新版本还提到 <code>CLAUDE_CODE_RETRY_WATCHDOG</code>）。</td></tr>
<tr><td><code>CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS</code></td><td>设为 <code>1</code> 可去掉预发布的 <code>anthropic-beta</code> 请求头及对应字段。网关报 "Unexpected value(s)" 或 "Extra inputs are not permitted" 时可以试试。</td></tr>
<tr><td><code>CLAUDE_CODE_DISABLE_NONSTREAMING_FALLBACK</code></td><td>设为 <code>1</code> 可关闭流式中途失败后的非流式回退（经代理时有时能避免工具被执行两次）。</td></tr>
<tr><td><code>HTTPS_PROXY</code> / <code>https_proxy</code></td><td>文档确认 Claude Code 会读取（见 <code>CLAUDE_CODE_DISABLE_PROXY_SCHEME_REPAIR</code>，它会处理裸 <code>host:port</code>）。建议写成完整 URL，例如 <code>http://proxy.example.com:8080</code>。</td></tr>
</tbody></table>
<p>面向云厂商的相关变量（不是普通的第三方 OpenAI 风格中转）包括 <code>ANTHROPIC_BEDROCK_BASE_URL</code>、<code>ANTHROPIC_VERTEX_BASE_URL</code>、<code>ANTHROPIC_FOUNDRY_BASE_URL</code>，以及 <code>CLAUDE_CODE_USE_BEDROCK</code> / Vertex / Foundry 等开关。请直接看文档，不要和 <code>ANTHROPIC_BASE_URL</code> 混用。</p>

<h2>Codex CLI</h2>
<p>文档：<a href="{CODEX_ADV}">高级配置</a>和 <a href="{CODEX_REF}">配置参考</a>（2026-12-05 核对）。用户级文件是 <code>~/.codex/config.toml</code>。项目里的 <code>.codex/config.toml</code> 只在受信任的项目中加载，而且按配置参考，覆盖不了 <code>model_provider</code>、<code>model_providers</code> 和 <code>openai_base_url</code>——自定义 provider 请写在用户级文件里。</p>
{pre(codex_snip)}
<table><thead><tr><th>配置项</th><th>文档说明</th></tr></thead><tbody>
<tr><td><code>model_provider</code></td><td>要使用的 provider id（须与某个 <code>[model_providers.&lt;id&gt;]</code> 或内置 id 对应）。</td></tr>
<tr><td><code>model</code></td><td>发给该 provider 的模型 id。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.name</code></td><td>显示名称。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.base_url</code></td><td>API 基址。Codex 会请求 <code>POST {{base_url}}/responses</code>。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.wire_api</code></td><td>协议。配置参考：当前只支持 <code>responses</code>，不写则用这个默认值。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.env_key</code></td><td>提供 API Key 的环境变量名。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.requires_openai_auth</code></td><td>该 provider 使用 OpenAI 认证（默认 false）。有些网关会把它和 <code>~/.codex/auth.json</code> 里的 <code>OPENAI_API_KEY</code> 一起用。不要和 <code>env_key</code> 或命令式 <code>auth</code> 混用。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.http_headers</code> / <code>env_http_headers</code></td><td>静态请求头，或在环境变量存在时写入的请求头。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.request_max_retries</code></td><td>HTTP 请求重试次数（默认 4）。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.stream_max_retries</code></td><td>SSE 中断后的重试次数（默认 5）。</td></tr>
<tr><td><code>model_providers.&lt;id&gt;.stream_idle_timeout_ms</code></td><td>SSE 空闲超时，单位毫秒（默认 300000）。</td></tr>
</tbody></table>
<p>保留的 provider id：<code>openai</code>、<code>ollama</code>、<code>lmstudio</code>、<code>amazon-bedrock</code>、<code>amazon-bedrock-runtime</code>、<code>gcp</code>。自定义网关请另起一个 id。</p>

<h2>Gemini CLI（以及 Antigravity CLI）</h2>
<p>Gemini CLI 的文档：<code>google-gemini/gemini-cli</code> 仓库中的 <a href="{GEMINI_CFG}">docs/reference/configuration.md</a>（2026-12-05 核对）。环境变量优先于 settings 文件，命令行参数又优先于环境变量。Gemini CLI 还会加载 <code>.env</code>（当前目录、向上查找，然后是 <code>~/.env</code>）。</p>
{pre(gemini_snip)}
<table><thead><tr><th>变量</th><th>文档说明</th></tr></thead><tbody>
<tr><td><code>GOOGLE_GEMINI_BASE_URL</code></td><td>在使用 <code>gemini-api-key</code> 认证时，覆盖 Gemini API 的默认基址。必须是合法 URL；除 <code>localhost</code>、<code>127.0.0.1</code>、<code>[::1]</code> 外必须使用 HTTPS。</td></tr>
<tr><td><code>GEMINI_API_KEY</code></td><td>Gemini API 的 Key。可写在 shell 或 <code>.env</code> 里。</td></tr>
<tr><td><code>GEMINI_MODEL</code></td><td>默认模型 id，会覆盖内置默认值。</td></tr>
<tr><td><code>GOOGLE_GENAI_API_VERSION</code></td><td>API 版本字符串（例如 <code>v1</code>），需要覆盖 SDK 默认版本时使用。</td></tr>
<tr><td><code>GOOGLE_VERTEX_BASE_URL</code></td><td>Vertex AI 请求的基址（仅 Vertex 认证）。HTTPS 规则与 <code>GOOGLE_GEMINI_BASE_URL</code> 相同。</td></tr>
<tr><td><code>GOOGLE_API_KEY</code></td><td>Google Cloud API Key，用于 Vertex AI express 模式——在自定义 Gemini API Key 端点上，不能代替 <code>GEMINI_API_KEY</code>。</td></tr>
</tbody></table>
<p>Gemini CLI 和 <code>@google/genai</code> 会自己拼接 <code>/v1beta</code>，Base URL 应停在这一段之前。若自己再写上 <code>/v1beta</code>，会变成 <code>/v1beta/v1beta/…</code> 并返回 404。Antigravity CLI（<code>agy</code>）同样使用 <code>GOOGLE_GEMINI_BASE_URL</code> + <code>GEMINI_API_KEY</code>；显示名称见 <a href="{BASE}/antigravity/">Antigravity 页面</a>（英文）。该页说明：<code>agy</code> 不加载 <code>.env</code>，也不读取 <code>GOOGLE_API_KEY</code>。</p>

<h2>OpenCode</h2>
<p>文档：<a href="{OPENCODE_DOCS}">opencode.ai/docs/providers</a>（2026-12-05 核对）。当前文档使用 <code>providers</code> 对象，并通过覆盖 <code>settings.baseURL</code> 把目录中的 provider 转到代理。<code>settings</code> 与所用 package 有关——只有该 package 支持的字段才会生效。</p>
{pre(opencode_snip)}
<table><thead><tr><th>配置项</th><th>文档说明</th></tr></thead><tbody>
<tr><td><code>providers.&lt;id&gt;.settings.baseURL</code></td><td>覆盖目录中某个 provider（anthropic、openai、google，或自定义 id）的端点。</td></tr>
<tr><td><code>providers.&lt;id&gt;.env</code></td><td>可提供凭证的环境变量名，按顺序尝试（自定义 provider）。</td></tr>
<tr><td><code>providers.&lt;id&gt;.package</code></td><td>运行时 package，例如 <code>@opencode/ai/providers/openai-compatible</code> 或 <code>@opencode/ai/providers/anthropic</code>。</td></tr>
<tr><td><code>providers.&lt;id&gt;.headers</code> / <code>body</code></td><td>额外 HTTP 请求头，或合并进每次请求体的 JSON 字段。</td></tr>
</tbody></table>
<p>较旧的 OpenCode 配置（以及一些第三方接入说明）使用 <code>provider</code> 对象和 <code>options.baseURL</code>。若你用的是当前 V2 版本，请按上面文档中的 <code>providers</code> / <code>settings.baseURL</code> 来写。QCode 的 <code>google</code> provider 必须在 <code>baseURL</code> 里带上 <code>/v1beta</code>（OpenCode 不会自动加）：<code>https://api.qcode.cc/gemini/v1beta</code>。详见 <a href="{BASE}/opencode/">OpenCode 页面</a>（英文）。</p>

<h2>QCode 示例（一把 Key，三条前缀）</h2>
<p>取值来自 <a href="{QCODE_ENDPOINTS}">docs.qcode.cc 端点说明</a>。需要就近接入时，把主机名换成 <code>asia.qcode.cc</code> 或 <code>us.qcode.cc</code>，路径保持不变。</p>
<table><thead><tr><th>客户端</th><th>配置项</th><th>填写值</th></tr></thead><tbody>
<tr><td>Claude Code</td><td><code>ANTHROPIC_BASE_URL</code></td><td><code>https://api.qcode.cc/api</code></td></tr>
<tr><td>Codex CLI</td><td><code>base_url</code></td><td><code>https://api.qcode.cc/openai</code></td></tr>
<tr><td>OpenAI SDK / Cursor / Cline OpenAI Compatible</td><td><code>base_url</code> / Base URL</td><td><code>https://api.qcode.cc/openai/v1</code></td></tr>
<tr><td>Gemini CLI、Antigravity CLI、<code>@google/genai</code></td><td><code>GOOGLE_GEMINI_BASE_URL</code></td><td><code>https://api.qcode.cc/gemini</code></td></tr>
<tr><td>OpenCode 的 <code>google</code> provider</td><td><code>settings.baseURL</code></td><td><code>https://api.qcode.cc/gemini/v1beta</code></td></tr>
</tbody></table>

<h2>相关页面</h2>
<p><a href="{BASE}/zh/troubleshooting/">排查报错</a> · <a href="{BASE}/zh/cursor-cline/">Cursor 和 Cline</a> · <a href="{BASE}/guides/zh/">配置速查表</a> · <a href="{BASE}/zh/">Base URL 指南</a> · <a href="{BASE}/env-vars/" hreflang="en">English</a></p>
'''
    en_page(
        "zh/env-vars/index.html",
        "Claude Code、Codex CLI、Gemini CLI 与 OpenCode 自定义端点的环境变量和配置项",
        "第三方 API 端点常用的环境变量和配置项对照：ANTHROPIC_BASE_URL、ANTHROPIC_AUTH_TOKEN、Codex config.toml 的 model_providers、GOOGLE_GEMINI_BASE_URL、OpenCode 的 settings.baseURL。条目均注明文档出处。",
        "自定义 API 端点的环境变量和配置项",
        inner,
        faq=faq,
        alternates=lang_alts(BASE, "env-vars"),
        lang="zh",
    )


def _cursor_cline(en_page, pre, BASE):
    curl_oa, curl_ant = snip.curl_oa, snip.curl_ant
    howto = howto_page(
        "用一把第三方 API Key 接入 Cursor 或 Cline",
        "在编辑器里选 Anthropic 或 OpenAI 兼容提供方，粘贴 Key，填上对应的 Base URL，再添加该端点实际提供的模型 ID。编辑器自测失败时，用 curl 复测同一路径。",
        [
            ("先分清模型要走哪条协议",
             "在不少中转（包括 QCode）上，Claude 模型走 Anthropic Messages 路径；GPT 和多数国产模型走 OpenAI 兼容路径。除非网关写明支持，不要把 claude-* 发到 /chat/completions。"),
            ("Cursor 里一次只开一个 Override",
             "打开 Cursor Settings → Models：用 Claude 时填写 Anthropic API Key 和 Override Anthropic Base URL，并关掉 OpenAI 的 Override；用 GPT 或国产模型时走 OpenAI API Key 和 Override OpenAI Base URL。"),
            ("配置 Cline 的 API Provider",
             "Cline Settings → API Configuration：Claude 选 Anthropic 并启用 Use custom base URL；GPT 和国产模型选 OpenAI Compatible（Base URL、API Key、Model ID）。字段说明见 Cline 的 OpenAI Compatible 文档。"),
            ("填写准确的模型 ID 并测试",
             "使用端点列表里的 ID。若编辑器的 Verify 失败，用 curl 打同一路径；curl 能返回 JSON 的 200/401，说明问题在编辑器配置，不在 Key。"),
        ],
        url=f"{BASE}/zh/cursor-cline/",
    )
    faq = faq_page([
        ("Cursor 的 OpenAI 和 Anthropic Base URL Override 能同时打开吗？",
         "按 QCode 的 Cursor 指南在 Cursor 3.31.15 上的核对（2026-12-04）：两个一起开，可能会把 Claude 请求发到 OpenAI 端点，出现 422 或 model_not_available_on_endpoint。一次只开一个：Claude 走 Anthropic，GPT 和国产模型走 OpenAI。"),
        ("为什么设置了自定义 Key，Cursor Tab 还是没变化？",
         "OpenAI 帮助中心关于在 Cursor 中使用 OpenAI 模型的说明写明：自带 Key 适用于本地 Chat 和 Agent，不适用于 Cursor Tab、Auto、Cloud / Background Agents、Automations、Cursor CLI，以及 Cursor 的 API 和 SDK。Tab 会继续使用 Cursor 提供的模型。"),
        ("Cline 里调用 Claude 应该选哪个 Provider？",
         "选 Anthropic，并填写自定义 Base URL。Cline 文档中的 OpenAI Compatible（Base URL、API Key、Model ID）用于 OpenAI 兼容端点。如果网关的 Claude 只走 Anthropic 路径，把 claude-* 填到 OpenAI Compatible 会失败。"),
        ("Cline 的 OpenAI Compatible 只填了主机、没写 /v1，为什么 404？",
         "Cline 的 OpenAI Compatible 文档要求填写提供方自己的端点，而不是 https://api.openai.com/v1。从 Cline v4.1.25 起，OpenAI Compatible 会原样使用你填写的 Base URL，不再自动补 /v1。对接 QCode 时必须写成 https://api.qcode.cc/openai/v1。"),
    ])
    inner = f'''
<p>只要把对应的 OpenAI 兼容或 Anthropic Base URL 填对，同一把第三方 Key 可以同时用在 Cursor 和 VS Code 里的 Cline 扩展上。本页是精简版步骤，以及最容易导致 404、401 和 <code>model_not_available_on_endpoint</code> 的填法。</p>
<p>依据：<a href="{CLINE_DOCS}">Cline 的 OpenAI Compatible 说明</a>、<a href="{OPENAI_CURSOR}">OpenAI 帮助中心：在 Cursor 中使用 OpenAI 模型</a>（自带 Key 的适用范围）。QCode 示例以及 Cursor 3.31.15 的字段名称，核对于 <a href="{QCODE_CURSOR}">QCode 的 Cursor 指南</a>和 <a href="{QCODE_CLINE}">Cline 指南</a>（2026-12-04）。Cursor 的界面文案可能会变，请以 <code>Cursor Settings → Models</code> 和 Cursor 自己的说明为准。我是 qcode.cc 的运营者，qcode.cc 是独立 API 服务。配置片段与<a href="{BASE}/cursor-cline/" hreflang="en">英文版</a>完全相同。</p>

<h2>该填哪条 Base URL</h2>
<p>编辑器会自己拼接 API 路径。只填前缀，不要末尾斜杠，也不要自己加上 <code>/chat/completions</code> 或 <code>/v1/messages</code>。</p>
<table><thead><tr><th>你要调用的模型</th><th>一般填法</th><th>QCode 示例</th></tr></thead><tbody>
<tr><td>Claude 模型（Anthropic Messages）</td><td>Anthropic Base URL —— 客户端会拼接 <code>/v1/messages</code></td><td><code>https://api.qcode.cc/api</code></td></tr>
<tr><td>GPT 和多数国产模型（OpenAI Chat Completions）</td><td>OpenAI 兼容 Base URL —— 客户端会拼接 <code>/chat/completions</code> 或 <code>/models</code></td><td><code>https://api.qcode.cc/openai/v1</code></td></tr>
</tbody></table>
<p>在 QCode 上，Claude ID 不能走 OpenAI 路径，GPT ID 也不能走 Anthropic 路径。用错了会返回 <code>model_not_available_on_endpoint</code>，这是协议不匹配，不是 Key 坏了。在线型号：<a href="{MODELS}">qcode.cc/en/models</a>。其他网关请以对方文档为准。</p>
{pre(curl_oa)}
{pre(curl_ant)}

<h2>Cursor</h2>
<p>打开 <code>Cursor Settings → Models</code>（不少版本可用 <code>Ctrl+,</code> / <code>Cmd+,</code>，或 <code>Ctrl/Cmd+Shift+J</code>）。一般能看到 OpenAI 和 Anthropic 两套 API Key，各自带一个 “Override … Base URL” 开关。</p>
<ol>
<li>先登录 Cursor 账号。较新的版本会在进入 Models 设置前要求登录；这是 Cursor 账号本身的要求，第三方 Key 替代不了这一步。</li>
<li><strong>调用 Claude：</strong>把 Key 填在 Anthropic API 下，打开 <code>Override Anthropic Base URL</code>，填入 Anthropic 前缀（QCode：<code>https://api.qcode.cc/api</code>）。保持 <code>Override OpenAI Base URL</code> 关闭且为空。如列表里没有，用 <code>+ Add model</code> 添加 Claude 模型 id（例如 <code>claude-sonnet-5-5</code> 或 <code>claude-opus-5-5</code>）并勾选启用；若该版本仍有 Verify 按钮，先点一次。</li>
<li><strong>调用 GPT 或国产模型：</strong>把同一把 Key 填在 OpenAI API 下，打开 <code>Override OpenAI Base URL</code>，填入 OpenAI 兼容前缀（QCode：<code>https://api.qcode.cc/openai/v1</code>）。添加准确的模型 id（例如 <code>gpt-6.2-sol</code> 或 <code>glm-5.3</code>）。</li>
<li>调用 Claude 时，不要两个 Override 一起开。在 Cursor 3.31.15 上，这样可能把 Claude 请求发到 OpenAI 端点，出现 422 或 <code>model_not_available_on_endpoint</code>。换模型家族时再切换 Override。</li>
</ol>
<p>需要心里有数的限制（来自 <a href="{OPENAI_CURSOR}">OpenAI 的 Cursor 帮助文章</a>及其中对自带 Key 行为的说明）：</p>
<ul>
<li>自带 Key 适用于本地 Chat 和 Agent。<em>不适用于</em> Cursor Tab、Auto、Cloud 或 Background Agents、Automations、Cursor CLI，以及 Cursor 的 API 和 SDK。填了 Base URL 之后，Tab 不会改走你的网关——这是设计如此。</li>
<li>请求仍会经过 Cursor 后端做提示词组装；自定义 Key 并不等于编辑器直连网关。若需要客户端直接访问网关，可用 Claude Code、Codex CLI、Cline 等本地工具。</li>
<li>在 Cursor Teams / Enterprise 方案上，第三方模型请求除网关费用外，可能仍按 Cursor 的 token 费率计费。请查看 Cursor 当前方案说明。</li>
<li>若 Verify 失败，但上面的 curl 能返回 JSON，检查是否多了末尾斜杠、OpenAI 路径是否漏了 <code>/v1</code>，以及模型 id 是否属于当前协议。</li>
</ul>
<p>QCode 的分步截图：<a href="{QCODE_CURSOR}">docs.qcode.cc 的 Cursor 指南</a>。</p>

<h2>Cline（VS Code 扩展）</h2>
<p>OpenAI 兼容提供方的配置见 <a href="{CLINE_DOCS}">Cline 的 OpenAI Compatible 文档</a>：打开 Cline 设置（齿轮），将 <strong>API Provider</strong> 设为 <strong>OpenAI Compatible</strong>，再填写 <strong>Base URL</strong>、<strong>API Key</strong> 和 <strong>Model ID</strong>。Base URL 是提供方自己的端点，不是 <code>https://api.openai.com/v1</code>。</p>
<p>调用 Claude 时，改选 Cline 的 <strong>Anthropic</strong> 提供方，打开 <strong>Use custom base URL</strong>，填入 Anthropic 前缀。</p>
<table><thead><tr><th>目标</th><th>API Provider</th><th>QCode 的 Base URL</th><th>模型 ID 示例</th></tr></thead><tbody>
<tr><td>Claude</td><td>Anthropic，并启用 “Use custom base URL”</td><td><code>https://api.qcode.cc/api</code></td><td><code>claude-opus-5-5</code>、<code>claude-sonnet-5-5</code></td></tr>
<tr><td>GPT 或国产模型</td><td>OpenAI Compatible</td><td><code>https://api.qcode.cc/openai/v1</code></td><td><code>gpt-6.2-sol</code>、<code>glm-5.3</code></td></tr>
</tbody></table>
<ul>
<li><strong>OpenAI Compatible 的地址要带上 <code>/v1</code>。</strong>从 Cline v4.1.25 起，OpenAI Compatible 会原样使用你填写的 Base URL，不再自动补 <code>/v1</code>。对接 QCode 时漏写会返回 HTTP 404。（「客户端总会自己加 /v1」这个习惯在这里不成立。）</li>
<li>Anthropic 的自定义 Base URL 不要带 <code>/v1</code> 或 <code>/v1/messages</code>。Cline 会再拼 <code>/v1/messages</code>；路径重复时会报 <code>Invalid URL (POST /v1/v1/messages)</code>。</li>
<li>OpenAI Compatible 模式下，模型列表可能是空的——手动输入 id 即可。Anthropic 模式下尽量从列表里选，以免和扩展预期的名称不一致。</li>
<li>Cline 4.1.27 的 Anthropic 流式解析不接受 <code>web_search_tool_result</code> 块。如果出现红色 “Type validation failed” 并提到这个类型，到 Feature Settings → AGENT 关闭 <strong>Web Search</strong>，再重新加载窗口。这和 Key、Base URL 无关。</li>
<li>Cline 桌面版思路相同（选择提供方 + 自定义 Base URL），但界面不同；本页描述的是 VS Code 扩展。当前 Cline 已从内置 Google Gemini 提供方界面去掉自定义 Base URL，所以这里不介绍在 Cline 里原生接入 Gemini 的方法。</li>
</ul>
<p>QCode 的截图步骤：<a href="{QCODE_CLINE}">docs.qcode.cc 的 Cline 指南</a>。</p>

<h2>Cursor 和 Claude Code 一起用</h2>
<p>Cursor 的 Chat / Composer 走上面的 Models 设置。集成终端里的 <code>claude</code> CLI 则走 <code>ANTHROPIC_BASE_URL</code> 和 <code>ANTHROPIC_AUTH_TOKEN</code>（或 <code>~/.claude/settings.json</code> 的 <code>env</code>）。两套配置互不影响，可以共用一把 Key。参见 <a href="{BASE}/zh/env-vars/">环境变量说明</a>和 <a href="{BASE}/zh/troubleshooting/">排查报错</a>。</p>

<h2>相关页面</h2>
<p><a href="{BASE}/zh/troubleshooting/">排查报错</a> · <a href="{BASE}/zh/env-vars/">环境变量</a> · <a href="{BASE}/guides/zh/">配置速查表</a> · <a href="{BASE}/zh/compare/">如何评估中转</a> · <a href="{BASE}/cursor-cline/" hreflang="en">English</a></p>
'''
    en_page(
        "zh/cursor-cline/index.html",
        "一把 API Key 接入 Cursor 和 Cline（OpenAI 兼容与 Anthropic Base URL）",
        "把 Cursor 和 VS Code 里的 Cline 扩展指到第三方 API：在 Cursor Settings → Models 中设置 Override OpenAI / Anthropic Base URL，在 Cline 中选择 Anthropic 或 OpenAI Compatible。包括路径规则、模型 ID，以及 Cursor Tab 等不适用范围。",
        "一把 API Key 接入 Cursor 和 Cline",
        inner,
        faq=faq,
        howto=howto,
        alternates=lang_alts(BASE, "cursor-cline"),
        lang="zh",
    )


def _compare(en_page, pre, BASE):
    bench = snip.bench
    howto = howto_page(
        "在依赖一家 LLM API 中转之前先做评估",
        "自己测量首 token 时间，确认所需协议路径是否通，阅读计费规则，并把模型 id 回显只当作参考信号，而不是证明。",
        [
            ("从你实际使用的网络测延迟",
             "用同一条很短的流式提示，对候选端点重复多次。汇报首 token 时间的中位数和 p90，以及错误率，并注明城市和网络。地理距离往往才是数字的主要来源。"),
            ("把你用得到的协议都测一遍",
             "Claude Code 需要 Anthropic Messages，Codex CLI 需要 OpenAI Responses API，多数 IDE 插件需要 Chat Completions，Gemini 客户端需要 Gemini 原生路径。一条路径返回 200，不能说明其他路径也可用。"),
            ("看计费信息怎么公开",
             "寻找公开的分模型价格、相对原厂价的服务倍率（如有），以及可以对着单条请求核对的用量记录。能复现的数字，比广告词更有用。"),
            ("把保真度检查当信号，不当证明",
             "响应里的 model 字段一致、提示缓存用量字段正常，只说明与真实上游模型相符，并不能证明。与其只发一张图，不如公开原始 JSON。"),
        ],
        url=f"{BASE}/zh/compare/",
    )
    faq = faq_page([
        ("对新的中转，应该先测什么？",
         "在你真实会用的网络上，针对工具实际使用的协议，测量首 token 时间（中位数和 p90）以及错误率。错误率高达五分之一的「很快」并不算快。llm-relay-bench 是其中一种测法。"),
        ("响应里的模型名称正确，能证明模型是真的吗？",
         "不能。就连 llm-relay-bench 也只把匹配的 model 字段和提示缓存用量当作信号，而不是证明。声称一次测试就能证明「正品」的说法，都过了头。"),
        ("为什么要自己跑测试，而不是看别人的排行？",
         "延迟很大程度上取决于地理位置和最后一公里网络。另一个城市或服务商实验室里的数字，不会等于你这边的结果。llm-relay-bench 的方法就是为了让人能自己重跑，并把 JSON 公开。"),
    ])
    inner = f'''
<p>每家 API 中转都会说自己又快又稳。真正有用的问题是：你能不能在自己常用的协议上亲自测一遍，以及计费信息是否公开到可以核对。本页讲的是方法，不是排行，也不会点名或贬低其他服务商。</p>
<p>我是 qcode.cc 的运营者，qcode.cc 是独立 API 服务。这里链接的开源工具，就是为了让大家能从自己的网络检测中转——也包括我们自己。这些工具没有内置任何服务商名单。配置与命令片段与<a href="{BASE}/compare/" hreflang="en">英文版</a>完全相同。</p>

<h2>1. 延迟，从你所在的网络测</h2>
<p>编程工具真正感受到的，是短流式请求的首 token 时间（TTFT）。请自己测：</p>
<ul>
<li>各处使用同一条很短的提示和很小的 <code>max_tokens</code>，并打开流式。</li>
<li>每次请求带上不同的 nonce，避免响应缓存把中转「测得更快」。</li>
<li>汇报<strong>中位数和 p90</strong>，不要只报最好的一次，并把<strong>错误率</strong>和延迟放在一起看。</li>
<li>注明城市、运营商，以及有线还是 Wi-Fi。换一个大陆，就是另一次测试。</li>
</ul>
<p><a href="{BENCH}">llm-relay-bench</a> 是一个单文件、只用标准库的 Python 探测工具，覆盖 Anthropic Messages、OpenAI Chat Completions，以及 OpenAI Responses（也就是 Codex CLI 在 <code>wire_api = "responses"</code> 时使用的接口）。若只想先确认「路径对不对」，可用 <a href="{CHECK}">llm-endpoint-check</a>。</p>
{pre(bench)}

<h2>2. 协议是否齐全</h2>
<p>中转完全可能一条路径正常、另一条没有。把你的工具用得到的都测一遍：</p>
<table><thead><tr><th>工具类型</th><th>应探测的协议</th></tr></thead><tbody>
<tr><td>Claude Code、Cline 的 Anthropic、多数 Claude 客户端</td><td>Anthropic Messages <code>POST /v1/messages</code></td></tr>
<tr><td>Codex CLI</td><td>OpenAI Responses <code>POST /responses</code>（按当前 Codex 文档，仅 <code>wire_api = "responses"</code>）</td></tr>
<tr><td>OpenAI SDK、Cursor 的 OpenAI Override、Cline 的 OpenAI Compatible</td><td>Chat Completions <code>POST /chat/completions</code>，通常还有 <code>GET /models</code></td></tr>
<tr><td>Gemini CLI、Antigravity CLI、OpenCode 的 <code>google</code></td><td>Gemini 原生路径（常见为 <code>/v1beta/models/…</code>）</td></tr>
</tbody></table>
<p>也要看失败时的形态：路径不对时，应返回 JSON 的 404，而不是 HTTP 200 的 HTML 介绍页。跳转（<code>http</code> → <code>https</code>、末尾斜杠）也很重要，因为不少客户端会丢掉 POST 请求体。参见 <a href="{BASE}/zh/troubleshooting/">排查报错</a>。</p>

<h2>3. 模型 ID 和所谓「真伪」</h2>
<p>这是两个常被混在一起的问题：</p>
<ul>
<li><strong>这个 id 在这条路径上有没有提供？</strong>这是目录问题。<code>GET /models</code>（或服务商的模型页）没有列出该 id，或请求返回 <code>model not found</code> / <code>model_not_available_on_endpoint</code>，说明协议用错或 ID 写错。有些中转（包括 QCode）的 Claude ID 只走 Anthropic 路径。</li>
<li><strong>这个 id 背后的模型，是不是名字所说的那个？</strong>响应里一致的 <code>model</code> 字段、可用的提示缓存用量字段、自洽的 token 统计，都只是<em>信号</em>，不是证明。llm-relay-bench 的说明写得很清楚：保真度结果不能证明上游模型为真，一次测试就宣称「验明正身」，都过了头。</li>
</ul>
<p>若你要公开比较结果，请附上原始 JSON，并说明自己是否为被测中转工作。</p>

<h2>4. 计费是否透明</h2>
<p>更值得选择的，是账单可以对得上的服务商：</p>
<ul>
<li>公开的分模型输入 / 输出 / 缓存单价；若使用倍率，应写明相对原厂价的服务倍率。</li>
<li>用量记录或账单明细可以对到单次请求（模型、token、缓存写入和读取）。</li>
<li>规则清楚：每日额度还是一次买断、月末如何处理、并发多少、如何升级。</li>
<li>提示缓存的用量要把写入和读取算进去，不能只看 <code>input_tokens</code>。在 Anthropic 风格的缓存里，<code>input_tokens</code> 常常只是未命中的部分；忽略缓存字段的自检，会把如实记账的服务商误判为异常。llm-relay-bench 因此会把缓存字段加总。</li>
</ul>
<p>我所运营服务的公开数字：QCode 公布分模型价格，并且 Anthropic Claude、OpenAI / Codex、Google Gemini 的服务倍率为 <strong>×1.0</strong>（原厂价 × 服务倍率，2026-12-05 在 <a href="{MODELS}">qcode.cc/en/models</a> 核对）。套餐和流量包价格见 <a href="{PRICING}">qcode.cc/en/pricing</a>（Starter 标为每月 $9.00，每天 $5 额度；小型按量包标为 $4 含 $30 额度）。这些数字会变动，请以线上页面为准。这里不是在和其他服务商做对比。</p>

<h2>5. 本页不会做的事</h2>
<p>本页不会给其他服务商做排行，不会把来源不明的跑分当成事实，也不会把任何中转说成 Anthropic、OpenAI 或 Google 的产品、渠道或从属关系。选定端点之后，需要客户端配置时可使用 <a href="{BASE}/guides/zh/">速查表</a>、<a href="{BASE}/zh/env-vars/">环境变量说明</a>，或 <a href="https://ethan-cur.github.io/claude-code-config-generator/">配置生成器</a>。</p>
'''
    en_page(
        "zh/compare/index.html",
        "如何评估 LLM API 中转：延迟、协议和计费透明度",
        "不绑定任何服务商的评估方法：用 llm-relay-bench 测量首 token 时间，确认 Claude / Codex / OpenAI / Gemini 协议是否齐全，并阅读公开价格。不做竞品排行。",
        "如何评估 LLM API 中转",
        inner,
        faq=faq,
        howto=howto,
        alternates=lang_alts(BASE, "compare"),
        lang="zh",
    )
