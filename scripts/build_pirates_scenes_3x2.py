import os
import re
import json
import math
import shutil

PROJ = r'C:\Users\고보민\.gemini\antigravity\scratch\pirates-reader'
DATA_DIR = os.path.join(PROJ, 'data')
ASIDE_PWD = r'C:\Users\고보민\.aside\u\0\sessions\2026-12-28_M3WDq34jEanMtEOk'

with open(os.path.join(DATA_DIR, 'book_text.json'), 'r', encoding='utf-8') as f:
    book = json.load(f)

CAMERA_POOL = [
    ("low_angle_heroic", "dramatic low-angle heroic shot looking upward"),
    ("wide_panoramic", "sweeping wide panoramic establishing shot"),
    ("extreme_closeup_macro", "intimate extreme close-up macro detail shot with shallow depth of field"),
    ("over_the_shoulder", "cinematic over-the-shoulder (OTS) perspective shot"),
    ("high_angle_overhead", "elevated high-angle bird's-eye shot looking down"),
    ("dynamic_diagonal_action", "dynamic diagonal action-tracking shot with kinetic energy"),
    ("backlit_silhouette", "atmospheric backlit rim-lit silhouette shot"),
    ("medium_three_quarter", "cinematic medium three-quarter character-in-environment shot"),
]
CAMERA_DESC = dict(CAMERA_POOL)

CHAR_SHORT = {
    'jack': 'Jack (8yo boy, round tortoiseshell glasses, sky-blue striped polo, khaki shorts, tan backpack)',
    'annie': 'Annie (7yo girl, wavy blonde pigtails, coral-peach tee, denim shorts, straw sun-hat on back)',
    'blackbeard': 'Blackbeard (towering pirate captain, massive black beard with smoldering hemp cords, dark 1710s wool coat, tricorne)',
    'black_bart': 'Black Bart (tall clean-shaven Welsh pirate captain, crimson damask waistcoat, plumed tricorne, gold chain)',
    'captain_kidd': 'Captain William Kidd (weathered Scottish captain, navy wool 1690s coat, white cravat, tricorne)',
    'henry_morgan': 'Sir Henry Morgan (broad-shouldered Welsh buccaneer, 1670s tan leather buff coat, crimson sash, wide felt hat)',
    'long_ben': 'Long Ben (tall lean English pirate, faded indigo sailor jacket, dark cloth head bandana, canvas slops)',
    'calico_jack': 'Calico Jack (rakish captain, colorful patterned Indian calico waistcoat, striped breeches, tricorne)',
    'anne_bonny': 'Anne Bonny (fierce red-haired Irish female pirate in men\'s linen shirt, dark waistcoat, head kerchief)',
    'mary_read': 'Mary Read (weathered English female pirate in olive-brown sailor jacket, dark cap, canvas trousers)',
    'sir_francis_drake': 'Sir Francis Drake (Elizabethan captain, auburn pointed beard, dark quilted doublet, white Tudor ruff collar)',
    'queen_elizabeth_i': 'Queen Elizabeth I (regal Tudor queen, pearl headdress, crimson-and-gold brocade gown, tall lace ruff)',
    'christopher_columbus': 'Christopher Columbus (1492 explorer, dark burgundy wool mariner coat, soft velvet cap)',
    'cheng_i_sao': 'Cheng I Sao (commanding Chinese female pirate admiral, dark-indigo-and-crimson Qing jacket left-over-right)',
    'cheng_chih_lung': 'Cheng Chih-lung (17th-century Chinese pirate commander, dark teal Ming robe left-over-right, studded vest)',
    'barbary_corsair': 'Barbary corsair (North African sailor, wrapped cream turban, embroidered vest, crimson sash)',
    'viking_raider': 'Norse Viking raider (braided beard, HORNLESS iron spangenhelm helmet, rust-red wool tunic, round wooden shield)',
    'julius_caesar': 'Young Julius Caesar (Roman noble, off-white wool tunic with purple stripes, draped mantle)',
    'pompey_the_great': 'Roman General Pompey (bronze muscled cuirass, crimson military cloak, cropped graying hair)',
    'ancient_greek_pirate': 'Ancient Greek sea raider (sun-bronzed sailor, weathered ochre linen chiton tunic, leather sandals)',
    'caribbean_buccaneer': 'Caribbean buccaneer (sun-baked 1660s outlaw, patched animal-hide vest, rough linen shirt, BAREFOOT)',
    'pirate_quartermaster_crew': 'Golden Age pirate sailor (dark wool roundabout jacket, striped linen shirt, canvas slops, cloth kerchief)',
    'british_navy_officer': 'British Royal Navy officer (deep navy-blue wool uniform coat with white lapels, brass buttons, tricorne)',
    'undersea_diver_explorer': 'modern maritime archaeologist diver (black-navy neoprene scuba wetsuit, yellow air tank, underwater flashlight)',
}

BG_SHORT = {
    'bg_greek_mediterranean_galley': 'sunlit rocky Aegean coast with wooden ancient Greek oared galley',
    'bg_viking_coast_longboat': 'misty northern European rocky beach with clinker-built Viking dragon-prow longboats',
    'bg_barbary_coast_galley': 'North African stone fortress harbor with lateen-rigged Barbary corsair galley',
    'bg_south_china_sea_junks': 'misty South China Sea waters with multi-masted wooden Chinese junks',
    'bg_columbus_caravel_caribbean': 'weathered oak deck of a 1492 Spanish caravel approaching green Caribbean islands',
    'bg_buccaneer_island_camp': 'palm-fringed Caribbean cove with dugout canoes and smoky green-wood boucan grill',
    'bg_tudor_palace_hall': 'grand oak-paneled Elizabethan Tudor palace hall with leaded-glass windows',
    'bg_pirate_ship_deck_rigging': 'salt-bleached oak deck of an 18th-century pirate ship with hemp rigging and cannons',
    'bg_sailing_ships_open_sea': 'open sunlit Atlantic sea with swift wooden sloops, schooners, and barques under sail',
    'bg_buccaneer_tavern_port_royal': 'dimly lit Port Royal stone harbor tavern with oak barrels and tallow candles',
    'bg_english_courtroom_1701': 'solemn oak-paneled 1701 London maritime courtroom with high arched windows',
    'bg_caribbean_beach_anchored': 'golden sandy Caribbean beach with coconut palms and pirate sloop anchored offshore',
    'bg_below_deck_hammocks': 'cramped wooden berth deck below deck with swaying canvas hammocks and swinging lantern',
    'bg_deserted_marooning_island': 'tiny barren sun-scorched coral island surrounded by endless empty blue ocean',
    'bg_treasure_hold_booty': 'timbered ship stern cabin with Spanish gold doubloons, silver pieces of eight, and medicine chest',
    'bg_ocean_floor_shipwreck': 'sun-dappled Atlantic ocean floor with barnacle-encrusted sunken pirate shipwreck timbers and bronze bell',
    'bg_sea_battle_boarding': 'two wooden sailing ships locked side-by-side by grappling hooks amid dramatic white cannon smoke',
    'bg_british_man_of_war': 'towering multi-deck British Royal Navy man-of-war warship with rows of cannon gunports',
    'bg_steamship_19c_ocean': 'choppy 19th-century ocean with a paddle-wheel naval steamship trailing dark coal smoke',
    'bg_maritime_museum_adventure': 'sunlit maritime museum gallery with model sailing ships and dramatic misty pirate cliffs',
}

SANITIZE_RULES = [
    (r'\bmurderers?\b', 'notorious outlaws'),
    (r'\bhanged\b', 'sentenced by maritime court'),
    (r'\bkidnappers?\b', 'sea raiders'),
    (r'\bkidnap(ped)?\b', 'captured'),
    (r'\bkill(ed|ing|s)?\b', 'defeated in naval conflict'),
    (r'\bbloody\b', 'fierce historical'),
    (r'\bdead\b', 'quiet'),
    (r'\bdeath\b', 'severe maritime penalty'),
    (r'\bdie(d)?\b', 'perished at sea'),
    (r'\bstarve\b', 'endure harsh isolation'),
    (r'\bdrown\b', 'face the rising tide'),
    (r'\btake his own life\b', 'survive alone on the shore'),
    (r'\bwhipped or shot\b', 'given strict shipboard discipline'),
    (r'\bshot\b', 'fired a warning volley'),
    (r'\bshoot(ing)?\b', 'aiming'),
    (r'\bslaves?\b', 'captive laborers'),
    (r'\bsmoke bombs?\b', 'tar-smoke signal pots'),
    (r'\bviolence\b', 'fierce danger'),
    (r'\bcruel(ty)?\b', 'harsh'),
    (r'\bcut through\b', 'sever'),
    (r'\bsmash down\b', 'force open'),
    (r'\bblindfolded\b', 'standing at the rail'),
    (r'\bwalk(ed|ing)? the plank\b', 'facing a legendary shipboard plank myth'),
    (r'\bsteal(ing)?\b', 'seizing'),
    (r'\bstolen\b', 'captured'),
    (r'\brob(bed|bers|bing)?\b', 'raided'),
    (r'\battack(ed|ing|s)?\b', 'engaged'),
    (r'\bweapon(s)?\b', 'historical naval gear'),
    (r'\bgun(s)?\b', 'historical flintlock'),
    (r'\bpistol(s)?\b', 'antique flintlock'),
    (r'\bdagger(s)?\b', 'sailor utility knife'),
    (r'\bknife|knives\b', 'sailor blade'),
    (r'\bax(es)?\b', 'boarding hatchet'),
    (r'\bfire(d|s)?\b', 'discharged'),
]

# 17 full-page illustration/diagram scenes so ZERO pages in pp. 10-105 are empty
FULLPAGE_SCENES = {
    12: ("Four legendary Golden Age pirates gathered around an overflowing wooden treasure chest and oak barrels.", ['pirate_quartermaster_crew', 'blackbeard'], 'bg_treasure_hold_booty'),
    24: ("An antique nautical world map spanning the Americas, Atlantic Ocean, Europe, and Africa charting the voyages of early pirates.", ['jack', 'annie'], 'bg_maritime_museum_adventure'),
    25: ("A historical maritime chart of the Mediterranean, Indian Ocean, and South China Sea tracing Viking, Barbary, and Far East sea routes.", ['cheng_chih_lung', 'barbary_corsair'], 'bg_south_china_sea_junks'),
    26: ("Christopher Columbus stands at the wooden rail of his 1492 caravel peering across the sunlit ocean toward the New World.", ['christopher_columbus'], 'bg_columbus_caravel_caribbean'),
    36: ("From the rigging of a Golden Age pirate ship, a lookout watches three multi-masted sailing vessels crossing the open sea.", ['pirate_quartermaster_crew'], 'bg_pirate_ship_deck_rigging'),
    40: ("Inside a grand Tudor palace hall, Queen Elizabeth I knights Sir Francis Drake beside a wooden treasure chest.", ['queen_elizabeth_i', 'sir_francis_drake'], 'bg_tudor_palace_hall'),
    46: ("Long Ben stands proudly on the deck of his pirate ship as his crew hauls heavy treasure chests up from the hold.", ['long_ben', 'pirate_quartermaster_crew'], 'bg_pirate_ship_deck_rigging'),
    52: ("Blackbeard stands at the smoky wooden rail of his ship with smoldering hemp cords braided into his wild black beard.", ['blackbeard'], 'bg_sea_battle_boarding'),
    54: ("An ancient Greek oared galley with a striped square sail glides across the bright blue Aegean Sea.", ['ancient_greek_pirate'], 'bg_greek_mediterranean_galley'),
    61: ("Jack and Annie stand beside a giant iron anchor comparing sloops, schooners, brigantines, and barques.", ['jack', 'annie'], 'bg_sailing_ships_open_sea'),
    62: ("Close structural view of a Golden Age pirate sailing ship's tall mast, wooden yardarm, and heavy oak rudder.", ['pirate_quartermaster_crew'], 'bg_pirate_ship_deck_rigging'),
    63: ("Sweeping view of a wooden pirate ship's billowing canvas sails, high crow's nest, bowsprit, rigging, upper deck, hull, and cannons.", ['pirate_quartermaster_crew'], 'bg_sailing_ships_open_sea'),
    64: ("A bearded pirate captain sits on an oak barrel on deck reading the ship's Articles aloud to his attentive crew.", ['blackbeard', 'pirate_quartermaster_crew'], 'bg_pirate_ship_deck_rigging'),
    76: ("Five Golden Age pirates crowd around a dimly lit timbered hold examining gold coins, goblets, and captured treasure.", ['pirate_quartermaster_crew'], 'bg_treasure_hold_booty'),
    86: ("Two sailing ships lock side-by-side amid billowing sea-battle smoke as crews scramble across the wooden decks and rigging.", ['pirate_quartermaster_crew', 'british_navy_officer'], 'bg_sea_battle_boarding'),
    97: ("A towering multi-deck British Royal Navy man-of-war warship sails majestically across choppy ocean waters.", ['british_navy_officer'], 'bg_british_man_of_war'),
    100: ("British Royal Navy sailors clash with North African Barbary corsairs on a smoke-filled wooden ship deck in 1816.", ['british_navy_officer', 'barbary_corsair'], 'bg_barbary_coast_galley'),
}


def split_sentences(text):
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'\*0-9])', text)
    return [s.strip() for s in parts if s.strip()]


def detect_chars(text, bp):
    t = text.lower()
    found = []
    rules = [
        ('jack', ['jack', 'our ', 'we ', 'us ']),
        ('annie', ['annie']),
        ('blackbeard', ['blackbeard', 'edward teach', "queen anne's revenge"]),
        ('black_bart', ['black bart', 'bartholomew roberts', 'roberts']),
        ('captain_kidd', ['kidd', 'william kidd']),
        ('henry_morgan', ['henry morgan', 'morgan']),
        ('long_ben', ['long ben', 'henry avery', 'avery']),
        ('calico_jack', ['calico jack', 'rackham']),
        ('anne_bonny', ['anne bonny', 'anne']),
        ('mary_read', ['mary read', 'mary']),
        ('sir_francis_drake', ['drake', 'sea dogs']),
        ('queen_elizabeth_i', ['elizabeth']),
        ('christopher_columbus', ['columbus']),
        ('cheng_i_sao', ['cheng i sao']),
        ('cheng_chih_lung', ['cheng chih-lung']),
        ('barbary_corsair', ['barbary', 'corsair']),
        ('viking_raider', ['viking', 'longboat', 'norway', 'norse']),
        ('julius_caesar', ['caesar']),
        ('pompey_the_great', ['pompey']),
        ('ancient_greek_pirate', ['greek', 'greece', 'dionysus']),
        ('caribbean_buccaneer', ['buccaneer', 'boucan']),
        ('british_navy_officer', ['british navy', 'royal navy', 'men-of-war', 'man-of-war', 'steamship', 'virginia', 'court']),
        ('undersea_diver_explorer', ['clifford', 'diver', 'whydah', '1984', '1996', 'research team']),
        ('pirate_quartermaster_crew', ['pirate', 'quartermaster', 'captain', 'crew', 'sailor', 'maroon', 'cutlass', 'flintlock', 'musket', 'cannon', 'booty', 'flag']),
    ]
    for cid, kws in rules:
        if any(kw in t for kw in kws) and cid not in found:
            found.append(cid)
    if not found:
        if bp in (10, 11):
            found = ['jack', 'annie']
        else:
            found = ['pirate_quartermaster_crew']
    return found[:2]


def detect_bg(text, bp):
    t = text.lower()
    if any(k in t for k in ['greek', 'greece', 'dionysus', 'caesar', 'pompey']) or bp in (15, 16, 17, 54):
        return 'bg_greek_mediterranean_galley'
    if any(k in t for k in ['viking', 'longboat']) or bp in (18, 19):
        return 'bg_viking_coast_longboat'
    if any(k in t for k in ['barbary', 'corsair']) or bp in (20, 56, 100):
        return 'bg_barbary_coast_galley'
    if any(k in t for k in ['cheng', 'china', 'far east', 'junk', 'asian']) or bp in (21, 22):
        return 'bg_south_china_sea_junks'
    if any(k in t for k in ['columbus', 'western hemisphere', 'new world']) or bp in (26, 27, 28):
        return 'bg_columbus_caravel_caribbean'
    if any(k in t for k in ['boucan', 'barbecue', 'canoes', 'buccaneer']) and bp <= 35:
        return 'bg_buccaneer_island_camp'
    if any(k in t for k in ['elizabeth', 'knighted', 'letter of marque', 'letters of marque', 'rulers']) or bp in (32, 33, 40, 41):
        return 'bg_tudor_palace_hall'
    if bp in (42, 43):
        return 'bg_buccaneer_tavern_port_royal'
    if any(k in t for k in ['trial', 'guilty', 'court', 'prison']) or bp in (44, 45):
        return 'bg_english_courtroom_1701'
    if any(k in t for k in ['hammock', 'hardtack', 'scurvy', 'below deck']) or bp in (70, 74, 75):
        return 'bg_below_deck_hammocks'
    if any(k in t for k in ['maroon', 'deserted island']) or bp == 73:
        return 'bg_deserted_marooning_island'
    if any(k in t for k in ['whydah', 'clifford', 'diver', 'sunken', 'undersea', '1984', '1996']) or bp in (83, 84, 85):
        return 'bg_ocean_floor_shipwreck'
    if any(k in t for k in ['booty', 'doubloon', 'pieces of eight', 'medicine', 'sharing']) or bp in (76, 77, 78, 79, 80, 81):
        return 'bg_treasure_hold_booty'
    if any(k in t for k in ['buried', 'secret island']) or bp in (50, 51, 82):
        return 'bg_caribbean_beach_anchored'
    if any(k in t for k in ['man-of-war', 'men-of-war']) or bp in (96, 97):
        return 'bg_british_man_of_war'
    if any(k in t for k in ['steamship', 'paddle']) or bp == 102:
        return 'bg_steamship_19c_ocean'
    if any(k in t for k in ['treasure island', 'peter pan', 'hook', 'museum', 'stories']) or bp >= 103:
        return 'bg_maritime_museum_adventure'
    if bp in (57, 58, 59, 60, 61):
        return 'bg_sailing_ships_open_sea'
    if bp in (86, 87, 88, 89, 90, 91, 92, 93, 94, 95):
        return 'bg_sea_battle_boarding'
    return 'bg_pirate_ship_deck_rigging'


def pick_angle(text, prev_angle, used_in_sheet):
    t = text.lower()
    prefs = []
    if any(k in t for k in ['coin', 'doubloon', 'gold', 'silver', 'compass', 'medicine', 'hardtack', 'cutlass', 'dagger', 'flintlock', 'musket', 'ax', 'flag', 'jolly roger', 'bell', 'map', 'scroll', 'beard']):
        prefs.append('extreme_closeup_macro')
    if any(k in t for k in ['attack', 'battle', 'fight', 'jump', 'climb', 'charge', 'cannon', 'smoke', 'grappling', 'storm', 'chase', 'fast', 'speed', 'escape']):
        prefs.append('dynamic_diagonal_action')
    if any(k in t for k in ['mast', 'sail', 'man-of-war', 'queen', 'captain', 'blackbeard', 'emperor', 'tall', 'huge', 'towering']):
        prefs.append('low_angle_heroic')
    if any(k in t for k in ['night', 'dark', 'secret', 'buried', 'sunken', 'undersea', 'scary', 'fear', 'deserted']):
        prefs.append('backlit_silhouette')
    if any(k in t for k in ['ocean', 'sea', 'island', 'coast', 'fleet', 'world', 'caribbean', '1,000', '70,000', '400 ships']):
        prefs.append('wide_panoramic')
    if any(k in t for k in ['deck', 'canoe', 'galley', 'oar', 'plank', 'rigging', 'crow', 'diver']):
        prefs.append('high_angle_overhead')
    if any(k in t for k in ['vote', 'rule', 'article', 'quartermaster', 'trial', 'king', 'governor', 'helmsman']):
        prefs.append('over_the_shoulder')

    for code, _ in CAMERA_POOL:
        if code not in prefs:
            prefs.append(code)
    for code in prefs:
        if code != prev_angle and code not in used_in_sheet:
            return code
    for code in prefs:
        if code != prev_angle:
            return code
    return CAMERA_POOL[0][0]


scenes = []
prev_angle = None
sheet_used = set()

for p in book['pages']:
    bp = p['book_page']
    if not (10 <= bp <= 105):
        continue
    ch = p.get('chapter', '')
    p_sents = []
    for para in p.get('body_paragraphs', []):
        p_sents.extend(split_sentences(para))

    if p_sents:
        for sent in p_sents:
            idx = len(scenes)
            if idx % 6 == 0:
                sheet_used = set()
            ang = pick_angle(sent, prev_angle, sheet_used)
            assert ang != prev_angle
            prev_angle = ang
            sheet_used.add(ang)
            sid = f"s{idx+1:03d}"
            scenes.append({
                'scene_id': sid,
                'index': idx + 1,
                'book_page': bp,
                'chapter': ch,
                'text': sent,
                'characters': detect_chars(sent, bp),
                'background': detect_bg(sent, bp),
                'camera_angle': ang,
                'camera_desc': CAMERA_DESC[ang],
                'image': f"assets/scenes/{sid}.jpg",
            })
    elif bp in FULLPAGE_SCENES:
        ftxt, fcids, fbg = FULLPAGE_SCENES[bp]
        idx = len(scenes)
        if idx % 6 == 0:
            sheet_used = set()
        ang = pick_angle(ftxt, prev_angle, sheet_used)
        assert ang != prev_angle
        prev_angle = ang
        sheet_used.add(ang)
        sid = f"s{idx+1:03d}"
        scenes.append({
            'scene_id': sid,
            'index': idx + 1,
            'book_page': bp,
            'chapter': ch,
            'text': ftxt,
            'characters': fcids,
            'background': fbg,
            'camera_angle': ang,
            'camera_desc': CAMERA_DESC[ang],
            'image': f"assets/scenes/{sid}.jpg",
        })

# Verify 0 consecutive duplicates and 0 empty pages in pp. 10..105
for i in range(1, len(scenes)):
    assert scenes[i]['camera_angle'] != scenes[i - 1]['camera_angle']
covered_pages = set(s['book_page'] for s in scenes)
missing_pages = [bp for bp in range(10, 106) if bp not in covered_pages]
assert not missing_pages, f"Empty pages: {missing_pages}"

with open(os.path.join(DATA_DIR, 'scenes.json'), 'w', encoding='utf-8') as f:
    json.dump({'total_scenes': len(scenes), 'scenes': scenes}, f, ensure_ascii=False, indent=2)

# Build 84 sheets of 3x2 (6 panels/sheet, left 84% + right 16% pure-white watermark margin)
panel_labels = [
    "Panel 1 (Top-Left square)",
    "Panel 2 (Top-Center square)",
    "Panel 3 (Top-Right square)",
    "Panel 4 (Bottom-Left square)",
    "Panel 5 (Bottom-Center square)",
    "Panel 6 (Bottom-Right square)",
]

sheets = []
num_sheets = math.ceil(len(scenes) / 6)
for si in range(num_sheets):
    chunk = scenes[si * 6 : (si + 1) * 6]
    p_descs = []
    sids = []
    for pi in range(6):
        if pi < len(chunk):
            sc = chunk[pi]
            sids.append(sc['scene_id'])
            c_txt = " & ".join(CHAR_SHORT[c] for c in sc['characters'])
            bg_txt = BG_SHORT[sc['background']]
            clean_sent = sc['text'].replace('*', '')
            p_descs.append(
                f"{panel_labels[pi]} [{sc['camera_desc']}]: Depict \"{clean_sent}\" featuring {c_txt} in {bg_txt}."
            )
        else:
            p_descs.append(
                f"{panel_labels[pi]} [sweeping wide panoramic shot]: Sunlit Caribbean wooden sailing ship under full canvas sails on deep blue ocean."
            )
    prompt = (
        "16:9 horizontal layout strictly divided into TWO regions: "
        "LEFT 84% of the canvas is a clean 3-column by 2-row (3x2) grid of SIX EQUAL 1:1 SQUARE photorealistic 35mm Kodak film stills "
        "separated by crisp thin pure-white (#FFFFFF) grid lines; "
        "RIGHT 16% of the canvas is COMPLETELY BLANK SOLID PURE WHITE (#FFFFFF) empty vertical margin with nothing in it. "
        "Zero text, zero labels, zero captions, zero borders, zero watermarks inside the 6 squares. "
        "Strict maritime historical accuracy: authentic 17th-18th century sailor clothes, hornless Viking helmets, authentic period sailing ships, no cartoon eye-patches or modern items. "
        + " ".join(p_descs)
    )
    for pat, rep in SANITIZE_RULES:
        prompt = re.sub(pat, rep, prompt, flags=re.IGNORECASE)

    sheets.append({
        'sheet_id': f"sheet3x2_{si+1:03d}",
        'sheet_index': si + 1,
        'scene_ids': sids,
        'angles': [sc['camera_angle'] for sc in chunk],
        'prompt': prompt,
    })

out_sheets = os.path.join(DATA_DIR, 'scene_sheets_3x2.json')
with open(out_sheets, 'w', encoding='utf-8') as f:
    json.dump({'total_sheets': len(sheets), 'total_scenes': len(scenes), 'sheets': sheets}, f, ensure_ascii=False, indent=2)

if os.path.exists(ASIDE_PWD):
    shutil.copy2(out_sheets, os.path.join(ASIDE_PWD, 'scene_sheets_3x2.json'))

print(f"Built {len(scenes)} Pirates scenes (0 consecutive duplicate angles, 0 empty pages in pp. 10-105!)")
print(f"Built {len(sheets)} 3x2 sheets -> staged to Aside pwd!")
