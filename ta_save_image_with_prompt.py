"""
================================================================================
Node Name   : TA Save Image With Prompt
Created     : 2025
Modified    : 2026-12-07
Copyright   : © 2026, Thomas Möhrling (thomo.ART)
Version     : 2.1
--------------------------------------------------------------------------------
Part of ComfyUI-TA-Nodes-Pack
License     : Apache 2.0


Description:
    Image saver that extends ComfyUI's built-in SaveImage node.
    Reuses the original saving logic and adds optional companion .txt files
    containing the positive and negative prompts alongside a timestamp and
    filename reference. The images are passed through for further workflow use.
Changelog:
    2.1  2026-12-07  Embed A1111 parameters and resolved TA metadata into saved PNGs
================================================================================
"""

import os
import datetime
import json
from PIL import Image, PngImagePlugin
import numpy as np

# Import of the original SaveImage class
from nodes import SaveImage
import folder_paths

try:
    from .ta_metadata_utils import record_ta_metadata, build_a1111_parameters
except ImportError:
    from ta_metadata_utils import record_ta_metadata, build_a1111_parameters


def _is_metadata_disabled() -> bool:
    """Returns ComfyUI's --disable-metadata flag if available, else False."""
    try:
        from comfy.cli_args import args
        return bool(getattr(args, "disable_metadata", False))
    except Exception:
        return False


class TASaveImageWithPrompt(SaveImage):
    """
    Extended image saver node that reuses ComfyUI's SaveImage saving logic.

    Inherits from ComfyUI's SaveImage class to leverage its output directory
    resolution, filename counter logic, and UI preview generation. After
    calling the original save_images() method, optionally writes a companion
    .txt file per image containing the positive/negative prompts, timestamp,
    and filename for documentation and dataset preparation purposes.

    The input images are always returned unchanged for downstream workflow nodes.
    """

    def __init__(self):
        super().__init__()

    @classmethod
    def INPUT_TYPES(s):
        """
        Defines all input widgets shown in the ComfyUI node UI.

        Inputs:
        images: IMAGE tensor batch from upstream nodes.
        filename_prefix: Base filename string passed to the original SaveImage.
        positive_prompt: Positive prompt string to include in the .txt file.
        negative_prompt: Negative prompt string to include in the .txt file.
        save_txt: When 'enabled', writes a .txt companion file per image with
                  prompts, timestamp, and filename reference.

        Returns:
        dict: ComfyUI INPUT_TYPES dictionary with required inputs.
        """
        # Get the original input definitions
        types = SaveImage.INPUT_TYPES()
        # Add our prompt-related inputs
        types["required"].update({
            "positive_prompt": ("STRING", {"forceInput": True}),
            "negative_prompt": ("STRING", {"forceInput": True}),
            "save_txt": (["enabled", "disabled"], {"default": "enabled"}),
        })
        return types

    # --- CHANGE: define return type ---
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("IMAGE",)
    # -----------------------------------

    FUNCTION = "ta_save_images"
    OUTPUT_NODE = True
    CATEGORY = "TA Nodes/utils"

    def ta_save_images(
        self,
        images,
        filename_prefix,
        positive_prompt,
        negative_prompt,
        save_txt,
        prompt=None,
        extra_pnginfo=None,
        **kwargs,
    ):
        """
        Saves images as PNGs with ComfyUI prompt/workflow metadata, resolved
        TA metadata (via extra_pnginfo), and an A1111-compatible 'parameters'
        tEXt chunk, and optionally writes companion .txt prompt files.

        File naming follows ComfyUI's standard counter convention:
        <filename_prefix>_<00001>_.png + <filename>_<00001>_.txt

        Args:
        images: Batch IMAGE tensor (B, H, W, 3) float [0..1].
        filename_prefix (str): Base filename passed to SaveImage.
        positive_prompt (str): Positive prompt string for PNG/TXT output.
        negative_prompt (str): Negative prompt string for PNG/TXT output.
        save_txt (str): 'enabled' to write .txt companion files.
        prompt (dict|None): ComfyUI hidden PROMPT graph.
        extra_pnginfo (dict|None): ComfyUI hidden EXTRA_PNGINFO dict.
        **kwargs: Absorbs any additional ComfyUI-injected inputs.

        Returns:
        dict: ComfyUI result dict with 'ui' and 'result' tuple containing
              the original input IMAGE tensor.
        """
        record_ta_metadata(
            extra_pnginfo,
            "prompts",
            {
                "positive": positive_prompt or "",
                "negative": negative_prompt or "",
            },
        )

        filename_prefix += getattr(self, "prefix_append", "")
        full_output_folder, filename, counter, subfolder, filename_prefix = \
            folder_paths.get_save_image_path(
                filename_prefix,
                self.output_dir,
                images[0].shape[1],
                images[0].shape[0],
            )

        disable_metadata = _is_metadata_disabled()
        compress_level = getattr(self, "compress_level", 4)
        result_type = getattr(self, "type", "output")
        now = datetime.datetime.now()
        date_time_str = now.strftime("%Y-%m-%d %H:%M:%S")
        results = []

        for image in images:
            arr = 255.0 * image.cpu().numpy()
            img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

            metadata = None
            if not disable_metadata:
                metadata = PngImagePlugin.PngInfo()
                if prompt is not None:
                    metadata.add_text("prompt", json.dumps(prompt))
                if isinstance(extra_pnginfo, dict):
                    for key, value in extra_pnginfo.items():
                        metadata.add_text(key, json.dumps(value))
                params_text = build_a1111_parameters(
                    positive_prompt,
                    negative_prompt,
                    extra_pnginfo,
                    img.width,
                    img.height,
                )
                if params_text:
                    metadata.add_text("parameters", params_text)

            file_base = f"{filename}_{counter:05}_"
            png_file = f"{file_base}.png"
            img.save(
                os.path.join(full_output_folder, png_file),
                pnginfo=metadata,
                compress_level=compress_level,
            )
            results.append({
                "filename": png_file,
                "subfolder": subfolder,
                "type": result_type,
            })

            if save_txt == "enabled":
                txt_file = f"{file_base}.txt"
                output_text = (
                    f"DATE / TIME: {date_time_str}\n"
                    f"FILE: {png_file}\n"
                    f"{'='*30}\n"
                    f"POSITIVE PROMPT:\n{positive_prompt}\n\n"
                    f"NEGATIVE PROMPT:\n{negative_prompt}\n"
                    f"{'='*30}\n"
                )
                try:
                    file_path = os.path.join(full_output_folder, txt_file)
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write(output_text)
                except Exception as e:
                    print(f"[TA-Nodes] Error while writing TXT: {e}")

            counter += 1

        return {"ui": {"images": results}, "result": (images,)}


NODE_CLASS_MAPPINGS = {
    "TASaveImageWithPrompt": TASaveImageWithPrompt
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "TASaveImageWithPrompt": "TA Save Image With Prompt v2.0"
}
