"""Level 14 Mentor: tools to help a Level 1 student (your mentee) without doing the work for them.
setup_mentee() copies a real beginner script with 6 typical mistakes into mentee/; find() spots them; hints() gives 3 levels
(a question, a pointer, the fix); explain() turns an error message into plain words; session(n) applies the fixes the mentee
makes in sessions 1 to n. Plain Python, nothing to install. CareerByteCode Team."""
import ast, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["Asha", "Ravi", "Meena", "Arjun", "Divya", "Karthik", "Priya", "Sanjay", "Lakshmi", "Vikram",
         "Nisha", "Rahul", "Kavya", "Imran", "Pooja", "Suresh", "Anita", "Farhan", "Deepa", "Manoj"]
ITEMS = ["pen", "book", "bag", "lamp", "cup", "mat", "fan", "clock", "shoe", "cap"]

SHOP = '''# shop.py by %(name)s (Level 1). A cart total with a discount code. Run: python mentee/shop.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))


def load_prices(path):
    f = open(path)
    prices = {}
    for line in f.readlines()[1:]:
        name, price = line.strip().split(",")
        prices[name] = price
    return prices


def add_item(item, cart=[]):
    cart.append(item)
    return cart


def total(cart, prices):
    t = 0
    for i in range(len(cart) - 1):
        t += prices[cart[i]]
    return t


def qty(text):
    try:
        return int(text)
    except:
        return 0


def pay(t, code):
    if code == "SAVE10":
        t = t * 0.9
    return t


if __name__ == "__main__":
    p = load_prices(os.path.join(HERE, "prices.csv"))
    print(pay(total(add_item("%(a)s") + add_item("%(b)s"), p), "SAVE10"))
'''
# (code, pattern in the beginner script, fixed text, the mistake, hint 1 = a question, hint 2 = a pointer, hint 3 = the fix)
MISTAKES = [
    ("M1", "    f = open(path)\n    prices = {}\n    for line in f.readlines()[1:]:\n        name, price = line.strip().split(\",\")\n        prices[name] = price\n",
     "    prices = {}\n    with open(path) as f:\n        for line in f.readlines()[1:]:\n            name, price = line.strip().split(\",\")\n            prices[name] = price\n",
     "the file is opened and never closed", "What happens to an open file when your function ends?", "Look at open(path): who closes it?",
     "use 'with open(path) as f:' so Python closes it"),
    ("M2", "prices[name] = price\n", "prices[name] = float(price)\n",
     "prices stay text, so adding them fails", "After you split the line, is price text or a number?", "print(type(price)) inside load_prices",
     "turn it into a number: float(price)"),
    ("M3", "def add_item(item, cart=[]):\n    cart.append(item)\n", "def add_item(item, cart=None):\n    cart = [] if cart is None else cart\n    cart.append(item)\n",
     "a list as a default value is shared by every call", "Call add_item twice: what is in the second cart?", "the default [] is made once, when Python reads the def",
     "use cart=None and make a new list inside"),
    ("M4", "    for i in range(len(cart) - 1):\n", "    for i in range(len(cart)):\n",
     "the loop skips the last item", "How many times does the loop run for a cart of 3?", "print(i) in the loop and compare with len(cart)",
     "range(len(cart)) visits every item"),
    ("M5", "    except:\n        return 0\n", "    except ValueError:\n        raise ValueError(f\"not a number: {text!r}\")\n",
     "a bare except hides bad input as 0", "When someone types two instead of 2, should they get a silent 0 or an error they can see?", "a bare 'except:' catches every error, even typos",
     "catch ValueError only and raise a clear message"),
    ("M6", "        t = t * 0.9\n    return t\n", "        t = t * 0.9\n    return round(t, 2)\n",
     "money is not rounded (99.00000000001)", "How many decimals should a price have?", "print(pay(110, 'SAVE10'))",
     "return round(t, 2)"),
]
TESTS = '''# 6 tests for shop.py, one per mistake. Run: python -m unittest discover -s mentee
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shop
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prices.csv")


class ShopTest(unittest.TestCase):
    def test_m1_file_closed(self):
        import inspect
        self.assertIn("with open", inspect.getsource(shop.load_prices))

    def test_m2_prices_are_numbers(self):
        self.assertTrue(all(isinstance(v, float) for v in shop.load_prices(P).values()))

    def test_m3_new_cart_each_time(self):
        shop.add_item("x"); self.assertEqual(shop.add_item("y"), ["y"])

    def test_m4_every_item_counted(self):
        self.assertEqual(shop.total(["a", "b", "c"], {"a": 1.0, "b": 2.0, "c": %(c)s}), %(t)s)

    def test_m5_bad_quantity_is_an_error(self):
        with self.assertRaises(ValueError):
            shop.qty("two")

    def test_m6_money_rounded(self):
        self.assertEqual(shop.pay(%(p)s, "SAVE10"), %(r)s)


if __name__ == "__main__":
    unittest.main()
'''
DETECT = {"M1": "f = open(", "M2": "!float(price)", "M3": "cart=[]", "M4": "range(len(cart) - 1)", "M5": "except:", "M6": "!round(t, 2)"}   # ! = missing
SESSIONS = {1: ["M1", "M2"], 2: ["M3", "M4"], 3: ["M5", "M6"]}


def mentee_for(set_no):
    name = NAMES[(set_no - 1) % len(NAMES)]
    a, b = ITEMS[set_no % 10], ITEMS[(set_no * 3 + 1) % 10]
    if a == b:
        b = ITEMS[(set_no + 5) % 10]
    prices = {it: 10 + ((set_no * 7 + k * 13) % 90) for k, it in enumerate(ITEMS)}
    c = 3 + set_no % 7
    p = next(v for v in (100 + set_no * 11 + k / 10 for k in range(1, 10)) if v * 0.9 != round(v * 0.9, 2))   # a price that shows the rounding bug
    return dict(name=name, a=a, b=b, prices=prices, c=float(c), t=float(3 + c), p=p, r=round(p * 0.9, 2))


def setup_mentee(set_no, force=False):
    """Copy the mentee's beginner code into mentee/ (the original, with all 6 mistakes)."""
    m = mentee_for(set_no); d = os.path.join(ROOT, "mentee")
    os.makedirs(d, exist_ok=True)
    if force or not os.path.exists(os.path.join(d, "shop.py")):
        open(os.path.join(d, "shop.py"), "w", encoding="utf-8").write(SHOP % m)
    open(os.path.join(d, "test_shop.py"), "w", encoding="utf-8").write(TESTS % m)
    open(os.path.join(d, "prices.csv"), "w", encoding="utf-8").write("item,price\n" + "".join(f"{k},{v}\n" for k, v in m["prices"].items()))
    return m


def find(src):
    """[(code, line number, the mistake)] for every beginner mistake still in the code."""
    out = []
    for code, bad, _good, what, *_ in MISTAKES:
        mark = DETECT[code]
        if (mark[1:] not in src) if mark.startswith("!") else (mark in src):
            at = src.find(bad.strip().splitlines()[0].strip())
            out.append((code, src[:at].count("\n") + 1 if at >= 0 else 0, what))
    return out


def hints(code):
    for c, _b, _g, what, h1, h2, h3 in MISTAKES:
        if c == code:
            return [h1, h2, h3]
    raise KeyError(code)


def session(set_no, n):
    """The code after the mentee's own fixes in sessions 1..n (0 = the original). Returns the codes fixed."""
    m = setup_mentee(set_no); src = SHOP % m; fixed = []
    for k in range(1, n + 1):
        for code in SESSIONS[k]:
            _c, bad, good, *_ = next(x for x in MISTAKES if x[0] == code)
            src = src.replace(bad, good, 1); fixed.append(code)
    open(os.path.join(ROOT, "mentee", "shop.py"), "w", encoding="utf-8").write(src)
    return fixed


def run_tests():
    """(passed, total) of mentee/test_shop.py."""
    for f in os.listdir(os.path.join(ROOT, "mentee", "__pycache__")) if os.path.isdir(os.path.join(ROOT, "mentee", "__pycache__")) else []:
        os.remove(os.path.join(ROOT, "mentee", "__pycache__", f))   # a fix of the same size in the same second: never run an old copy
    r = subprocess.run([sys.executable, "-W", "ignore", "-m", "unittest", "discover", "-s", "mentee"], cwd=ROOT, capture_output=True, text=True)
    o = r.stdout + r.stderr
    ran = int((re.search(r"Ran (\d+) test", o) or [0, 0])[1]); bad = sum(int(x) for x in re.findall(r"(?:failures|errors)=(\d+)", o))
    return ran - bad, ran


ERRORS = [("NameError", "print(totl)", "a name is used before it exists: check the spelling or define it first"),
          ("IndentationError", "if True:\nprint('x')", "the lines inside if/for/def must move right by 4 spaces"),
          ("KeyError", "d = {'a': 1}\nd['b']", "the dictionary has no such key: print(d.keys()) or use d.get(key)"),
          ("TypeError", "'1' + 1", "two kinds of values that do not mix (text + number): turn one into the other first"),
          ("ZeroDivisionError", "1 / 0", "you divided by zero: check the number before you divide"),
          ("FileNotFoundError", "open('nope.csv')", "the file is not where Python looks: print(os.getcwd()) and check the path"),
          ("ModuleNotFoundError", "import pandaz", "Python cannot find that module: check the spelling or install it"),
          ("IndexError", "[1, 2][5]", "the list is shorter than the place you asked for: print(len(x))")]


def explain(text):
    """Plain words for the last line of an error message."""
    last = [l for l in text.strip().splitlines() if l.strip()][-1] if text.strip() else ""
    for name, _snip, words in ERRORS:
        if last.startswith(name):
            return name, words
    return None, "read the last line first: it names the error, the line above it shows where"
