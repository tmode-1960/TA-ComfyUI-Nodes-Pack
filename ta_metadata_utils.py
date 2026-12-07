"""
================================================================================
Node Name   : TA Metadata Utils
Created     : 2026-12-07
Modified    : 2026-12-07
Copyright   : © 2026, Thomas Möhrling (thomo.ART)
Version     : 1.0
--------------------------------------------------------------------------------
Part of ComfyUI-TA-Nodes-Pack
License     : Apache 2.0
Description:
    Shared helpers for recording resolved generation metadata into ComfyUI's
    extra_pnginfo dictionary and formatting A1111-compatible PNG 'parameters'
    chunks without altering prompt graph inputs or workflow structures.
Changelog:
    1.0  2026-12-07  Initial implementation
================================================================================
"""

from __future__ import annotations


def record_ta_metadata(
    extra_pnginfo: dict | None,
    section: str,
    data: dict,
    unique_id: str | int | None = None,
) -> None:
    """
    Records resolved runtime metadata under extra_pnginfo['ta_metadata'].

    Stores the latest values under extra_pnginfo['ta_metadata'][section] and,
    when unique_id is provided, also under extra_pnginfo['ta_metadata']['nodes'][id]
    so multi-stage workflows keep per-node records without losing anything.

    Args:
        extra_pnginfo: Mutable ComfyUI EXTRA_PNGINFO dict (no-op if None/non-dict).
        section:       Logical metadata section ('model', 'sampler', 'ksampler', 'prompts').
        data:          Dictionary of resolved metadata values.
        unique_id:     Optional ComfyUI node unique_id.
    """
    if not isinstance(extra_pnginfo, dict):
        return

    ta_meta = extra_pnginfo.get("ta_metadata")
    if not isinstance(ta_meta, dict):
        ta_meta = {}
        extra_pnginfo["ta_metadata"] = ta_meta

    clean_data = dict(data)
    ta_meta[section] = clean_data

    if unique_id is not None:
        nodes_map = ta_meta.get("nodes")
        if not isinstance(nodes_map, dict):
            nodes_map = {}
            ta_meta["nodes"] = nodes_map
        nodes_map[str(unique_id)] = {"type": section, **clean_data}


def build_a1111_parameters(
    positive_prompt: str | None,
    negative_prompt: str | None,
    extra_pnginfo: dict | None,
    width: int,
    height: int,
) -> str:
    """
    Builds an A1111-compatible 'parameters' text block from final prompts and
    resolved metadata stored in extra_pnginfo['ta_metadata'].

    Args:
        positive_prompt: Final positive prompt string.
        negative_prompt: Final negative prompt string.
        extra_pnginfo:   ComfyUI EXTRA_PNGINFO dict containing optional 'ta_metadata'.
        width:           Image width in pixels.
        height:          Image height in pixels.

    Returns:
        str: Plain-text A1111 parameters block suitable for a PNG 'parameters' tEXt chunk.
    """
    pos = (positive_prompt or "").strip()
    neg = (negative_prompt or "").strip()

    ta_meta = extra_pnginfo.get("ta_metadata") if isinstance(extra_pnginfo, dict) else None
    if not isinstance(ta_meta, dict):
        ta_meta = {}

    model_info = ta_meta.get("model") if isinstance(ta_meta.get("model"), dict) else {}
    sampler_info = ta_meta.get("sampler") if isinstance(ta_meta.get("sampler"), dict) else {}
    ksampler_info = ta_meta.get("ksampler") if isinstance(ta_meta.get("ksampler"), dict) else {}

    steps = ksampler_info.get("steps", sampler_info.get("steps"))
    sampler_name = ksampler_info.get("sampler_name") or sampler_info.get("sampler_name")
    scheduler = ksampler_info.get("scheduler") or sampler_info.get("scheduler")
    cfg = ksampler_info.get("cfg", sampler_info.get("cfg"))
    seed = ksampler_info.get("seed")
    model_name = model_info.get("model_name")

    params: list[str] = []
    if steps is not None:
        params.append(f"Steps: {steps}")
    if sampler_name:
        params.append(f"Sampler: {sampler_name}")
    if scheduler:
        params.append(f"Schedule type: {scheduler}")
    if cfg is not None:
        params.append(f"CFG scale: {cfg}")
    if seed is not None:
        params.append(f"Seed: {seed}")
    if width and height:
        params.append(f"Size: {int(width)}x{int(height)}")
    if model_name:
        params.append(f"Model: {model_name}")

    lines: list[str] = [pos]
    if neg:
        lines.append(f"Negative prompt: {neg}")
    if params:
        lines.append(", ".join(params))

    return "\n".join(lines)
