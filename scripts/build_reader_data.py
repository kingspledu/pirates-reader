import os
import json
from PIL import Image

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader'
DATA_DIR = os.path.join(PROJ, 'data')
FIXED_SCANS = os.path.join(PROJ, 'scans_fixed')
WEB_SCANS = os.path.join(PROJ, 'assets', 'scans')
os.makedirs(WEB_SCANS, exist_ok=True)

with open(os.path.join(DATA_DIR, 'book_text.json'), 'r', encoding='utf-8') as f:
    book = json.load(f)
with open(os.path.join(DATA_DIR, 'scenes.json'), 'r', encoding='utf-8') as f:
    scenes = json.load(f)['scenes']

# 1. Compact web scan thumbnails (520px wide JPEG quality 72)
scan_bytes = 0
for bp in range(1, 114):
    src = os.path.join(FIXED_SCANS, f'book_p{bp:03d}.png')
    dst = os.path.join(WEB_SCANS, f'book_p{bp:03d}.jpg')
    if os.path.exists(src) and not os.path.exists(dst):
        im = Image.open(src).convert('RGB')
        if im.width > 520:
            nh = int(im.height * (520 / im.width))
            im = im.resize((520, nh), Image.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=72, optimize=True)
    if os.path.exists(dst):
        scan_bytes += os.path.getsize(dst)

toc = [
    {"title": "Dear Readers (Jack & Annie)", "page": 10},
    {"title": "1. The First Pirates", "page": 13},
    {"title": "2. New World Pirates", "page": 27},
    {"title": "3. The Golden Age of Pirates", "page": 37},
    {"title": "4. Pirate Ships", "page": 55},
    {"title": "5. A Pirate's Life", "page": 65},
    {"title": "6. Pirate Treasure", "page": 77},
    {"title": "7. Pirate Attack!", "page": 87},
    {"title": "8. Piracy After the Golden Age", "page": 101},
    {"title": "Doing More Research", "page": 106},
]

pages_compact = [{
    'book_page': p['book_page'],
    'pdf_page': p['pdf_page'],
    'swapped': p['swapped'],
    'rotation_ccw': p['rotation_ccw'],
    'chapter': p.get('chapter', ''),
    'page_type': p.get('page_type', 'body'),
    'headings': p.get('headings', []),
    'body_paragraphs': p.get('body_paragraphs', []),
    'sidebars': p.get('sidebars', []),
    'captions': p.get('captions', []),
    'scan': f"assets/scans/book_p{p['book_page']:03d}.jpg",
} for p in book['pages']]

with open(os.path.join(DATA_DIR, 'reader_bundle.js'), 'w', encoding='utf-8') as f:
    f.write('window.READER_DATA = ' + json.dumps({
        'title': 'Pirates',
        'subtitle': 'Magic Tree House Fact Tracker (pp. 1–113)',
        'toc': toc,
        'pages': pages_compact,
        'scenes': scenes,
    }, ensure_ascii=False) + ';\n')

vocab = {
    "pirate": ["해적 (바다에서 배와 항구를 습격하던 무법자)", "PYE-rit"],
    "pirates": ["해적들", "PYE-rits"],
    "peirates": ["페이라테스 ('공격자'라는 뜻의 그리스어, pirate의 어원)", "pay-RAH-tays"],
    "outlaws": ["무법자들 (법을 어기고 쫓기는 사람들)", "OWT-lawz"],
    "fleet": ["함대 (한 지휘관 아래 모인 여러 척의 배)", "fleet"],
    "galley": ["갤리선 (긴 노와 돛을 함께 쓰던 고대·중세 군함)", "GAL-ee"],
    "galleys": ["갤리선들", "GAL-eez"],
    "viking": ["바이킹 (노르웨이·스웨덴·덴마크의 북유럽 해상 약탈자)", "VYE-king"],
    "vikings": ["바이킹들", "VYE-kingz"],
    "longboats": ["롱보트 (용머리가 조각된 빠르고 날렵한 바이킹 배)", "LONG-bohts"],
    "corsair": ["코르세어 (북아프리카 바르바리 해안의 해적)", "kor-SAIR"],
    "corsairs": ["코르세어들 (바르바리 해적들)", "kor-SAIRZ"],
    "ransom": ["몸값 (포로를 풀어주는 대가로 요구하는 돈)", "RAN-sum"],
    "junks": ["정크선 (대나무 살을 댄 돛을 단 중국 전통 목조 범선)", "junks"],
    "compass": ["나침반 (고대 중국에서 발명된 항해 방위 기구)", "KUM-pus"],
    "voyage": ["항해 (배를 타고 떠나는 긴 여행)", "VOY-ij"],
    "buccaneer": ["버커니어 (카리브해 섬에서 스페인 보물선을 노리던 해적)", "buk-uh-NEER"],
    "buccaneers": ["버커니어들", "buk-uh-NEERZ"],
    "boucans": ["부칸 (버커니어가 고기를 굽던 나무 훈제 그릴)", "BOO-kahnz"],
    "privateer": ["사략선 해적 (정부 허가장을 받고 적국 배만 공격하던 선장)", "pry-vuh-TEER"],
    "privateers": ["사략선 해적들", "pry-vuh-TEERZ"],
    "marque": ["사략 면허장 (letters of marque: 정부가 내준 합법적 약탈 허가서)", "mark"],
    "calico": ["캘리코 (화려한 무늬가 있는 인도산 면직물)", "KAL-ih-koh"],
    "mast": ["돛대 (배 한가운데 높이 세운 기둥)", "mast"],
    "masts": ["돛대들", "masts"],
    "yardarm": ["활대 (돛을 매달기 위해 돛대에 가로로 건 나무 막대)", "YARD-arm"],
    "yardarms": ["활대들", "YARD-armz"],
    "rigging": ["삭구 (돛과 돛대를 지탱하고 조작하는 배의 밧줄 전체)", "RIG-ing"],
    "rudder": ["방향타 (배의 진행 방향을 조종하는 뒷부분 판)", "RUD-er"],
    "bowsprit": ["선수 사장 (배 앞머리에 비스듬히 뻗은 돛대)", "BOW-sprit"],
    "hull": ["선체 (배의 몸통)", "hul"],
    "sloop": ["슬루프 (돛대가 1개뿐이라 매우 빠르고 민첩한 소형 범선)", "sloop"],
    "sloops": ["슬루프 범선들", "sloops"],
    "schooner": ["스쿠너 (돛대가 2개인 빠른 범선)", "SKOO-ner"],
    "schooners": ["스쿠너 범선들", "SKOO-nerz"],
    "brigantine": ["브리건틴 (돛대가 2개인 빠른 범선)", "BRIG-un-teen"],
    "brigantines": ["브리건틴 범선들", "BRIG-un-teenz"],
    "barque": ["바크 (돛대가 3개 이상이라 대포와 보물을 많이 싣는 대형 범선)", "bark"],
    "barques": ["바크 범선들", "barks"],
    "articles": ["해적 규약 (배 안의 규칙·처벌·보물 분배를 정한 문서)", "AR-tih-kulz"],
    "quartermaster": ["갑판장·보급장교 (보물 분배·식량 배급·규율 집행을 맡던 2인자)", "KWOR-ter-mas-ter"],
    "navigate": ["항해하다, 길을 찾다", "NAV-ih-gayt"],
    "navigated": ["항해했다 (배의 진로를 잡았다)", "NAV-ih-gay-tid"],
    "hardtack": ["하드택 (오래 두고 먹기 위해 딱딱하게 구운 선원용 건빵)", "HARD-tak"],
    "scurvy": ["괴혈병 (비타민 C 부족으로 선원들이 걸리던 무서운 병)", "SKUR-vee"],
    "limeys": ["라이미 (괴혈병 예방용 라임을 먹던 영국 선원들의 별명)", "LYE-meez"],
    "plank": ["널빤지 (walk the plank: 배 밖 널빤지를 걷게 하는 전설 속 처벌)", "plank"],
    "marooning": ["무인도 유기 (규칙을 어긴 해적을 외딴섬에 홀로 버려두는 처벌)", "muh-ROON-ing"],
    "marooned": ["무인도에 버려진", "muh-ROOND"],
    "hammocks": ["해먹 (배 안 천장에 매달아 자는 그물·천 침대)", "HAM-uks"],
    "lubber": ["어설픈 선원, 풋내기 (landlubber의 줄임말)", "LUB-er"],
    "timbers": ["선체 목재, 돛대 (Shiver me timbers!: 맙소사!)", "TIM-berz"],
    "matey": ["동료, 친구 (shipmate의 줄임말)", "MAY-tee"],
    "booty": ["전리품, 노획한 보물", "BOO-tee"],
    "doubloons": ["더블룬 (스페인 금화, 8더블룬이면 일반 선원 1년 치 급여)", "duh-BLOONZ"],
    "reales": ["레알 (스페인 은화 단위, 8레알 = 피스 오브 에이트 1닢)", "ray-AH-layz"],
    "grappling": ["갈고리 (grappling irons: 상대 배 삭구에 걸어 끌어당기는 쇠갈고리)", "GRAP-ling"],
    "cutlass": ["커틀러스 (좁은 갑판에서 쓰기 좋게 만든 짧고 넓은 해적 검)", "KUT-lus"],
    "daggers": ["단검 (숨기기 좋아 해적들이 즐겨 쓴 작은 칼)", "DAG-urz"],
    "flintlocks": ["플린트락 (부싯돌로 불꽃을 내어 1발씩 쏘는 18세기 권총)", "FLINT-loks"],
    "musket": ["머스킷 (사거리가 긴 18세기 전장식 장총)", "MUS-kit"],
    "muskets": ["머스킷 장총들", "MUS-kits"],
    "helmsman": ["조타수 (배의 키를 잡고 방향을 조종하는 선원)", "HELMZ-mun"],
    "cannon": ["대포 (바퀴 달린 나무 포가에 얹어 쏘던 함포)", "KAN-un"],
    "cannons": ["대포들", "KAN-unz"],
    "cannonballs": ["포탄 (돌이나 철로 만든 둥근 대포알)", "KAN-un-bawlz"],
    "jolly": ["졸리 로저 (Jolly Roger: 해골이 그려진 검은 해적 깃발)", "JOL-ee"],
    "steamships": ["증기선 (바람 없이 증기 기관과 외륜으로 달리는 19세기 군함)", "STEEM-ships"],
    "maritime": ["해양의, 바다와 관련된", "MAR-ih-tyme"],
    "treasure": ["보물", "TREZH-er"],
    "captive": ["포로, 붙잡힌 사람", "KAP-tiv"],
    "captives": ["포로들", "KAP-tivz"],
    "anchored": ["닻을 내린", "ANG-kerd"],
}

with open(os.path.join(DATA_DIR, 'vocab_dict.js'), 'w', encoding='utf-8') as f:
    f.write('window.VOCAB_DICT = ' + json.dumps(vocab, ensure_ascii=False) + ';\n')

print(f"Built Pirates reader_bundle.js ({len(pages_compact)}p, {len(scenes)} scenes), vocab_dict.js ({len(vocab)} entries), web scans ({scan_bytes/(1024*1024):.1f} MB)")
