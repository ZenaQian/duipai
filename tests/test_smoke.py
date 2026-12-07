import json
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]

class SubmissionSmokeTest(unittest.TestCase):
    def test_home_and_notes_open_without_key(self):
        app = AppTest.from_file(str(ROOT / 'app.py'), default_timeout=20).run()
        self.assertFalse(list(app.exception))
        self.assertIn('开始这次占卜', [b.label for b in app.button])
        next(b for b in app.button if b.label == '我的提示').click().run()
        self.assertFalse(list(app.exception))
        self.assertIn('清空全部提示记录', [b.label for b in app.button])

    def test_deck_assets_exist(self):
        cards = json.loads((ROOT / 'duipai_assets/deck.json').read_text())
        self.assertEqual(len(cards), 22)
        self.assertEqual(len({c['id'] for c in cards}), 22)
        for card in cards:
            self.assertTrue((ROOT / 'duipai_assets/cards' / f"{card['id']:02d}.webp").is_file())

class BookSourceTest(unittest.TestCase):
    def test_bundled_book_covers_all_major_arcana(self):
        from book_rag import load_pdf, retrieve_passage
        index = load_pdf(ROOT / 'sources/The_Pictorial_Key_to_the_Tarot.pdf')
        for card_id in range(22):
            for orientation in ('正位', '逆位'):
                passages = retrieve_passage(index, card_id, orientation)
                self.assertTrue(passages, (card_id, orientation))
                self.assertTrue(all(p['summary'].strip() and p.get('page') for p in passages))

if __name__ == '__main__':
    unittest.main()
