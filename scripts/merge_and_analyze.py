import os
import re
import json
from collections import defaultdict

DATA_DIR = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader\data'

all_pages = []
all_chars = []
all_bgs = []

for i in range(1, 6):
    path = os.path.join(DATA_DIR, f'chunk_{i}.json')
    with open(path, 'r', encoding='utf-8') as f:
        d = json.load(f)
    all_pages.extend(d['pages'])
    all_chars.extend(d.get('characters_found', []))
    all_bgs.extend(d.get('backgrounds_found', []))

all_pages.sort(key=lambda x: x['book_page'])
page_nums = [p['book_page'] for p in all_pages]
assert page_nums == list(range(1, 114)), f"Page mismatch! len={len(page_nums)}"

with open(os.path.join(DATA_DIR, 'page_order_map.json'), 'r', encoding='utf-8') as f:
    pmap = {r['book_page']: r for r in json.load(f)['pages']}

for p in all_pages:
    bp = p['book_page']
    p['pdf_page'] = pmap[bp]['pdf_page']
    p['swapped'] = pmap[bp]['swapped']
    p['rotation_ccw'] = pmap[bp]['rotation_ccw']
    p['scan_file'] = pmap[bp]['file']

book_path = os.path.join(DATA_DIR, 'book_text.json')
with open(book_path, 'w', encoding='utf-8') as f:
    json.dump({
        'title': 'Magic Tree House Fact Tracker: Pirates',
        'authors': ['Will Osborne', 'Mary Pope Osborne'],
        'illustrator': 'Sal Murdocca',
        'total_pages': len(all_pages),
        'pages': all_pages,
    }, f, ensure_ascii=False, indent=2)


def split_sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'\*0-9])', text)
    return [s.strip() for s in parts if s.strip()]


body_sentences = []
sidebar_sentences = []
empty_art_pages = []
chapter_counts = defaultdict(int)

for p in all_pages:
    bp = p['book_page']
    if 10 <= bp <= 105:
        ch = p.get('chapter', '')
        p_sents = 0
        for para in p.get('body_paragraphs', []):
            for s in split_sentences(para):
                body_sentences.append({'book_page': bp, 'chapter': ch, 'text': s})
                chapter_counts[ch] += 1
                p_sents += 1
        if p_sents == 0:
            empty_art_pages.append((bp, p.get('page_type', ''), p.get('illustration_notes', '')[:70]))
        for sb in p.get('sidebars', []):
            txt = sb.get('text', '') if isinstance(sb, dict) else str(sb)
            for s in split_sentences(txt):
                sidebar_sentences.append({'book_page': bp, 'chapter': ch, 'text': s})

print(f'Merged {len(all_pages)} pages -> {book_path}')
print(f'Main body sentences (pp. 10-105): {len(body_sentences)}')
print(f'Full-page illustration/diagram pages (pp. 10-105 with 0 body sentences): {len(empty_art_pages)}')
for bp, pt, note in empty_art_pages:
    print(f'  p.{bp:03d} ({pt}): {note}')
print(f'Sidebar/margin note sentences (pp. 10-105): {len(sidebar_sentences)}')
print('\nBy chapter (main body):')
for ch, cnt in chapter_counts.items():
    print(f'  {ch}: {cnt}')
print(f'\nRaw character entries ({len(all_chars)}):')
for c in all_chars:
    print(f"  - {c.get('name')} | {c.get('role')} | pp. {c.get('pages')}")
print(f'\nRaw background entries ({len(all_bgs)}):')
for b in all_bgs:
    print(f"  - {b.get('name')} | {b.get('description', '')[:70]} | pp. {b.get('pages')}")
