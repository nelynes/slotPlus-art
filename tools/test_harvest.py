"""The harvester's own logic, offline. Run from the repository: python3 -m unittest discover tools"""

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harvest  # noqa: E402
from PIL import Image  # noqa: E402


def png(size, mode='RGB', alpha=255):
    out = io.BytesIO()
    colour = (10, 20, 30) if mode == 'RGB' else (10, 20, 30, alpha)
    Image.new(mode, size, colour).save(out, 'PNG')
    return out.getvalue()


LISTED = [
    {'id': '45', 'noms': {'nom_eu': 'WonderSwan', 'nom_recalbox': 'wswan', 'noms_commun': 'WonderSwan,WS'}},
    {'id': '46', 'noms': {'nom_eu': 'WonderSwan Color', 'nom_retropie': 'wonderswancolor'}},
    {'id': '28', 'noms': {'nom_eu': 'Lynx', 'nom_retropie': 'atarilynx'}},
    {'id': '211', 'noms': {'nom_eu': 'Pokémon mini'}},
    {'id': '21', 'noms': {'nom_eu': 'Game Gear', 'nom_retropie': 'gamegear'}},
    {'id': '25', 'noms': {'nom_eu': 'Neo-Geo Pocket', 'nom_retropie': 'ngp'}},
    {'id': '82', 'noms': {'nom_eu': 'Neo-Geo Pocket Color', 'nom_retropie': 'ngpc'}},
    {'id': '31', 'noms': {'nom_eu': 'PC Engine', 'nom_us': 'TurboGrafx-16', 'nom_retropie': 'pcengine'}},
    {'id': '114', 'noms': {'nom_eu': 'PC Engine CD-Rom', 'nom_us': 'TurboGrafx-CD'}},
    {'id': '15', 'noms': {'nom_eu': 'Nintendo DS', 'nom_retropie': 'nds'}},
    {'id': '106', 'noms': {'nom_eu': 'Nintendo DSi'}},
    {'id': '3', 'noms': {'nom_eu': 'NES', 'nom_jp': 'Famicom', 'nom_retropie': 'nes'}},
    {'id': '107', 'noms': {'nom_eu': 'Famicom Disk System', 'nom_retropie': 'fds'}},
    {'id': '2', 'noms': {'nom_eu': 'Master System', 'nom_jp': 'Mark III', 'nom_retropie': 'mastersystem'}},
    {'id': '4', 'noms': {'nom_eu': 'Super Nintendo', 'nom_jp': 'Super Famicom', 'nom_retropie': 'snes'}},
    {'id': '105', 'noms': {'nom_eu': 'Satellaview', 'nom_retropie': 'satellaview'}},
    {'id': '14', 'noms': {'nom_eu': 'Nintendo 64', 'nom_retropie': 'n64'}},
    {'id': '1', 'noms': {'nom_eu': 'Megadrive', 'nom_us': 'Genesis', 'nom_retropie': 'megadrive'}},
    {'id': '19', 'noms': {'nom_eu': 'Megadrive 32X', 'nom_us': 'Genesis 32X', 'nom_retropie': 'sega32x'}},
    {'id': '20', 'noms': {'nom_eu': 'Mega-CD', 'nom_us': 'Sega CD', 'nom_retropie': 'segacd'}},
]


class ResolveIds(unittest.TestCase):
    def test_each_system_is_found_by_its_names(self):
        ids = harvest.resolve_ids(LISTED, [s for s in harvest.SYSTEMS if s[0] in harvest.DEFAULT_FOLDERS])
        self.assertEqual(ids, {
            'Bandai - WonderSwan': 45, 'Bandai - WonderSwan Color': 46, 'Atari - Lynx': 28,
            'Nintendo - Pokemon Mini': 211,
            'Sega - Game Gear': 21, 'SNK - Neo Geo Pocket': 25, 'SNK - Neo Geo Pocket Color': 82,
            'NEC - PC Engine - TurboGrafx 16': 31, 'Nintendo - Nintendo DS': 15,
            'Nintendo - Nintendo Entertainment System': 3, 'Sega - Master System - Mark III': 2,
            'Nintendo - Family Computer Disk System': 107,
            'Nintendo - Super Nintendo Entertainment System': 4,
            'Nintendo - Satellaview': 105,
            'Nintendo - Nintendo 64': 14,
            'Sega - Mega Drive - Genesis': 1, 'Sega - 32X': 19,
        })

    def test_the_genesis_and_32x_are_passed_over_when_the_list_does_not_name_them(self):
        sega = [s for s in harvest.SYSTEMS if s[0] in ('SMS', 'Genesis', '32X')]
        listed = [s for s in LISTED if s['id'] not in ('1', '19')]
        self.assertEqual(harvest.resolve_ids(listed, sega), {'Sega - Master System - Mark III': 2})

    def test_a_system_with_no_matching_name_stops_the_run(self):
        with self.assertRaises(SystemExit):
            harvest.resolve_ids(LISTED[:1], [('Lynx', 'Atari - Lynx', ['lynx'])])

    def test_the_disk_system_is_passed_over_when_the_list_does_not_name_it(self):
        fds = ('NES', 'Nintendo - Family Computer Disk System', ['famicomdisksystem', 'fds'])
        nes = ('NES', 'Nintendo - Nintendo Entertainment System', ['nes'])
        listed = [s for s in LISTED if s['id'] != '107']
        self.assertEqual(harvest.resolve_ids(listed, [nes, fds]), {'Nintendo - Nintendo Entertainment System': 3})

    def test_a_name_two_systems_share_falls_through_to_the_next(self):
        listed = [{'id': '1', 'noms': {'nom_eu': 'Lynx'}}, {'id': '2', 'noms': {'nom_eu': 'Lynx', 'nom_retropie': 'atarilynx'}}]
        self.assertEqual(harvest.resolve_ids(listed, [('Lynx', 'Atari - Lynx', ['lynx', 'atarilynx'])]), {'Atari - Lynx': 2})


class ParseDat(unittest.TestCase):
    def test_a_genesis_cart_is_kept_under_its_md_dump(self):
        text = '''game (
	name "Sonic The Hedgehog (USA, Europe)"
	rom ( name "Sonic The Hedgehog (USA, Europe).md" size 524288 crc F9394E97 )
)
'''
        self.assertEqual(harvest.parse_dat(text),
                         {'F9394E97': ('Sonic The Hedgehog (USA, Europe)',
                                       'Sonic The Hedgehog (USA, Europe).md', 524288)})

    def test_a_dat_gives_each_dump_its_name_file_and_size(self):
        text = '''clrmamepro (
\tname "Atari - Lynx"
)

game (
\tname "Klax (World)"
\tdescription "Klax (World)"
\trom ( name "Klax (World).lnx" size 131136 crc 006fd398 md5 00 sha1 00 )
)
'''
        self.assertEqual(harvest.parse_dat(text), {'006FD398': ('Klax (World)', 'Klax (World).lnx', 131136)})

    def test_a_headerless_nes_dump_is_left_out(self):
        text = '''game (
\tname "Super Mario Bros. (World)"
\trom ( name "Super Mario Bros. (World).nes" size 40976 crc 393A432F md5 00 sha1 00 )
)
game (
\tname "Super Mario Bros. (World)"
\trom ( name "Super Mario Bros. (World).unh" size 40960 crc D445F698 md5 00 sha1 00 )
)
'''
        self.assertEqual(harvest.parse_dat(text),
                         {'393A432F': ('Super Mario Bros. (World)', 'Super Mario Bros. (World).nes', 40976)})


    def test_an_n64_cart_is_kept_in_z64_order_and_not_byte_swapped(self):
        text = '''game (
	name "Super Mario 64 (USA)"
	rom ( name "Super Mario 64 (USA).z64" size 8388608 crc 3CE60709 )
)
game (
	name "Super Mario 64 (USA)"
	rom ( name "Super Mario 64 (USA).v64" size 8388608 crc 42C43204 )
)
'''
        self.assertEqual(harvest.parse_dat(text),
                         {'3CE60709': ('Super Mario 64 (USA)', 'Super Mario 64 (USA).z64', 8388608)})

    def test_a_disk_is_kept_as_its_fds_and_not_its_quick_disk_image(self):
        text = '''game (
\tname "Metroid (Japan)"
\trom ( name "Metroid (Japan).fds" size 131000 crc 12345678 md5 00 sha1 00 )
)
game (
\tname "Metroid (Japan)"
\trom ( name "Metroid (Japan).qd" size 131072 crc 9ABCDEF0 md5 00 sha1 00 )
)
'''
        self.assertEqual(harvest.parse_dat(text), {'12345678': ('Metroid (Japan)', 'Metroid (Japan).fds', 131000)})


class TodoFor(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def test_art_already_in_the_set_is_never_asked_for(self):
        index = {'AAAA0000': {'support-texture': 'Lynx/support-texture/BBBB1111.png'}}
        self.assertEqual(harvest.todo_for('AAAA0000', ['support-texture', 'wheel'], index, self.root), ['wheel'])

    def test_a_file_on_disk_counts_as_had(self):
        (self.root / 'wheel').mkdir()
        (self.root / 'wheel' / 'AAAA0000.png').write_bytes(b'x')
        self.assertEqual(harvest.todo_for('AAAA0000', ['support-texture', 'wheel'], {}, self.root), ['support-texture'])

    def test_a_dump_asked_about_lately_waits(self):
        asked = {'AAAA0000': '2026-10-01'}
        wanted = ['wheel']
        self.assertEqual(harvest.todo_for('AAAA0000', wanted, {}, self.root, asked, '2026-10-21'), [])
        self.assertEqual(harvest.todo_for('AAAA0000', wanted, {}, self.root, asked, '2026-11-01'), ['wheel'])


class AsPng(unittest.TestCase):
    def test_a_big_scan_is_shrunk_and_kept_opaque(self):
        im = Image.open(io.BytesIO(harvest.as_png(png((1800, 900)), 'support-texture')))
        self.assertEqual((im.size, im.mode), ((600, 300), 'RGB'))

    def test_a_logo_keeps_its_transparency(self):
        im = Image.open(io.BytesIO(harvest.as_png(png((300, 100), 'RGBA', 0), 'wheel')))
        self.assertEqual((im.size, im.mode), ((300, 100), 'RGBA'))

    def test_an_opaque_label_with_an_alpha_channel_is_saved_opaque(self):
        im = Image.open(io.BytesIO(harvest.as_png(png((100, 50), 'RGBA', 255), 'support-texture')))
        self.assertEqual(im.mode, 'RGB')

    def test_a_body_that_is_not_an_image_is_dropped(self):
        self.assertIsNone(harvest.as_png(b'<html>quota</html>' * 20, 'wheel'))


class WriteIndex(unittest.TestCase):
    def test_the_index_is_written_as_add_py_writes_it(self):
        path = Path(tempfile.mkdtemp()) / 'index.json'
        harvest.write_index(path, {'BBBB1111': {'wheel': 'GG/wheel/BBBB1111.png'}, 'AAAA0000': {}})
        self.assertEqual(path.read_text(), json.dumps({'AAAA0000': {}, 'BBBB1111': {'wheel': 'GG/wheel/BBBB1111.png'}}, indent=1) + '\n')


class RegionsFor(unittest.TestCase):
    def test_a_dump_prefers_its_own_region(self):
        self.assertEqual(harvest.regions_for('Klax (World)'), ('wor', 'us', 'eu', 'jp'))
        self.assertEqual(harvest.regions_for('GunPey (Japan)'), ('jp', 'us', 'wor', 'eu'))
        self.assertEqual(harvest.regions_for('Sonic (Germany)'), ('de', 'eu', 'us', 'wor', 'jp'))


if __name__ == '__main__':
    unittest.main()
