import os
import json
import numpy as np
from PIL import Image

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader'
DATA_DIR = os.path.join(PROJ, 'data')
SHEETS_DIR = r'C:\Users\고보민\.aside\u\0\sessions\2026-12-28_M3WDq34jEanMtEOk\pirates_scenes_3x2_out'
OUT_SCENES = os.path.join(PROJ, 'assets', 'scenes')
os.makedirs(OUT_SCENES, exist_ok=True)


def find_art_bbox_3x2(arr):
    h, w, _ = arr.shape
    gray = arr.mean(axis=2)
    non_white = gray < 240
    col_ratio = non_white.mean(axis=0)
    right = int(w * 0.91)
    while right > int(w * 0.70) and col_ratio[right] < 0.08:
        right -= 1
    for x in range(int(w * 0.72), right):
        if col_ratio[x : x + 16].max() < 0.02:
            right = x - 1
            break
    left = 0
    while left < right - 100 and col_ratio[left] < 0.05:
        left += 1
    row_ratio = non_white[:, left : right + 1].mean(axis=1)
    top = 0
    while top < h - 100 and row_ratio[top] < 0.05:
        top += 1
    bottom = h - 1
    while bottom > top + 100 and row_ratio[bottom] < 0.05:
        bottom -= 1
    return left, top, right + 1, bottom + 1


def find_split_band(profile, center_frac, search_half=0.06):
    n = len(profile)
    i0 = max(5, int(n * (center_frac - search_half)))
    i1 = min(n - 5, int(n * (center_frac + search_half)))
    c = i0 + int(np.argmax(profile[i0:i1]))
    lo = c
    while lo > i0 and profile[lo] > 235:
        lo -= 1
    hi = c
    while hi < i1 - 1 and profile[hi] > 235:
        hi += 1
    return max(5, lo - 3), min(n - 5, hi + 3)


def to_exact_1x1(pil_img, target_size=640):
    w, h = pil_img.size
    if w > 40 and h > 40:
        pil_img = pil_img.crop((3, 3, w - 3, h - 3))
        w, h = pil_img.size
    side = min(w, h)
    x0 = (w - side) // 2
    y0 = (h - side) // 2
    sq = pil_img.crop((x0, y0, x0 + side, y0 + side))
    if side != target_size:
        sq = sq.resize((target_size, target_size), Image.Resampling.LANCZOS)
    return sq


def process_3x2():
    with open(os.path.join(DATA_DIR, 'scene_sheets_3x2.json'), 'r', encoding='utf-8') as f:
        sheets = json.load(f)['sheets']

    cropped_sheets = 0
    cropped_scenes = 0
    for sh in sheets:
        raw_path = os.path.join(SHEETS_DIR, f"{sh['sheet_id']}.png")
        if not os.path.exists(raw_path) or os.path.getsize(raw_path) < 102400:
            continue
        if all(os.path.exists(os.path.join(OUT_SCENES, f"{sid}.jpg")) for sid in sh['scene_ids']):
            continue

        im = Image.open(raw_path).convert('RGB')
        arr = np.array(im)
        l, t, r, b = find_art_bbox_3x2(arr)
        art = im.crop((l, t, r, b))
        art_arr = np.array(art)
        aw, ah = art.size
        gray = art_arr.mean(axis=2)
        v1_l, v1_r = find_split_band(gray.mean(axis=0), 1 / 3)
        v2_l, v2_r = find_split_band(gray.mean(axis=0), 2 / 3)
        h_t, h_b = find_split_band(gray.mean(axis=1), 1 / 2)
        x_ranges = [(0, v1_l), (v1_r, v2_l), (v2_r, aw)]
        y_ranges = [(0, h_t), (h_b, ah)]
        panels = [art.crop((xr[0], yr[0], xr[1], yr[1])) for yr in y_ranges for xr in x_ranges]

        for pi, sid in enumerate(sh['scene_ids']):
            sq = to_exact_1x1(panels[pi], target_size=640)
            sq.save(os.path.join(OUT_SCENES, f"{sid}.jpg"), 'JPEG', quality=88, optimize=True)
            cropped_scenes += 1
        cropped_sheets += 1

    with open(os.path.join(DATA_DIR, 'scenes.json'), 'r', encoding='utf-8') as f:
        all_scenes = json.load(f)['scenes']
    manifest = {
        sc['scene_id']: f"assets/scenes/{sc['scene_id']}.jpg"
        for sc in all_scenes
        if os.path.exists(os.path.join(OUT_SCENES, f"{sc['scene_id']}.jpg"))
    }
    with open(os.path.join(DATA_DIR, 'illustrations_manifest.js'), 'w', encoding='utf-8') as f:
        f.write('window.ILLUSTRATIONS_MANIFEST = ' + json.dumps(manifest, ensure_ascii=False) + ';\n')

    print(f"Pirates 3x2 Auto-crop: +{cropped_sheets} sheets (+{cropped_scenes} scenes). Total ready: {len(manifest)}/{len(all_scenes)}")


if __name__ == '__main__':
    process_3x2()
