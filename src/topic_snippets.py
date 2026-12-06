"""Shared config snippets for topic pages (EN/ZH must stay identical)."""

curl = '# Replace the host with your gateway. A useful result is JSON (401/400/200), not HTML.\nKEY="YOUR_API_KEY"\n\n# Anthropic path (what Claude Code calls). Base URL should NOT include /v1.\ncurl -sS -D- -o /tmp/cc-body -X POST "$ANTHROPIC_BASE_URL/v1/messages" \\\n  -H "Authorization: Bearer $KEY" -H "anthropic-version: 2023-06-01" \\\n  -H "content-type: application/json" \\\n  -d \'{"model":"MODEL_ID","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}\'\nhead -n 20 /tmp/cc-body\n\n# OpenAI Chat Completions (SDKs, Cursor, Cline OpenAI-compatible). Base URL usually includes /v1.\ncurl -sS "$OPENAI_BASE_URL/models" -H "Authorization: Bearer $KEY"\n\n# Codex CLI Responses API. Codex posts to {base_url}/responses.\ncurl -sS -o /dev/null -w \'%{http_code} %{content_type}\\n\' -X POST "$CODEX_BASE_URL/responses" \\\n  -H "Authorization: Bearer $KEY" -H "content-type: application/json" \\\n  -d \'{"model":"MODEL_ID","input":"ping"}\' '

claude_env = 'export ANTHROPIC_BASE_URL="https://gateway.example.com"   # no /v1, no trailing slash\nexport ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"               # Authorization: Bearer …\n# If the gateway wants X-Api-Key instead, unset AUTH_TOKEN and use:\n# export ANTHROPIC_API_KEY="YOUR_API_KEY"\n# optional:\n# export ANTHROPIC_MODEL="claude-opus-5-5"\n# export API_TIMEOUT_MS="1200000"'

claude_settings = '{\n  "env": {\n    "ANTHROPIC_BASE_URL": "https://gateway.example.com",\n    "ANTHROPIC_AUTH_TOKEN": "YOUR_API_KEY",\n    "API_TIMEOUT_MS": "1200000"\n  }\n}'

codex_toml = '# ~/.codex/config.toml  (user-level — not a project .codex/config.toml)\nmodel_provider = "mygateway"\nmodel = "MODEL_ID"\n\n[model_providers.mygateway]\nname = "mygateway"\nbase_url = "https://gateway.example.com/v1"\nwire_api = "responses"\nenv_key = "MYGATEWAY_API_KEY"\nrequest_max_retries = 4\nstream_max_retries = 5\nstream_idle_timeout_ms = 300000'

qcode_claude = 'export ANTHROPIC_BASE_URL="https://api.qcode.cc/api"\nexport ANTHROPIC_AUTH_TOKEN="cr_your_key"'

qcode_codex = '# ~/.codex/config.toml\nmodel_provider = "qcode"\nmodel = "gpt-6.2-sol"\n\n[model_providers.qcode]\nname = "qcode"\nbase_url = "https://api.qcode.cc/openai"\nwire_api = "responses"\nrequires_openai_auth = true\n\n# ~/.codex/auth.json\n# { "OPENAI_API_KEY": "cr_your_key" }'

timeout_env = '# Claude Code — official names from the env-vars docs\nexport API_TIMEOUT_MS="1200000"            # time to receive response headers (default 600000)\nexport API_FORCE_IDLE_TIMEOUT="0"          # turn off the 5-minute body-idle abort on a slow stream\n# optional finer control (byte-level watchdog, 10s–30min, Claude Code v2.1.210+)\n# export CLAUDE_BYTE_STREAM_IDLE_TIMEOUT_MS="600000"\n\n# Codex CLI — official [model_providers] keys\n# stream_idle_timeout_ms = 600000\n# stream_max_retries = 8\n# request_max_retries = 6'

claude_snip = '# shell (this session)\nexport ANTHROPIC_BASE_URL="https://gateway.example.com"\nexport ANTHROPIC_AUTH_TOKEN="YOUR_API_KEY"\n\n# or ~/.claude/settings.json — applied however claude is launched\n{\n  "env": {\n    "ANTHROPIC_BASE_URL": "https://gateway.example.com",\n    "ANTHROPIC_AUTH_TOKEN": "YOUR_API_KEY"\n  }\n}'

codex_snip = '# ~/.codex/config.toml\nmodel_provider = "mygateway"\nmodel = "MODEL_ID"\n\n[model_providers.mygateway]\nname = "mygateway"\nbase_url = "https://gateway.example.com/v1"\nwire_api = "responses"\nenv_key = "MYGATEWAY_API_KEY"'

gemini_snip = 'export GOOGLE_GEMINI_BASE_URL="https://gateway.example.com"\nexport GEMINI_API_KEY="YOUR_API_KEY"\n# HTTPS required except for localhost / 127.0.0.1 / [::1]'

opencode_snip = '{\n  "$schema": "https://opencode.ai/config.json",\n  "providers": {\n    "anthropic": {\n      "settings": { "baseURL": "https://gateway.example.com/anthropic" }\n    },\n    "openai": {\n      "settings": { "baseURL": "https://gateway.example.com/v1" }\n    },\n    "google": {\n      "settings": { "baseURL": "https://gateway.example.com/v1beta" }\n    }\n  }\n}'

curl_oa = '# Confirm the OpenAI-compatible path before pasting into the editor\ncurl -sS -H "Authorization: Bearer YOUR_API_KEY" \\\n  https://api.qcode.cc/openai/v1/models'

curl_ant = '# Confirm the Anthropic path\ncurl -sS -X POST https://api.qcode.cc/api/v1/messages \\\n  -H "Authorization: Bearer YOUR_API_KEY" \\\n  -H "anthropic-version: 2023-06-01" \\\n  -H "content-type: application/json" \\\n  -d \'{"model":"claude-sonnet-5-5","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}\' '

bench = 'curl -fsSLO https://raw.githubusercontent.com/ethan-cur/llm-relay-bench/main/relay_bench.py\nexport LLM_API_KEY="YOUR_API_KEY"   # read from the environment, never passed on the command line\n\n# Anthropic path (what Claude Code uses). Use a model id the endpoint actually serves.\npython3 relay_bench.py --anthropic https://gateway.example.com --anthropic-model MODEL_ID \\\n  --runs 10 --label "city, ISP, wired-or-wifi" --out result.json\n\n# OpenAI Chat Completions + Codex Responses\npython3 relay_bench.py --openai https://gateway.example.com/v1 --openai-model MODEL_ID \\\n  --responses https://gateway.example.com/v1 --responses-model MODEL_ID \\\n  --runs 10 --label "city, ISP, wired-or-wifi" --out result.json'
