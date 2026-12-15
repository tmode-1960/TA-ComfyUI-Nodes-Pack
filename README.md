# TA-ComfyUI-Nodes-Pack

Custom nodes for [ComfyUI](https://github.com/comfyanonymous/ComfyUI) by **thomo.ART**.

> ⚠️ **Breaking Change – Version 2.x is not compatible with 1.x nodes.**
> Workflows built with version 1.x must be rebuilt. Node names, inputs, and outputs have changed significantly.

![TA-FLEXMOD-LMS Workflow](images/workflow.png)

---

## Overview

A collection of nodes designed for use in thomo.ART workflows, focused on flexible multi-model image generation with LLM/VLM integration, structured prompt routing, and clean workflow management.

The full documentation is available via the built-in **Help button** in each node (opens in your browser at `http://localhost:8188/ta-nodes/wiki/index.html`).

---
## Credits
This project was inspired by or builds upon the following open-source works:

- **[ComfyUI-EBU-LMStudio](https://github.com/burnsbert/ComfyUI-EBU-LMStudio)** by [burnsbert (Eric W. Burns)](https://github.com/burnsbert)
  Inspiration for the LM Studio / LLM integration in ComfyUI, implemented in the **TASmartLLM** node with support for both LM Studio and Ollama.

- **[Comfyui-Memory_Cleanup](https://github.com/LAOGOU-666/Comfyui-Memory_Cleanup)** by [LAOGOU-666](https://github.com/LAOGOU-666)
  Inspiration for the VRAM and RAM cleanup logic in the **TACleanupSwitch** node.

  **[Fast Laplacian Sharpen](https://github.com/vrgamegirl19/comfyui-vrgamedevgirl)** by [VRGameDevGirl](https://github.com/vrgamegirl19)
  Basis and inspiration for the **TAFastLaplacianSharpen** node.
---
## Tested on the following system (2026-10-03):  
- CPU: AMD Ryzen 9 5900X
- RAM: 64GB
- GPU: RTX 3090 (24GB VRAM)
- Python: 3.12.10
- Torch version: 2.11.0+cu130
- Triton version: 3.6.0.post26
- LM Studio: 0.4.25 (Build 1)
- Ollama: 0.35.0  
- ComfyUI: 0.38.0

## Changelog
**v2.2.9 added optional `additional_prompt` support to `TA_LLM_PromptSelector`**
- updated `ta_llm_prompt_selector.py` (v2.1) with an optional `additional_prompt` input (`STRING`, `forceInput=True`) that appends style/quality boosters with `, ` to the selected prompt (`text2prompt` or `image2prompt`)

**v2.2.8 added optional `unconditional_model` support for Dual-Model CFG in `TAModelPreset`**
- updated `ta_model_presets.py` (v2.2) with optional `unconditional_model` loading, metadata recording, and backwards-compatible `model_uncond` (`MODEL`) and `is_dual_model` (`BOOLEAN`) outputs
- updated `web/js/ta_model_presets_ui.html` with an optional `Unconditional Model` selector in the preset editor

**v2.2.7 fixed `TASamplerPreset.IS_CHANGED` warning with hidden inputs**
- updated `ta_sampler_preset.py` (v2.4) so `TASamplerPreset.IS_CHANGED` accepts `**kwargs` (e.g. `extra_pnginfo`, `unique_id`) passed by ComfyUI

**v2.2.6 embedded resolved generation metadata & A1111 parameters into PNGs**
- added `ta_metadata_utils.py` v1.0 for structured `extra_pnginfo["ta_metadata"]` recording and A1111-compatible `parameters` formatting
- updated `ta_model_presets.py` (v2.1), `ta_sampler_preset.py` (v2.3), and `ta_ksampler.py` (v2.4) to record resolved model, sampler, and seed values into `extra_pnginfo` without altering `prompt` or `workflow`
- updated `ta_save_image_with_prompt.py` (v2.1) to embed `ta_metadata` and plain-text A1111 `parameters` (including final positive/negative prompts) directly into saved PNGs

**v2.2.4 cleaned example workflow (`TA-FLEXMOD-LLM v2.90.json`)**
- removed leftover example prompt texts from `TA-FLEXMOD-LLM v2.90.json`

**v2.2.3 added ta_film_grain.py v1.0**
- added self-contained `TAFilmGrain` node (`🎞️ TA Film Grain`, RGB/RGBA, 1:1 parameter-compatible with `ProPostFilmGrain`)
- updated example workflow to `TA-FLEXMOD-LLM v2.90.json` using `TAFilmGrain`

**v2.2.2 changed ta_sageattention_toggler.py to v2.2**
- added kitchen_enable Toggle (comfy-kitchen int8_attention)

**v2.2.1 added ta_fastlaplaciansharpen.py v1.0**
- added RGBA to TA FastLaplacianSharpen for Qwen-Image-2.1 compatibility

**v2.2.0 changed ta_save_image_optional.py to v2.2**
- RGBA-to-RGB conversion before save — fixes JPEG save crash with qwen-image 2.1

**v2.1.0 changed ta_ksampler.py to v2.3**
- fixed empty-latent downscaling, added Qwen-Image-2.1 compatibility

**v2.0.9 changed ta_smart_llm to v3.8**
- added a reasoning output to TA Smart LLM  
 
**v2.0.8 changed ta_smart_llm to v3.7**  

v3.3 — Empty LLM response detection: status output now shows a warning instead of silently passing an empty prompt downstream.
v3.4 — Added thinking_mode toggle (✅ Thinking ON / ❌ Thinking OFF) to strip or keep the [think]...[/think} block from models with reasoning/thinking capabilities.
v3.5 — LM Studio 0.4.7+ compatibility: the node now reads reasoning_content as fallback when content is empty, fixing the blank prompt issue introduced in newer LM Studio versions.
v3.6 — Fixed inverted thinking_mode logic and refactored response parsing to correctly handle all three scenarios: LM Studio 0.4.6 (content with tags), LM Studio 0.4.7+ (reasoning_content without tags), and Ollama.
v3.7 — Renamed internal parameter strip_thinking to thinking_mode for clarity.

**v2.0.6 changed ta_smart_llm to v3.2**
- `request_timeout` is built as an INT widget between `max_tokens` and `unload_image_models_first` — default 120s, adjustable from 30 to 600s in increments of 30.  

**v2.0.5 changed .gitignore**
- All JSON files have been added to Gitignore so that they will no longer be overwritten during an update.  
 
**v2.0.3 changed ta_smart_llm**   
ta_smart_llm v3.1:  
- `unload_image_models_first` and `unload_llm_after` now default to `True`. Note that existing nodes in the workflow retain their saved values—the new default only applies to newly placed nodes.  

**v2.0.2 changed ta_smart_llm**  
ta_smart_llm v3.0 is the consolidated version with all fixes:
- Active models are now displayed at the top of the dropdown, offline models at the bottom — no validation error
- timeout=0.5 for all backend queries
- IS_CHANGED returns "disabled" if llm_enable=False — the node is cached
- _flush_lmstudio_context removed — saves the 0.5s pause before vision requests
- temperature + max_tokens as configurable parameters  

---
## Nodes

### 🧠 TA Unified Model Switcher
Switch between multiple models without changing the workflow. Uses a dropdown to select the active model – all others are skipped via lazy evaluation. Model list is configured via a browser-based editor.

### 🗂️ TA Model Preset
Load MODEL, CLIP, and VAE from a named preset. Supports Diffusion Models (`[D]`), GGUF (`[G]`), and Checkpoints (`[C]`). Presets are managed via a browser-based editor.

### 📦 TA Load Model (with Name)
Combined loader for all three model types. Auto-detects the type from the filename prefix and outputs a `TA_MODEL_NAME` string for use with the Filename Generator.

### 🤖 TA Smart LLM
Text-to-prompt and image-to-prompt via LM Studio or Ollama. Automatically detects vision-capable models. Supports VRAM management and model caching.

### 🔀 TA Prompt Hub
Central prompt collector. Passes through positive prompt, negative prompt, additional prompt, and LoRA trigger words. Combines non-empty parts into a single `combined_prompt` output.

### 🗂️ TA Prompt Controller
Routes between a manually typed prompt and a generated prompt (e.g. from TA Smart LLM). Five modes: Manual Only, Generated Only, two Combine orders, and Clear/Empty.

### 🎛️ TA Sampler Preset & ⚡ TA KSampler
Designed as a pair. TA Sampler Preset loads sampling parameters (steps, CFG, sampler, scheduler, start/end step) from a JSON file via browser editor. TA KSampler accepts sampler and scheduler as plain strings and provides live latent preview per step.

### 🧹 TA Cleanup Switch
Combined VRAM and RAM cleanup in one switchable node. Replaces a three-node cleanup chain. Passes any signal through unchanged. Can be fully disabled with zero overhead.

### 🌊 TA Flux Guidance Gate
Automatically applies Flux Guidance to conditioning when the active sampler preset is FLUX-based (detected via the preset name). Passes conditioning through unchanged for all other presets.

### 🔧 TA SageAttention Toggler
Patches a model with SageAttention and/or PyTorch FP16 matmul acceleration. Supports all five SageAttention kernel variants. Both patches are independent and toggleable.

### 📁 TA Filename Generator
Generates structured output file paths from folder, subfolder (supports strftime date codes), prefix, workflow version, model name, and timestamp. Returns both a base path and an upscaled variant path.

### 💾 TA Save Image Optional
Saves images as JPEG or WebP with configurable quality. Includes an enable toggle and optional companion `.txt` files with prompts and timestamp.

### 💾 TA Save Image With Prompt
Extends ComfyUI's built-in SaveImage with optional companion `.txt` files containing prompts and timestamp. Always saves as PNG.

### 🎬 TA SeedVR2 Gate
Enable/disable gate for the SeedVR2 upscaler pipeline using lazy evaluation. When disabled, all upstream nodes (including the ~14 GB model loaders) are skipped entirely.

### 🎞️ TA Film Grain
Self-contained film grain node for RGB and RGBA `IMAGE` tensors (alpha preserved untouched) with shadow/highlight response, gamma shaping, grayscale option, and post-grain sharpening. 1:1 parameter-compatible with `ProPostFilmGrain` without external `filmgrainer` dependencies.

### 💬 TA Discord Link
Displays a clickable Discord invite link directly inside the ComfyUI graph. URL and button label are configurable via a browser-based editor.

---

## Installation

### Via ComfyUI Manager
Search for `TA ComfyUI Nodes Pack` in the ComfyUI Manager and install.

### Manual
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/thomoart/TA-ComfyUI-Nodes-Pack
```

Restart ComfyUI after installation.

---

## Documentation

Full node documentation (DE/EN) is built into the pack and accessible directly from ComfyUI via the **🔗 TA Help Link** node or at:

```
http://localhost:8188/ta-nodes/wiki/index.html
```

---

## License

- **Node Pack:** Apache 2.0
- **Workflows:** CC-BY-NC-SA 4.0

---

## Links

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/thomoart)
