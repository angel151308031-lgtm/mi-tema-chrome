#!/usr/bin/env python3
"""Genera íconos modernos y nítidos estilo Yin-Yang claro/oscuro para Mi Tema Personalizado."""
import os
import numpy as np
from PIL import Image

ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
os.makedirs(ICON_DIR, exist_ok=True)


SPECS = {
    128: {
        "scale": 4,
        "outer_radius": 0.445,
        "ring_width": 0.036,
        "dot_ratio": 0.165,
        "shadow_alpha": 0.25,
        "shadow_offset_y": 0.022,
        "shadow_blur": 0.038,
        "depth_strength": 1.0,
    },
    48: {
        "scale": 8,
        "outer_radius": 0.455,
        "ring_width": 0.044,
        "dot_ratio": 0.175,
        "shadow_alpha": 0.24,
        "shadow_offset_y": 0.020,
        "shadow_blur": 0.036,
        "depth_strength": 0.9,
    },
    32: {
        "scale": 8,
        "outer_radius": 0.465,
        "ring_width": 0.055,
        "dot_ratio": 0.185,
        "shadow_alpha": 0.16,
        "shadow_offset_y": 0.015,
        "shadow_blur": 0.028,
        "depth_strength": 0.45,
    },
    16: {
        "scale": 8,
        "outer_radius": 0.480,
        "ring_width": 0.075,
        "dot_ratio": 0.215,
        "shadow_alpha": 0.0,
        "shadow_offset_y": 0.0,
        "shadow_blur": 0.0,
        "depth_strength": 0.0,
    },
}


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-12), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def lerp_color(c0, c1, t):
    t = np.clip(t, 0.0, 1.0)[..., None]
    return c0 * (1.0 - t) + c1 * t


def crear_icono(tamano):
    spec = SPECS[tamano]
    scale = spec["scale"]
    S = tamano * scale
    px = 1.0 / S  # 1 supersampled pixel in normalized [0, 1] units

    # Normalized centered coordinates in [-0.5, +0.5]
    coords = (np.arange(S, dtype=np.float32) + 0.5) / S - 0.5
    x, y = np.meshgrid(coords, coords)

    r_outer = spec["outer_radius"]
    ring_w = spec["ring_width"]
    R = r_outer - ring_w  # inner Yin-Yang disk radius
    r_lobe = R * 0.5
    r_dot = R * spec["dot_ratio"]
    depth = spec["depth_strength"]

    # Slightly lift disk center when drop shadow is present so composition feels balanced
    cy_shift = -spec["shadow_offset_y"] * 0.35 if spec["shadow_alpha"] > 0 else 0.0
    yy = y - cy_shift

    dist_center = np.hypot(x, yy)
    d_outer = dist_center - r_outer
    d_inner = dist_center - R

    # Diagonal parameter [0, 1] from top-left (-R, -R) to bottom-right (+R, +R)
    diag = np.clip((x + yy) / (2.0 * r_outer) + 0.5, 0.0, 1.0)

    # Smooth circle coverages
    aa = 1.2 * px
    outer_alpha = 1.0 - smoothstep(-aa, aa, d_outer)
    inner_alpha = 1.0 - smoothstep(-aa, aa, d_inner)

    # Outer metallic/slate ring gradient: #B8C5D6 -> #3E4A5E (visible on both light & dark toolbars)
    ring_hi = np.array([184.0, 197.0, 214.0], dtype=np.float32) / 255.0
    ring_lo = np.array([62.0, 74.0, 94.0], dtype=np.float32) / 255.0
    if tamano == 16:
        # Slightly stronger contrast rim for crisp 16px toolbar readability
        ring_hi = np.array([170.0, 184.0, 204.0], dtype=np.float32) / 255.0
        ring_lo = np.array([50.0, 60.0, 78.0], dtype=np.float32) / 255.0
    ring_rgb = lerp_color(ring_hi, ring_lo, diag)

    # Subtle bevel highlight on top-left outer rim edge
    if depth > 0:
        rim_mid = r_outer - ring_w * 0.42
        rim_band = np.exp(-0.5 * ((dist_center - rim_mid) / (ring_w * 0.28)) ** 2)
        tl_dir = np.clip(-(x + yy) / (np.hypot(x, yy) + 1e-6) / np.sqrt(2.0), 0.0, 1.0)
        ring_rgb = np.clip(ring_rgb + (0.14 * depth) * (rim_band * (tl_dir ** 1.6))[..., None], 0.0, 1.0)

    # Exact Yin-Yang lobe distances (upright Taijitu: Light left/top, Dark right/bottom)
    d_top = np.hypot(x, yy + r_lobe) - r_lobe
    d_bot = np.hypot(x, yy - r_lobe) - r_lobe

    # Continuous anti-aliased S-curve dark factor (0.0 = Light, 1.0 = Dark)
    # Base split: right (x >= 0) is dark; upper lobe is light; lower lobe is dark.
    cov_right = smoothstep(-aa, aa, x)
    cov_top = 1.0 - smoothstep(-aa, aa, d_top)
    cov_bot = 1.0 - smoothstep(-aa, aa, d_bot)
    dark_mask = cov_right * (1.0 - cov_top)
    dark_mask = dark_mask + (1.0 - dark_mask) * cov_bot

    # Apply the two opposing dots on top of the S-curve
    d_dot_top = np.hypot(x, yy + r_lobe) - r_dot
    d_dot_bot = np.hypot(x, yy - r_lobe) - r_dot
    cov_dot_top = 1.0 - smoothstep(-aa, aa, d_dot_top)   # Dark dot in Light upper lobe
    cov_dot_bot = 1.0 - smoothstep(-aa, aa, d_dot_bot)   # Light dot in Dark lower lobe

    # Combine S-curve and dots into final dark_mask
    dark_mask = dark_mask * (1.0 - cov_dot_bot)
    dark_mask = dark_mask + (1.0 - dark_mask) * cov_dot_top

    # Light half shading: #FFFFFF -> #E4EBF3
    light_hi = np.array([255.0, 255.0, 255.0], dtype=np.float32) / 255.0
    light_lo = np.array([228.0, 235.0, 243.0], dtype=np.float32) / 255.0
    light_rgb = lerp_color(light_hi, light_lo, diag)

    # Dark half shading: #2E3644 -> #10141C
    dark_hi = np.array([46.0, 54.0, 68.0], dtype=np.float32) / 255.0
    dark_lo = np.array([16.0, 20.0, 28.0], dtype=np.float32) / 255.0
    dark_rgb = lerp_color(dark_hi, dark_lo, diag)

    if depth > 0:
        # Soft ceramic/glass sheen on top-left of light half
        sheen_d = np.hypot((x + R * 0.30) / (R * 0.72), (yy + R * 0.38) / (R * 0.56))
        sheen = np.exp(-1.9 * sheen_d * sheen_d)
        light_rgb = np.clip(light_rgb + (0.08 * depth) * sheen[..., None], 0.0, 1.0)

        # Gentle sheen inside dark half so it reads as polished obsidian rather than flat black
        dark_sheen_d = np.hypot((x - R * 0.10) / (R * 0.68), (yy - R * 0.18) / (R * 0.65))
        dark_sheen = np.exp(-2.2 * dark_sheen_d * dark_sheen_d)
        dark_rgb = np.clip(dark_rgb + (0.07 * depth) * dark_sheen[..., None], 0.0, 1.0)

        # Subtle ambient occlusion on the light side near the S-curve boundary
        # Distance to the dark boundary inside the light side is approximated by d_bot (lower half)
        s_dist_light = np.minimum(np.abs(d_bot), np.where(yy > 0, np.abs(d_top), 1.0))
        ao_s = np.exp(-np.clip(d_bot, 0.0, 1.0) / (R * 0.07))
        # Also subtle contact shadow around the dark dot in the light lobe
        ao_dot_top = np.exp(-np.clip(d_dot_top, 0.0, 1.0) / (R * 0.065))
        ao_light = np.clip(np.maximum(ao_s * (1.0 - cov_bot) * 0.55, ao_dot_top * 0.75), 0.0, 1.0)
        light_rgb = np.clip(light_rgb * (1.0 - 0.11 * depth * ao_light[..., None]), 0.0, 1.0)

        # Subtle inner shadow inside top-left edge of inner disk for recessed medallion feel
        edge_dist = np.clip(-d_inner, 0.0, 1.0)
        inner_ao = np.exp(-edge_dist / (R * 0.08))
        br_bias = np.clip((x + yy) / (np.hypot(x, yy) + 1e-6) / np.sqrt(2.0) * 0.5 + 0.5, 0.0, 1.0)
        inner_shade = (0.08 * depth) * inner_ao * (0.45 + 0.55 * (1.0 - br_bias))
        light_rgb = np.clip(light_rgb * (1.0 - inner_shade[..., None]), 0.0, 1.0)

        # Faint specular rim inside the top-left of the dark inner half
        dark_rim = np.exp(-edge_dist / (R * 0.06)) * br_bias
        dark_rgb = np.clip(dark_rgb + (0.06 * depth) * dark_rim[..., None], 0.0, 1.0)

        # Keep lower light dot crisp with a tiny soft core brightness
        dot_bot_core = np.exp(-0.5 * (np.hypot(x + r_dot * 0.2, yy - r_lobe + r_dot * 0.2) / (r_dot * 0.65)) ** 2)
        light_rgb = np.clip(light_rgb + (0.06 * depth) * (dot_bot_core * cov_dot_bot)[..., None], 0.0, 1.0)

    # Pure high-contrast light/dark tweak at 16px
    if tamano == 16:
        light_rgb = lerp_color(
            np.array([255.0, 255.0, 255.0], dtype=np.float32) / 255.0,
            np.array([234.0, 240.0, 247.0], dtype=np.float32) / 255.0,
            diag,
        )
        dark_rgb = lerp_color(
            np.array([40.0, 48.0, 62.0], dtype=np.float32) / 255.0,
            np.array([15.0, 19.0, 27.0], dtype=np.float32) / 255.0,
            diag,
        )

    # Composite inner Yin-Yang disk
    inner_rgb = lerp_color(light_rgb, dark_rgb, dark_mask)

    # Composite ring + inner disk (premultiplied alpha safe via explicit blend)
    fg_rgb = inner_rgb * inner_alpha[..., None] + ring_rgb * (1.0 - inner_alpha[..., None])
    fg_alpha = outer_alpha

    # Soft drop shadow underneath the medallion (for 32, 48, 128)
    if spec["shadow_alpha"] > 0:
        sy = yy - spec["shadow_offset_y"]
        d_sh = np.hypot(x, sy) - r_outer
        blur = spec["shadow_blur"]
        sh_alpha = spec["shadow_alpha"] * (1.0 - smoothstep(-blur * 0.6, blur, d_sh))
        sh_rgb = np.array([8.0, 12.0, 22.0], dtype=np.float32) / 255.0

        # Porter-Duff "foreground over shadow"
        out_alpha = fg_alpha + sh_alpha * (1.0 - fg_alpha)
        safe_a = np.where(out_alpha > 1e-6, out_alpha, 1.0)[..., None]
        out_rgb = (
            fg_rgb * fg_alpha[..., None]
            + sh_rgb * (sh_alpha * (1.0 - fg_alpha))[..., None]
        ) / safe_a
    else:
        out_alpha = fg_alpha
        out_rgb = fg_rgb

    rgba = np.empty((S, S, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(np.round(out_rgb * 255.0), 0, 255).astype(np.uint8)
    rgba[..., 3] = np.clip(np.round(out_alpha * 255.0), 0, 255).astype(np.uint8)

    img = Image.fromarray(rgba, mode="RGBA")
    img = img.resize((tamano, tamano), resample=Image.Resampling.LANCZOS)

    ruta = os.path.join(ICON_DIR, f"icon{tamano}.png")
    img.save(ruta, "PNG", optimize=True)
    print(f"Creado: {ruta} ({tamano}x{tamano})")


if __name__ == "__main__":
    for tam in (16, 32, 48, 128):
        crear_icono(tam)
    print("\nTodos los íconos se generaron en:", ICON_DIR)
