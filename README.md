# ai-harness-config

Configuration for local AI coding harnesses (OpenCode and GitHub Copilot).

This repository stores the versioned config/templates used by:
- `opencode/` -> installed to `~/.config/opencode/` via `./install-opencode.sh`
- `copilot/` -> installed to `~/.copilot/` via `./install-copilot.sh`

## OpenCode config fragments

OpenCode config is composed from small JSONC fragments in `opencode/fragments/` and merged into a generated `opencode/build/opencode.jsonc` (gitignored).

Available fragments:
- `main` — base schema + default ask rules (`shell *`, `external_directory *`)
- `linux` — common read-only shell command allows
- `git` — git allow/ask rules
- `gradle` — Gradle wrapper permissions
- `godot` — Godot 4 CLI permissions
- `local-ai` — local Ollama model, provider context limits, and compaction settings

Build/install examples:

```bash
# Build + install a combined config
./install-opencode.sh main linux git gradle godot local-ai

# Build only (CLI order does not matter)
./opencode/merge-configs git local-ai main linux

# Install previously built opencode/build/opencode.jsonc
./install-opencode.sh
```

`merge-configs` requires `jq` (`sudo apt install jq` on Ubuntu/Debian). During install, the selected merged config is copied to `~/.config/opencode/opencode.jsonc` and `opencode/AGENTS.md` is copied alongside it.

Notes:
- Fragment CLI order does **not** matter for permissions.
- Fragments use the **native OpenCode permission format** (`"permissions": [ { action, resource, effect }, ... ]`).
- `merge-configs` auto-classifies each rule by `resource`/`effect` and compiles a final array in fixed order: `base` (wildcard `resource == "*"`, except deny) -> `allow` -> `ask` -> `deny` (last match wins in OpenCode, so ask/deny override allows).
- Within each bucket, rules are sorted/deduped deterministically so output is independent of fragment/CLI order.
- Non-permission fields are deep-merged (objects merge, arrays append, scalars last-wins).
- Legacy bucket fragments (`{"permissions": {"base":..., "allow":..., "ask":..., "deny":...}}`) are still supported for backward compatibility.

## Target machine (optimization baseline)

This setup is optimized for the following local machine:

- **OS:** Ubuntu 26.04.1 LTS
- **CPU:** AMD Ryzen 7 7800X3D (8 cores / 16 threads, boost up to ~5.05 GHz, 96 MB L3 cache)
- **RAM:** 32 GB (30 GiB usable)
- **Swap:** 8 GB
- **GPU:** NVIDIA GeForce RTX 4070 SUPER (12 GB VRAM, 12282 MiB)
- **NVIDIA driver:** 595.112.07

## Local AI optimization notes

- Local inference runtime: **Ollama** (`http://127.0.0.1:11434`).
- Default OpenCode model: `qwen-thinking-max-context:0.5.0` (Qwen3.6 35B A3B MoE, Q4_K_M; thinking/tools/vision).
- Model profiles (all deployed at `0.5.0`):

  | Model | Context | KV cache | Purpose |
  |---|---:|---|---|
  | `qwen-copilot-thinking` | 32768 | `q8_0` | Stable coding default |
  | `qwen-thinking-long-context` | 49152 | `q4_0` recommended | Longer sessions |
  | `qwen-thinking-max-context` | 81920 | `q4_0` required | Maximum window; fewer compactions |

- The max-context profile requires the server-wide `OLLAMA_KV_CACHE_TYPE=q4_0` override (from `local-coding-AI/config/ollama/override.long-context.conf`). With `q8_0`, 49152 is the practical ceiling on this GPU.
- `q4_0` halves KV-cache memory so 80k stays fully GPU-resident, at the cost of slightly fuzzier long-range exact recall.
- OpenCode auto-discovers Ollama models, but may display/use the model's native `262144` context metadata unless overridden. Keep OpenCode's explicit provider `limit.context` aligned with the actual Ollama `num_ctx` for each model.
- Restart OpenCode or `/reload` after installing config changes so context percentages are correct.
