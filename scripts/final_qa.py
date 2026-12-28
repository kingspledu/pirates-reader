import os
import json
import numpy as np
from PIL import Image, ImageDraw

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader'
DATA_DIR = os.path.join(PROJ, 'data')
SCENES_DIR = os.path.join(PROJ, 'assets', 'scenes')
QA_OUT = r'C:\Users\고보민\.gemini\antigravity\brain\1c89d56b-fde0-43a4-933c-78a628c3bcd7\scratch\pirates_final_scenes_qa.jpg'

with open(os.path.join(DATA_DIR, 'scenes.json'), 'r', encoding='utf-8') as f:
    scenes = json.load(f)['scenes']

missing, bad_ratio, bleed_issues, dup_angles = [], [], [], []
for i, sc in enumerate(scenes):
    if i > 0 and sc['camera_angle'] == scenes[i - 1]['camera_angle']:
        dup_angles.append(sc['scene_id'])
    p = os.path.join(SCENES_DIR, f"{sc['scene_id']}.jpg")
    if not os.path.exists(p):
        missing.append(sc['scene_id'])
        continue
    im = Image.open(p).convert('RGB')
    if im.width != 640 or im.height != 640:
        bad_ratio.append((sc['scene_id'], im.size))
    g = np.array(im, dtype=np.float32).mean(axis=2)
    w_all = (g > 245).mean()
    w_r = (g[:, -64:] > 245).mean()
    w_l = (g[:, :64] > 245).mean()
    mid_v = (g > 245).mean(axis=0)[60:-60].max() > 0.92
    mid_h = (g > 245).mean(axis=1)[60:-60].max() > 0.92
    if w_all > 0.35 or w_r > 0.70 or w_l > 0.70 or mid_v or mid_h:
        bleed_issues.append((sc['scene_id'], f"all={w_all:.2f} R={w_r:.2f} L={w_l:.2f} mV={mid_v} mH={mid_h}"))

pages_cov = set(s['book_page'] for s in scenes)
empty_pages = [bp for bp in range(10, 106) if bp not in pages_cov]

print(f"TOTAL_SCENES: {len(scenes)}")
print(f"MISSING: {len(missing)} {missing[:10]}")
print(f"BAD_1x1_RATIO: {len(bad_ratio)}")
print(f"CONSECUTIVE_DUP_ANGLES: {len(dup_angles)}")
print(f"EMPTY_PAGES_10_105: {len(empty_pages)} {empty_pages}")
print(f"CROP_BLEED_ISSUES: {len(bleed_issues)} {bleed_issues[:10]}")

# Build 24-scene visual QA sample sheet across all 8 chapters
sample_nums = [1, 22, 48, 75, 105, 130, 155, 185, 210, 235, 260, 285, 310, 335, 360, 385, 410, 430, 450, 468, 480, 490, 496, 500]
cols, rows = 6, 4
tw, th, pad, hh = 260, 260, 10, 24
canvas = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + hh + pad) + pad), (18, 22, 28))
draw = ImageDraw.Draw(canvas)
sc_map = {s['scene_id']: s for s in scenes}
for idx, n in enumerate(sample_nums):
    sid = f"s{n:03d}"
    r, c = idx // cols, idx % cols
    x0, y0 = pad + c * (tw + pad), pad + r * (th + hh + pad)
    draw.rectangle([x0, y0, x0 + tw, y0 + hh], fill=(34, 44, 58))
    ang = sc_map[sid]['camera_angle'].replace('_', ' ')[:20]
    draw.text((x0 + 6, y0 + 5), f"{sid} p.{sc_map[sid]['book_page']} {ang}", fill=(255, 225, 130))
    im = Image.open(os.path.join(SCENES_DIR, f"{sid}.jpg")).convert('RGB')
    im.thumbnail((tw, th), Image.Resampling.LANCZOS)
    canvas.paste(im, (x0, y0 + hh))
canvas.save(QA_OUT, quality=88)
print("Saved visual QA sheet:", QA_OUT)
