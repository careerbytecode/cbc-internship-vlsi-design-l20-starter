"""6 tag tests (written by Asha, Level 17 team project). Run: python -m unittest tests.test_tags"""
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app.tags as T


class TagTests(unittest.TestCase):
    def setUp(self):
        self.old = T.PATH
        T.PATH = os.path.join(tempfile.mkdtemp(), "tags.json")

    def tearDown(self):
        T.PATH = self.old

    def test_add_and_read(self):
        self.assertEqual(T.add_tag(1, "Urgent"), ["urgent"])
        self.assertEqual(T.tags_of(1), ["urgent"])

    def test_same_tag_any_case(self):
        T.add_tag(1, "Python"); T.add_tag(1, "python ")
        self.assertEqual(T.tags_of(1), ["python"])

    def test_find(self):
        T.add_tag(1, "red"); T.add_tag(2, "red"); T.add_tag(3, "blue")
        self.assertEqual(T.find("RED"), ["1", "2"])

    def test_remove(self):
        T.add_tag(1, "a"); T.add_tag(1, "b")
        self.assertEqual(T.remove_tag(1, "A"), ["b"])
        self.assertEqual(T.remove_tag(9, "x"), [])

    def test_limit(self):
        for i in range(10):
            T.add_tag(1, f"t{i}")
        with self.assertRaises(ValueError):
            T.add_tag(1, "one-more")

    def test_empty_tag(self):
        with self.assertRaises(ValueError):
            T.add_tag(1, "   ")


if __name__ == "__main__":
    unittest.main()
