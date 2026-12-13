import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import names  # noqa: E402


class Names(unittest.TestCase):
    def test_a_titles_key_drops_brackets_articles_and_punctuation(self):
        self.assertEqual(names.title_key('Mother (Japan) (Translated En)'), 'mother')
        self.assertEqual(names.title_key('Mega Man 2 (USA)'), 'megaman2')
        self.assertEqual(names.title_key('Legend of Zelda, The (USA) (Rev 1)'), 'legendofzelda')
        self.assertEqual(names.title_key('The Legend of Zelda [T-En]'), 'legendofzelda')
        self.assertEqual(names.title_key('Legend of Zelda, The - A Link to the Past (USA)'),
                         'legendofzeldaalinktothepast')

    def test_only_dumps_with_art_are_named_and_the_first_release_wins(self):
        entries = {
            'AAAAAAAA': ('Mother (Japan)', 'Mother (Japan).nes', 1),
            'BBBBBBBB': ('Mother (Japan) (Rev 1)', 'Mother (Japan) (Rev 1).nes', 1),
            'CCCCCCCC': ('Sweet Home (Japan)', 'Sweet Home (Japan).nes', 1),
            'DDDDDDDD': ('Mega Man 2 (USA)', 'Mega Man 2 (USA).nes', 1),
            'EEEEEEEE': ('Mega Man 2 (Europe)', 'Mega Man 2 (Europe).nes', 1),
        }
        index = {
            'AAAAAAAA': {'wheel': 'w'},
            'BBBBBBBB': {'support-texture': 's'},
            'DDDDDDDD': {'support-texture': 's'},
            'EEEEEEEE': {'support-texture': 's'},
        }
        got = names.names_for(entries, index)
        self.assertEqual(got, {
            'mother': {'Japan': 'BBBBBBBB'},  # the revision has a label, the first only a logo
            'megaman2': {'USA': 'DDDDDDDD', 'Europe': 'EEEEEEEE'},
        })


if __name__ == '__main__':
    unittest.main()
