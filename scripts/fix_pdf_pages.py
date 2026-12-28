import os
import json
from PIL import Image, ImageDraw

RAW_DIR = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader\scans_raw'
FIXED_DIR = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader\scans_fixed'
DATA_DIR = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader\data'
SCRATCH_DIR = r'C:\Users\고보민\.gemini\antigravity\brain\1c89d56b-fde0-43a4-933c-78a628c3bcd7\scratch\pirates_verify'

os.makedirs(FIXED_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(SCRATCH_DIR, exist_ok=True)

# 14 swapped left/right pairs (pdf_a <-> pdf_b)
SWAPPED_PAIRS = [
    (10, 11),
    (16, 17),
    (18, 19),
    (28, 29),
    (30, 31),
    (34, 35),
    (36, 37),
    (38, 39),
    (42, 43),
    (46, 47),
    (48, 49),
    (56, 57),
    (58, 59),
    (96, 97),
    (100, 101),
]

# Best-guess CCW rotation degrees for the 13 landscape PDF pages (90 = CCW, 270 = CW)
ROTATIONS_CCW = {
    6: 90,
    8: 90,
    12: 90,
    26: 90,
    37: 90,
    40: 90,
    47: 90,
    52: 90,
    62: 90,
    64: 90,
    76: 90,
    86: 90,
    101: 90,
}

book_to_pdf = {i: i for i in range(1, 114)}
swapped_set = set()
for a, b in SWAPPED_PAIRS:
    book_to_pdf[a] = b
    book_to_pdf[b] = a
    swapped_set.add(a)
    swapped_set.add(b)

records = []
for book_p in range(1, 114):
    pdf_p = book_to_pdf[book_p]
    rot = ROTATIONS_CCW.get(pdf_p, 0)
    src = os.path.join(RAW_DIR, f'pdf_p{pdf_p:03d}.png')
    dst = os.path.join(FIXED_DIR, f'book_p{book_p:03d}.png')
    im = Image.open(src)
    if rot:
        im = im.rotate(rot, expand=True)
    im.save(dst)
    records.append({
        'book_page': book_p,
        'pdf_page': pdf_p,
        'swapped': book_p in swapped_set,
        'rotation_ccw': rot,
        'file': f'scans_fixed/book_p{book_p:03d}.png',
        'raw_file': f'scans_raw/pdf_p{pdf_p:03d}.png',
        'width': im.width,
        'height': im.height,
    })

with open(os.path.join(DATA_DIR, 'page_order_map.json'), 'w', encoding='utf-8') as f:
    json.dump({
        'source_pdf': r'C:\Users\고보민\Downloads\antigravity\fact tracker ninjas and samurai\fact tracker pirates.pdf',
        'total_pages': 113,
        'swapped_pairs_count': len(SWAPPED_PAIRS),
        'swapped_pages_count': len(swapped_set),
        'rotated_pages_count': len(ROTATIONS_CCW),
        'swapped_pairs': SWAPPED_PAIRS,
        'rotations_ccw': ROTATIONS_CCW,
        'pages': records,
    }, f, ensure_ascii=False, indent=2)

# Build verification contact sheet of all 13 rotated pages
rot_bps = [r['book_page'] for r in records if r['rotation_ccw'] != 0]
tw, th, pad, hh = 360, 520, 12, 30
cols, rows = 5, 3
canvas = Image.new('RGB', (cols * (tw + pad) + pad, rows * (th + hh + pad) + pad), (235, 235, 235))
draw = ImageDraw.Draw(canvas)
for idx, bp in enumerate(rot_bps):
    rec = records[bp - 1]
    r, c = idx // cols, idx % cols
    x0, y0 = pad + c * (tw + pad), pad + r * (th + hh + pad)
    draw.rectangle([x0, y0, x0 + tw, y0 + hh], fill=(25, 25, 25))
    draw.text((x0 + 8, y0 + 7), f"book_p{bp:03d} (pdf_p{rec['pdf_page']:03d} rot={rec['rotation_ccw']})", fill=(120, 255, 160))
    im = Image.open(os.path.join(FIXED_DIR, f'book_p{bp:03d}.png')).convert('RGB')
    im.thumbnail((tw, th), Image.Resampling.LANCZOS)
    canvas.paste(im, (x0 + (tw - im.width) // 2, y0 + hh + (th - im.height) // 2))
canvas.save(os.path.join(SCRATCH_DIR, 'verify_rotations.jpg'), quality=88)

# Build verification contact sheet of all 14 swapped pairs (28 pages)
tw2, th2, pad2, hh2 = 300, 440, 10, 28
cols2, rows2 = 6, 5
canvas2 = Image.new('RGB', (cols2 * (tw2 + pad2) + pad2, rows2 * (th2 + hh2 + pad2) + pad2), (235, 235, 235))
draw2 = ImageDraw.Draw(canvas2)
flat = [p for pair in SWAPPED_PAIRS for p in pair]
for idx, bp in enumerate(flat):
    rec = records[bp - 1]
    r, c = idx // cols2, idx % cols2
    x0, y0 = pad2 + c * (tw2 + pad2), pad2 + r * (th2 + hh2 + pad2)
    bg = (25, 65, 45) if bp % 2 == 0 else (45, 45, 90)
    draw2.rectangle([x0, y0, x0 + tw2, y0 + hh2], fill=bg)
    draw2.text((x0 + 6, y0 + 6), f"FIXED p{bp:03d} <- pdf_p{rec['pdf_page']:03d}", fill=(255, 240, 150))
    im = Image.open(os.path.join(FIXED_DIR, f'book_p{bp:03d}.png')).convert('RGB')
    im.thumbnail((tw2, th2), Image.Resampling.LANCZOS)
    canvas2.paste(im, (x0 + (tw2 - im.width) // 2, y0 + hh2 + (th2 - im.height) // 2))
canvas2.save(os.path.join(SCRATCH_DIR, 'verify_swaps.jpg'), quality=88)

print(f'Fixed 113 pages -> {FIXED_DIR}. Swapped: {len(SWAPPED_PAIRS)} pairs (28p), Rotated: {len(ROTATIONS_CCW)} pages')
