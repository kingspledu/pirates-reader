import os
import json
import math
from PIL import Image, ImageDraw

SRC_DIR = r'C:\Users\고보민\.aside\u\0\sessions\2026-12-28_M3WDq34jEanMtEOk\pirates_consistency_out'
PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader'
QA_DIR = r'C:\Users\고보민\.gemini\antigravity\brain\1c89d56b-fde0-43a4-933c-78a628c3bcd7\scratch\pirates_qa_consistency'
os.makedirs(QA_DIR, exist_ok=True)

with open(os.path.join(PROJ, 'data', 'consistency_prompts.json'), 'r', encoding='utf-8') as f:
    jobs = json.load(f)['jobs']

converted = 0
missing = []
total_bytes = 0
for j in jobs:
    src = os.path.join(SRC_DIR, j['id'] + '.png')
    dst = os.path.join(PROJ, j['output_rel'].replace('/', os.sep))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(src) and os.path.getsize(src) >= 102400:
        im = Image.open(src).convert('RGB')
        im.save(dst, 'JPEG', quality=90, optimize=True)
        total_bytes += os.path.getsize(dst)
        converted += 1
    else:
        missing.append(j['id'])

print(f'Converted {converted}/{len(jobs)} sheets to true JPEG ({total_bytes/(1024*1024):.1f} MB). Missing: {missing}')

# Build consistency_bundle.js
with open(os.path.join(PROJ, 'data', 'characters.json'), 'r', encoding='utf-8') as f:
    chars = json.load(f)['characters']
with open(os.path.join(PROJ, 'data', 'backgrounds.json'), 'r', encoding='utf-8') as f:
    bgs = json.load(f)['backgrounds']
with open(os.path.join(PROJ, 'data', 'consistency_bundle.js'), 'w', encoding='utf-8') as f:
    f.write('window.CONSISTENCY_DATA = ' + json.dumps({'characters': chars, 'backgrounds': bgs}, ensure_ascii=False) + ';\n')


def make_sheet(items, out_name, cols=3, tw=640, th=360):
    rows = math.ceil(len(items) / cols)
    pad, hh = 12, 28
    canvas = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + hh + pad) + pad), (20, 24, 30))
    draw = ImageDraw.Draw(canvas)
    for idx, j in enumerate(items):
        r, c = idx // cols, idx % cols
        x0, y0 = pad + c * (tw + pad), pad + r * (th + hh + pad)
        draw.rectangle([x0, y0, x0 + tw, y0 + hh], fill=(38, 46, 58))
        draw.text((x0 + 8, y0 + 6), f"{j['id']} - {j['name'][:45]}", fill=(255, 224, 130))
        im = Image.open(os.path.join(PROJ, j['output_rel'].replace('/', os.sep))).convert('RGB')
        im.thumbnail((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0 + (tw - im.width) // 2, y0 + hh + (th - im.height) // 2))
    canvas.save(os.path.join(QA_DIR, out_name), quality=88)


ch_jobs = [j for j in jobs if j['category'] == 'character']
lu_jobs = [j for j in jobs if j['category'] == 'lineup']
bg_jobs = [j for j in jobs if j['category'] == 'background']

make_sheet(ch_jobs[:12], 'qa_chars_1.jpg', cols=3, tw=640, th=360)
make_sheet(ch_jobs[12:], 'qa_chars_2.jpg', cols=3, tw=640, th=360)
make_sheet(lu_jobs, 'qa_lineups.jpg', cols=1, tw=1400, th=788)
make_sheet(bg_jobs[:10], 'qa_bgs_1.jpg', cols=2, tw=800, th=450)
make_sheet(bg_jobs[10:], 'qa_bgs_2.jpg', cols=2, tw=800, th=450)
print('Built 5 visual QA contact sheets in', QA_DIR)
