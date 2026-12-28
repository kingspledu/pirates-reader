import os
import io
import math
import pypdf
from PIL import Image, ImageDraw

PDF_PATH = r'C:\Users\고보민\Downloads\antigravity\fact tracker ninjas and samurai\fact tracker pirates.pdf'
RAW_DIR = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader\scans_raw'
SHEET_DIR = r'C:\Users\고보민\.gemini\antigravity\brain\1c89d56b-fde0-43a4-933c-78a628c3bcd7\scratch\pirates_contact_sheets'
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(SHEET_DIR, exist_ok=True)

reader = pypdf.PdfReader(PDF_PATH)
total = len(reader.pages)
landscape = []
no_img = []

for i, page in enumerate(reader.pages):
    imgs = list(page.images)
    if not imgs:
        no_img.append(i + 1)
        continue
    # Pick largest image on page
    best = max(imgs, key=lambda x: len(x.data))
    im = Image.open(io.BytesIO(best.data)).convert('RGB')
    # Check PDF page rotation metadata if any
    rot = int(page.get('/Rotate', 0) or 0)
    if rot:
        im = im.rotate(-rot, expand=True)
    # Match mediabox aspect ratio if image orientation differs from PDF page orientation
    mb_land = float(page.mediabox.width) > float(page.mediabox.height)
    im_land = im.width > im.height
    if mb_land != im_land:
        # Note: keep natural image orientation as stored, record if landscape
        pass
    if im.width > im.height:
        landscape.append((i + 1, im.width, im.height))
    out_p = os.path.join(RAW_DIR, f'pdf_p{i+1:03d}.png')
    im.save(out_p)

print(f'Extracted {total - len(no_img)}/{total} pages to {RAW_DIR}. No-image pages: {no_img}')
print(f'Landscape images ({len(landscape)}): {landscape}')

# Build 10 contact sheets (4 cols x 3 rows = 12 pages per sheet)
files = sorted([f for f in os.listdir(RAW_DIR) if f.endswith('.png')])
cols, rows = 4, 3
per_sheet = cols * rows
tw, th, pad, hh = 520, 740, 16, 34

for s_idx in range(math.ceil(len(files) / per_sheet)):
    batch = files[s_idx * per_sheet : (s_idx + 1) * per_sheet]
    W = cols * (tw + pad) + pad
    H = rows * (th + hh + pad) + pad
    canvas = Image.new('RGB', (W, H), (235, 235, 235))
    draw = ImageDraw.Draw(canvas)
    for idx, fname in enumerate(batch):
        r, c = idx // cols, idx % cols
        x0, y0 = pad + c * (tw + pad), pad + r * (th + hh + pad)
        draw.rectangle([x0, y0, x0 + tw, y0 + hh], fill=(30, 30, 30))
        draw.text((x0 + 10, y0 + 8), fname.replace('.png', ''), fill=(255, 220, 80))
        im = Image.open(os.path.join(RAW_DIR, fname)).convert('RGB')
        im.thumbnail((tw, th), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0 + (tw - im.width) // 2, y0 + hh + (th - im.height) // 2))
    canvas.save(os.path.join(SHEET_DIR, f'sheet_{s_idx+1:02d}.jpg'), quality=88)

print(f'Created {math.ceil(len(files) / per_sheet)} contact sheets in {SHEET_DIR}')
