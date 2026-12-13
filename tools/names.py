#!/usr/bin/env python3
"""Write names/<folder>.json: for each system, which dump's art a game's title leads to.

Art is filed by a dump's checksum, so a patched rom (a fan translation, a hack of one game's
text) finds nothing: its checksum is its own. slotPlus then looks the game up by the title in
its file name, here. Each file maps a title's key to the regions it was released in and, for
each, the checksum of a dump of it that has art in index.json:

    {"mother": {"Japan": "9C4A0CE5"}, "megaman2": {"USA": "0FCFC04D", "Europe": "A6638CBA"}}

A title's key is the name up to its first bracket, without a leading or trailing article, in
lower case, letters and digits only (`title_key`; slotPlus has the same rule in
crates/slot/src/art/names.rs). The harvest workflow runs this after each harvest.

    tools/names.py                 every system
    tools/names.py --systems NES   one folder
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harvest  # noqa: E402

ARTICLES = ('the', 'a', 'an')


def title_key(name):
    title = re.split(r'\s*[(\[]', name, maxsplit=1)[0].strip().lower()
    for article in ARTICLES:
        if title.endswith(', ' + article):
            title = title[:-len(article) - 2]
        # "Legend of Zelda, The - A Link to the Past": the article sits before the subtitle.
        title = title.replace(f', {article} - ', ' - ')
        if title.startswith(article + ' '):
            title = title[len(article) + 1:]
    return ''.join(ch for ch in title if ch.isalnum())


def region_of(name):
    """The first bracket of a No-Intro name: "USA", "Japan", "USA, Europe"."""
    m = re.search(r'\(([^)]*)\)', name)
    return m.group(1) if m else ''


def names_for(entries, index):
    """Title key to {region: checksum}, from a dat's entries, for dumps that have art. The first
    dump listed for a title and region wins (No-Intro lists the first release before its
    revisions), unless a later one has a label where it has only a logo."""
    out = {}
    for crc, (name, _, _) in entries.items():
        art = index.get(crc)
        if not art or not (art.get('support-texture') or art.get('wheel')):
            continue
        key = title_key(name)
        if not key:
            continue
        regions = out.setdefault(key, {})
        region = region_of(name)
        have = regions.get(region)
        if have is None or (art.get('support-texture') and not index[have].get('support-texture')):
            regions[region] = crc
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--systems', help='card folders, comma separated (default: all)')
    ap.add_argument('--out', default=str(harvest.ROOT))
    args = ap.parse_args()
    out = Path(args.out)
    index = json.loads((out / 'index.json').read_text())
    asked = set(args.systems.split(',')) if args.systems else None
    folders = {}
    for folder, dat, _ in harvest.SYSTEMS:
        if asked and folder not in asked:
            continue
        try:
            entries = harvest.dat_entries(dat)
        except Exception as e:  # a database that is missing today leaves the last file in place
            print(f'{dat}: {e}; passed over')
            folders[folder] = None
            continue
        if folders.get(folder, {}) is None:
            continue
        merged = folders.setdefault(folder, {})
        for key, regions in names_for(entries, index).items():
            for region, crc in regions.items():
                merged.setdefault(key, {}).setdefault(region, crc)
    (out / 'names').mkdir(exist_ok=True)
    for folder, names in folders.items():
        if names is None:
            continue
        path = out / 'names' / f'{folder}.json'
        path.write_text(json.dumps(dict(sorted(names.items())), separators=(',', ':'),
                                   ensure_ascii=False, sort_keys=True) + '\n')
        print(f'{folder}: {len(names)} titles')


if __name__ == '__main__':
    main()
