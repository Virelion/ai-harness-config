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
- Primary local coding model: `qwen-copilot-thinking:0.3.1` (Qwen3.6 35B A3B MoE, Q4_K_M; thinking/tools/vision).
- Practical context limit on this machine: **`num_ctx=32768`** (with `num_predict=8192` in the current Modelfile/runtime setup).
- 32k context fits on 12 GB VRAM for this model; larger contexts (64k+) are likely to cause CPU offload/slowdowns or VRAM pressure on this GPU.
- OpenCode auto-discovers Ollama models, but OpenCode may display/use the model's native context metadata unless overridden. Keep OpenCode's configured context limit aligned with the actual Ollama `num_ctx` for this machine.
