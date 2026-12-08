# Claude Code & Codex CLI with a custom Base URL

**Read it: https://ethan-cur.github.io/claude-code-custom-base-url/**
Languages: [English](https://ethan-cur.github.io/claude-code-custom-base-url/) · [中文](https://ethan-cur.github.io/claude-code-custom-base-url/zh/) · [Русский](https://ethan-cur.github.io/claude-code-custom-base-url/ru/) · [Português](https://ethan-cur.github.io/claude-code-custom-base-url/pt/) · [한국어](https://ethan-cur.github.io/claude-code-custom-base-url/ko/)

A short, vendor-neutral guide to pointing **Claude Code** (`ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `~/.claude/settings.json`) and **Codex CLI** (`~/.codex/config.toml`, `[model_providers]`, `wire_api = "responses"`) at an API relay, LLM gateway, corporate proxy or self-hosted router, with a troubleshooting table for the errors people actually hit:

- `404` from a wrong prefix, or `/v1/v1/` from a doubled `/v1`
- `401` / `invalid x-api-key` from `Bearer` vs `X-Api-Key`
- HTTP 200 with an HTML page instead of JSON
- redirects that drop the POST body
- `model not found` / model not available on this endpoint
- Codex `wire_api` errors on Chat-Completions-only gateways
- Claude Code still using the subscription because the Base URL wasn't picked up

Every config key is checked against the official [Claude Code env var docs](https://code.claude.com/docs/en/env-vars) and [Codex config docs](https://developers.openai.com/codex/config-advanced).

Sources are in [`src/`](src/) (one Markdown file per language). `python3 src/make_site.py` regenerates the HTML pages (uses the `gh` CLI's GitHub Markdown API). Fixes and new translations are welcome as PRs.

## More guides (2026-12)

- Setup cheat sheet for Claude Code, Codex CLI, Antigravity CLI and OpenCode on one key, in 11 languages: [English](https://ethan-cur.github.io/claude-code-custom-base-url/guides/) · [中文](https://ethan-cur.github.io/claude-code-custom-base-url/guides/zh/) · [Türkçe](https://ethan-cur.github.io/claude-code-custom-base-url/guides/tr/) · [Tiếng Việt](https://ethan-cur.github.io/claude-code-custom-base-url/guides/vi/) · [日本語](https://ethan-cur.github.io/claude-code-custom-base-url/guides/ja/) · [Deutsch](https://ethan-cur.github.io/claude-code-custom-base-url/guides/de/) · [Español](https://ethan-cur.github.io/claude-code-custom-base-url/guides/es/) · [Indonesia](https://ethan-cur.github.io/claude-code-custom-base-url/guides/id/) · [Русский](https://ethan-cur.github.io/claude-code-custom-base-url/guides/ru/) · [Português](https://ethan-cur.github.io/claude-code-custom-base-url/guides/pt/) · [한국어](https://ethan-cur.github.io/claude-code-custom-base-url/guides/ko/)
- Community: [GitHub Discussions](https://github.com/ethan-cur/claude-code-custom-base-url/discussions) with a short cheat sheet per language ([EN](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/1) · [ZH](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/2) · [TR](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/3) · [VI](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/4) · [JA](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/5) · [DE](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/6) · [ES](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/7) · [ID](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/8) · [RU](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/9) · [PT](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/10) · [KO](https://github.com/ethan-cur/claude-code-custom-base-url/discussions/11)). Full TR / VI / PT / JA tutorials as gists: [TR](https://gist.github.com/ethan-cur/2e4ca025db09fe357ef00331e61e4b98) · [VI](https://gist.github.com/ethan-cur/e30986b4a12203a404cda0e2fa39a795) · [PT](https://gist.github.com/ethan-cur/4f43335f45de16679676bb4bb0ba6639) · [JA](https://gist.github.com/ethan-cur/ea8e85a184eb115386c9a0e52cc21b7a).
- [Troubleshooting](https://ethan-cur.github.io/claude-code-custom-base-url/troubleshooting/): 401 vs `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_API_KEY`, 404 and `/v1/v1/`, model not found, Codex `config.toml` `wire_api = "responses"`, streaming timeouts and `HTTPS_PROXY`.
- [Environment variables](https://ethan-cur.github.io/claude-code-custom-base-url/env-vars/): reference table for Claude Code, Codex CLI, Gemini CLI and OpenCode, cited from official docs.
- [Cursor and Cline](https://ethan-cur.github.io/claude-code-custom-base-url/cursor-cline/): one key in Cursor (Override OpenAI / Anthropic Base URL) and in Cline (Anthropic or OpenAI Compatible).
- [How to evaluate a relay](https://ethan-cur.github.io/claude-code-custom-base-url/compare/): measure latency and protocol coverage with [llm-relay-bench](https://github.com/ethan-cur/llm-relay-bench); billing transparency; no competitor ranking.
- Simplified Chinese versions of the four pages above: [排查报错](https://ethan-cur.github.io/claude-code-custom-base-url/zh/troubleshooting/) · [环境变量](https://ethan-cur.github.io/claude-code-custom-base-url/zh/env-vars/) · [Cursor 和 Cline](https://ethan-cur.github.io/claude-code-custom-base-url/zh/cursor-cline/) · [如何评估中转](https://ethan-cur.github.io/claude-code-custom-base-url/zh/compare/).
- [New models on QCode (2026-12)](https://ethan-cur.github.io/claude-code-custom-base-url/models/): GPT-6.2 Sol / Astra, GPT-6.1 Terra, Gemini 4 Neon and GPT Image 2.6 with listed prices and the Base URL each one needs (live list: [qcode.cc/models](https://qcode.cc/models)).
- [Antigravity CLI (agy)](https://ethan-cur.github.io/claude-code-custom-base-url/antigravity/): `GOOGLE_GEMINI_BASE_URL`, `settings.json` and the 404 fix.
- [OpenCode](https://ethan-cur.github.io/claude-code-custom-base-url/opencode/): anthropic / openai / google provider Base URLs and the `/v1beta` rule.
- [Codex CLI](https://ethan-cur.github.io/claude-code-custom-base-url/codex/): custom provider `config.toml`, Responses API, auth.
- [Team plan](https://ethan-cur.github.io/claude-code-custom-base-url/team/) and [partner FAQ](https://ethan-cur.github.io/claude-code-custom-base-url/partner-faq/): multi-seat and white-label explained.
- Sources: `src/make_guides.py`, `src/topic_pages.py`, `src/topic_pages_zh.py` and `src/guides_data.py` regenerate these pages and `sitemap.xml`. Translations are AI-assisted; English is the reference.

## Related tools

- [Gemini setup guide](https://ethan-cur.github.io/claude-code-custom-base-url/gemini/): Antigravity CLI (`agy`), Gemini CLI, `@google/genai`, and OpenCode's `google` provider — including when `/v1beta` belongs on the Base URL.
- [Partner / white-label overview](https://ethan-cur.github.io/claude-code-custom-base-url/reseller/): QCode reseller program (wholesale tiers, storefront, `rsk_` API; live site [reseller.qcode.cc](https://reseller.qcode.cc)). I run qcode.cc.
- [claude-code-config-generator](https://ethan-cur.github.io/claude-code-config-generator/): generate the env vars, `settings.json` or `config.toml` for your endpoint in the browser.
- [llm-endpoint-check](https://github.com/ethan-cur/llm-endpoint-check): zero-dependency CLI that tests `/models`, `/chat/completions`, `/responses` and `/v1/messages` with latency.

## Disclosure

Maintained by the team that operates [qcode.cc](https://qcode.cc), an API relay for Claude Code and Codex CLI. Section 7 of the guide uses qcode.cc as a worked example; everything else applies to any endpoint. Contact: hi@qcode.cc

## License

MIT
