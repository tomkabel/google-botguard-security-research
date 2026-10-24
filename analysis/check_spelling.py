"""Dictionary spell check for paper.md (REVISION_PLAN.md Phase 7 item 2).

  python3 analysis/check_spelling.py [--verbose]

Scope: the manuscript's prose — everything before `## References`, plus the appendices after it. The
reference list is not checked: it is bibliographic text (author surnames, venue abbreviations, DOI
strings) that no English dictionary can adjudicate, and its citation integrity and structure are
`analysis/check_refs.py`'s job; checking it would mean accepting roughly 320 further proper nouns,
which is accepting it wholesale. Code spans, fenced blocks, URLs, DOIs, `[N]` citations and markdown
marks are stripped before a word is looked at. `$` is currency in this manuscript, not math, so
nothing is stripped between two of them.

Dictionary: the system word list `/usr/share/dict/american-english` (the Arch `words` package), with
`/usr/share/dict/words` and `/usr/share/dict/british-english` as fallbacks. The paper's own
vocabulary — acronyms, product and project names, names its prose cites, the British spellings it
uses — lives in `analysis/spelling-words.txt`, and that list is the only place a word is added to
make this check pass: nothing is accepted wholesale.

A word passes when the dictionary or that list holds it, holds its `'s` form, or holds every part of
a hyphenated compound. Nothing else is accepted: a plural of a project term is an entry in the list,
not a rule, so the list stays the whole record of what this manuscript adds to English.

A repeated-word pass was tried and dropped: the manuscript's aligned plain-text tables repeat a
column value whenever two adjacent columns agree (`DOM integrity  Compromised  Intact  Intact`,
`Execution timing  ...  Native  Native`, `Chrome PST  Partial  Partial  Partial`), so the detector
fires on legitimate content and cannot pass without an exception list of its own.

Exit status 1 when a word is unknown; 0 when the prose is clean.
"""
import collections
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PAPER = HERE.parent / "paper.md"
WORDS = HERE / "spelling-words.txt"
DICTIONARIES = ["/usr/share/dict/american-english", "/usr/share/dict/words",
                "/usr/share/dict/british-english"]

FENCE = re.compile(r"```.*?```", re.S)
CODE = re.compile(r"`[^`\n]*`")
URL = re.compile(r"https?://\S+")
DOI = re.compile(r"10\.\d{4,}/[^\s)\]]+")
CITE = re.compile(r"\[[^\]\n]*\]")
MARKS = re.compile(r"\*\*|\*|\||_|^\s*#+\s*", re.M)
WORD = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*", re.UNICODE)


def split(text):
    """The prose: body before `## References`, and the appendices after it."""
    i = text.index("\n## References")
    j = text.find("\n## Appendix", i)
    return text[:i], text[j:] if j > 0 else ""


def tidy(text):
    for rx in (FENCE, CODE, URL, DOI, CITE, MARKS):
        text = rx.sub(" ", text)
    return text


def tokens(text):
    return WORD.findall(tidy(text))


def words(path=WORDS):
    """The paper's own word list: whitespace-separated words, `#` starts a comment, wrapped freely."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        out += line.split("#")[0].split()
    return out


def dictionary(paths=DICTIONARIES):
    for path in paths:
        p = pathlib.Path(path)
        if p.exists():
            entries = {line.strip().lower() for line in
                       p.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()}
            return path, entries
    raise SystemExit("spell check FAILED: no word list found (looked for " + ", ".join(paths) + ")")


def known(word, vocab):
    """The acceptance ladder for a lowercased word: the word itself, its `'s` form, or every part of
    a hyphenated compound. `vocab` holds lowercased entries."""
    word = word.lower()
    if word in vocab:
        return True
    base = re.sub(r"['\u2019]s$", "", word)
    if base != word and base in vocab:
        return True
    parts = [p for p in base.split("-") if p]
    return len(parts) > 1 and all(p in vocab for p in parts)


def check(text, vocab):
    checked = tokens(text)
    unknown = collections.Counter(w.lower() for w in checked if not known(w.lower(), vocab))
    return checked, unknown


def selfcheck():
    """The ladder, the stripping, the currency guard and the scope, against the real dictionary."""
    _, dic = dictionary()
    vocab = dic | {"vlm", "attester", "api"}
    assert known("VLM-aware", vocab) and known("attester's", vocab) and known("API", vocab), "thin the ladder"
    assert not known("APIs", dic), "a plural is an entry in the list, not a rule"
    assert not known("qwertyx", vocab) and not known("clientless-qwertyx", vocab), "the ladder accepts too much"
    assert not known("client-", vocab), "a trailing hyphen is not a compound"
    sample = "The client-side API. `code_here` and https://x.test/a-b are skipped [12]."
    checked, unknown = check(sample, vocab)
    assert "code_here" not in checked and "12" not in checked and "b" not in checked, checked
    assert unknown == collections.Counter(), unknown
    checked, _ = check("Frontier price $1.25 and the fee $2.00 per call.", dic)
    assert {"frontier", "fee"} <= {w.lower() for w in checked}, "currency swallowed prose"
    _, unknown = check("a behaviuoral signal", dic)
    assert "behaviuoral" in unknown and "signal" not in unknown, unknown
    body, appendix = split("Body text here.\n## References\n\n**[1]** Bonneau, X.\n\n## Appendix A\n\nAppendix text.\n")
    in_scope = {w.lower() for w in tokens(body) + tokens(appendix)}
    assert "body" in in_scope and "appendix" in in_scope and "bonneau" not in in_scope, in_scope


if __name__ == "__main__":
    selfcheck()
    text = PAPER.read_text(encoding="utf-8")
    body, appendix = split(text)
    vocab_list = words()
    path, entries = dictionary()
    vocab = {w.lower() for w in vocab_list} | entries
    checked, unknown = check(body + "\n" + appendix, vocab)
    print(f"spell check {'OK' if not unknown else 'FAILED'}: "
          f"{len(unknown)} unknown of {len(checked)} prose words checked")
    print("  scope      body and appendices only; the reference list is excluded (analysis/check_refs.py covers it)")
    print(f"  dictionary {path} ({len(entries)} entries)")
    print(f"  word list  analysis/{WORDS.name} ({len(vocab_list)} entries)")
    if unknown:
        print("  unknown    " + ", ".join(f"{w} ({n})" for w, n in sorted(unknown.items())))
    if "--verbose" in sys.argv:
        inside = False
        for n, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                inside = not inside
                continue
            if inside:
                continue
            hits = sorted({w.lower() for w in tokens(line) if not known(w.lower(), vocab)})
            if hits:
                print(f"  line {n}: {', '.join(hits)}")
    sys.exit(1 if unknown else 0)
