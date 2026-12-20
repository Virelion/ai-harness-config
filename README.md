# ai-harness-config

Configuration for local AI coding harnesses (OpenCode and GitHub Copilot).

This repository stores the versioned config/templates used by:
- `opencode/` -> installed to `~/.config/opencode/` via `./install-opencode.sh`
- `copilot/` -> installed to `~/.copilot/` via `./install-copilot.sh`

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
