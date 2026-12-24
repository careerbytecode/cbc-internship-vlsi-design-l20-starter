"""Level 12 Reviewer: a kind review. Checks review comments: no harsh words, and every comment says why and suggests a fix.
Usage: python tools/tone.py project/REVIEWS.md. CareerByteCode Team."""
import re, sys

HARSH = ["stupid", "obviously", "lazy", "terrible", "useless", "why would you", "just do", "never do this", "wrong!"]
DRAFT = ("- line 9: this is obviously wrong, why would you glue SQL like this?\n"
         "- line 14: terrible, use escape.\n- line 3: rename x.\n")


def check(text):
    comments = [l for l in text.splitlines() if l.startswith("- **")]
    harsh = sum(text.lower().count(w) for w in HARSH)
    kind = sum(1 for c in comments if "Why:" in c and "Suggestion:" in c and not any(w in c.lower() for w in HARSH))
    return len(comments), harsh, kind


if __name__ == "__main__":
    n, h, k = check(open(sys.argv[1] if len(sys.argv) > 1 else "project/REVIEWS.md", encoding="utf-8").read())
    print(f"{n} comments, {h} harsh words, {k} say why and suggest a fix")
