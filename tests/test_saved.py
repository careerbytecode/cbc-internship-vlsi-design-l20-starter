import unittest

from app import saved


class SavedTest(unittest.TestCase):
    def setUp(self):
        self.db = saved.connect()

    def test_save_one(self):
        self.assertTrue(saved.save(self.db, "asha", "price of rice", 1))

    def test_save_counts(self):
        saved.save(self.db, "asha", "a", 1); saved.save(self.db, "asha", "b", 2)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM saved_search").fetchone()[0], 2)

    def test_connect_twice(self):
        saved.connect(); self.assertIsNotNone(saved.connect())

    def test_latest_newest_first(self):
        saved.save(self.db, "asha", "old", 1); saved.save(self.db, "asha", "new", 2)
        self.assertEqual(saved.latest(self.db, "asha")[0], "new")

    def test_page_lists(self):
        self.assertIn("<li>tea</li>", saved.page(["tea"]))

    def test_clear(self):
        saved.save(self.db, "asha", "a", 1)
        self.assertEqual(saved.clear(self.db, "asha"), 1)

    def test_limit(self):
        for k in range(saved.LIMIT):
            self.assertTrue(saved.save(self.db, "ravi", f"q{k}", k))
        self.assertFalse(saved.save(self.db, "ravi", "one too many", 99))

    def test_quote_in_name(self):
        self.assertTrue(saved.save(self.db, "O'Brien", "tea", 1))

    def test_people_apart(self):
        saved.save(self.db, "asha", "mine", 1); saved.save(self.db, "ravi", "his", 2)
        self.assertEqual(saved.latest(self.db, "asha"), ["mine"])

    def test_escape(self):
        self.assertNotIn("<script>", saved.page(["<script>alert(1)</script>"]))

    def test_clear_only_mine(self):
        saved.save(self.db, "asha", "a", 1); saved.save(self.db, "ravi", "b", 2)
        saved.clear(self.db, "asha")
        self.assertEqual(saved.latest(self.db, "ravi"), ["b"])

    def test_limit_rule(self):   # added after the mutation test: a changed limit rule must fail a test, for every set
        self.assertEqual([saved._limit_for(s) for s in range(1, 21)], [3 + s % 5 for s in range(1, 21)])
