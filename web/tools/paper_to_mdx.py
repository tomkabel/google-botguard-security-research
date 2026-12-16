#!/usr/bin/env python3
"""paper.md -> MDX for the web edition (public build). Python 3 stdlib only.

Run (from anywhere):  python3 -I web/tools/paper_to_mdx.py
Reads:   paper.md, web/tools/components.json, figures/cost_shift.svg, analysis/figure_cost_shift.py (via export_embed_data.py)
Writes:  web/app/src/content/{_article.mdx,bibliography.bib,chapters/**}, web/app/src/content/assets/data/cost_shift.json,
         web/app/public/assets/figures/cost_shift.svg
Deterministic and idempotent: no timestamps, sorted traversal, files rewritten only when their bytes change,
stale generated chapters removed. Never edit the generated files; change paper.md, components.json or this script.
See docs/web-edition.md section 3.
"""
import html
import importlib.util
import json
import os
import re
import shutil
import sys
import unicodedata
from typing import NoReturn

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PAPER = os.path.join(REPO, "paper.md")
CONTENT = os.path.join(REPO, "web", "app", "src", "content")
PUBLIC = os.path.join(REPO, "web", "app", "public")
GEN_JSX = "{/* GENERATED from paper.md by web/tools/paper_to_mdx.py - do not edit */}"
GEN_YAML = "# GENERATED from paper.md by web/tools/paper_to_mdx.py - do not edit"
N_REFS_EXPECTED = 140


class ConvertError(Exception):
    pass


def die(msg) -> NoReturn:
    raise ConvertError(msg)


# --------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------

def write_if_changed(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = text.encode("utf-8")
    if os.path.exists(path):
        with open(path, "rb") as fh:
            if fh.read() == data:
                return False
    with open(path, "wb") as fh:
        fh.write(data)
    return True


def copy_if_changed(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(src, "rb") as fh:
        data = fh.read()
    if os.path.exists(dst):
        with open(dst, "rb") as fh:
            if fh.read() == data:
                return False
    with open(dst, "wb") as fh:
        fh.write(data)
    return True


def jstr(s):
    """JSON/JS string literal (valid JSX expression and valid YAML double-quoted scalar)."""
    return json.dumps(s, ensure_ascii=False)


def strip_md(text):
    """Plain text of an inline markdown fragment (heading slugs, description, alt text)."""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    return text


_SLUG_KEEP = {"L", "M", "N"}


def slugify(text):
    """github-slugger (the library rehype-slug uses): lowercase, drop punctuation and symbols, spaces -> '-'."""
    out = []
    for ch in text.lower():
        cat = unicodedata.category(ch)
        if ch == " " or ch == "-":
            out.append("-" if ch == " " else "-")
        elif cat[0] in _SLUG_KEEP or cat == "Pc":
            out.append(ch)
    return "".join(out)


class Slugger:
    def __init__(self):
        self.seen = {}

    def slug(self, text):
        base = slugify(strip_md(text))
        s = base
        while s in self.seen:
            self.seen[base] += 1
            s = f"{base}-{self.seen[base]}"
        self.seen[s] = 0
        return s


CODE_SPAN = re.compile(r"(`+)(.+?)\1")


def split_code(text):
    """[(is_code, segment)] keeping code spans verbatim."""
    parts, pos = [], 0
    for m in CODE_SPAN.finditer(text):
        if m.start() > pos:
            parts.append((False, text[pos:m.start()]))
        parts.append((True, m.group(0)))
        pos = m.end()
    if pos < len(text):
        parts.append((False, text[pos:]))
    return parts


# --------------------------------------------------------------------------------------
# paper.md block parser
# --------------------------------------------------------------------------------------

def read_paper():
    with open(PAPER, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    if "\r" in raw:
        die("paper.md contains CR characters")
    return raw.split("\n")


def parse_frontmatter(lines):
    if not lines[0].startswith("# "):
        die("paper.md line 1 is not an H1")
    title = lines[0][2:].strip()
    authors = keywords = None
    abstract = None
    i = 0
    while i < len(lines) and not lines[i].startswith("## 1."):
        l = lines[i]
        if l.startswith("**Author:**"):
            authors = l[len("**Author:**"):].strip()
        elif l.startswith("**Keywords:**"):
            keywords = l[len("**Keywords:**"):].strip()
        elif l.strip() == "## Abstract":
            j = i + 1
            buf = []
            while j < len(lines) and lines[j].strip() != "---":
                buf.append(lines[j])
                j += 1
            abstract = " ".join(x.strip() for x in buf if x.strip())
        i += 1
    if not (authors and keywords and abstract):
        die("front matter (Author, Keywords, Abstract) not found")
    if "nonymous" in authors:
        die(f"paper.md Author line still carries the anonymous placeholder: {authors!r}")
    return {"title": title, "authors": authors, "keywords": [k.strip() for k in keywords.split(",")],
            "abstract": strip_md(abstract)}, i


FENCE_LINE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def fence_step(line, fence):
    """CommonMark fence tracking. `fence` is None outside a fence, else (char, length). Returns (new state, True when
    the line is a fence delimiter or inside the fence). A closing fence uses the opening character, is at least as
    long, and carries nothing but spaces after it."""
    m = FENCE_LINE.match(line)
    if fence is None:
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            return (m.group(1)[0], len(m.group(1))), True
        return None, False
    if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
        return None, True
    return fence, True


def split_sections(lines, start):
    """H2 sections after the abstract: [(heading_text, [lines])]; an `## ` line inside a code fence is not one."""
    secs, cur, fence = [], None, None
    for l in lines[start:]:
        fence, skip = fence_step(l, fence)
        if not skip and l.startswith("## "):
            cur = (l[3:].strip(), [])
            secs.append(cur)
        elif cur is not None:
            cur[1].append(l)
    return secs


def parse_blocks(body):
    """Block list for one section body (H2 line excluded). Kinds: h3, p, ul, ol, table, fence, img."""
    blocks = []
    i, n = 0, len(body)
    while i < n:
        l = body[i]
        if not l.strip() or l.strip() == "---":
            i += 1
            continue
        if l.startswith("### "):
            blocks.append({"k": "h3", "text": l[4:].strip()})
            i += 1
        elif fence_step(l, None)[0] is not None:
            fence = fence_step(l, None)[0]
            indent = len(l) - len(l.lstrip(" "))     # CommonMark strips up to this many spaces from the content lines
            j = i + 1
            while j < n:
                fence, _ = fence_step(body[j], fence)
                if fence is None:
                    break
                j += 1
            if j >= n:
                die("unterminated code fence")
            content = [re.sub(r"^ {0,%d}" % indent, "", x) for x in body[i + 1:j]]
            blocks.append({"k": "fence", "lang": FENCE_LINE.match(l).group(2).strip(), "lines": content})
            i = j + 1
        elif l.startswith("|"):
            j = i
            while j < n and body[j].startswith("|"):
                j += 1
            rows = body[i:j]
            cap = None
            k = j
            while k < n and not body[k].strip():
                k += 1
            if k < n and body[k].startswith("Table:"):
                cap = body[k][len("Table:"):].strip()
                j = k + 1
            blocks.append({"k": "table", "rows": rows, "caption": cap})
            i = j
        elif l.startswith("!["):
            blocks.append({"k": "img", "text": l})
            i += 1
        elif re.match(r"^[-*] ", l):
            items = []
            while i < n and (re.match(r"^[-*] ", body[i]) or not body[i].strip()):
                if body[i].strip():
                    items.append(body[i])
                    i += 1
                else:
                    # blank line: continue the list only if another bullet follows
                    k = i
                    while k < n and not body[k].strip():
                        k += 1
                    if k < n and re.match(r"^[-*] ", body[k]):
                        i = k
                    else:
                        break
            blocks.append({"k": "ul", "items": items})
        elif re.match(r"^\d+\. ", l):
            items = []
            while i < n and (re.match(r"^\d+\. ", body[i]) or not body[i].strip()):
                if body[i].strip():
                    items.append(body[i])
                    i += 1
                else:
                    k = i
                    while k < n and not body[k].strip():
                        k += 1
                    if k < n and re.match(r"^\d+\. ", body[k]):
                        i = k
                    else:
                        break
            blocks.append({"k": "ol", "items": items})
        else:
            if l.startswith("Table:"):
                die(f"table caption not following a pipe table: {l[:80]!r}")
            buf = []
            # an opening fence (same test as the block branch above) ends the paragraph; a "```" line that is not
            # an opener, such as "```a`b", is paragraph text, so the loop always advances
            while i < n and body[i].strip() and not body[i].startswith(("|", "### ", "![", "Table:")) \
                    and fence_step(body[i], None)[0] is None and body[i].strip() != "---":
                buf.append(body[i])
                i += 1
            blocks.append({"k": "p", "text": "\n".join(buf)})
    return blocks


# --------------------------------------------------------------------------------------
# references
# --------------------------------------------------------------------------------------

def parse_references(body):
    refs = {}
    order = []
    for l in body:
        if not l.strip() or l.strip() == "---":
            continue
        m = re.match(r"^\*\*\[(\d+)\]\*\* (.+)$", l)
        if not m:
            die(f"unexpected line in References: {l[:80]!r}")
        num = int(m.group(1))
        if num in refs:
            die(f"duplicate reference [{num}]")
        refs[num] = m.group(2).replace("\\'", "'")
        order.append(num)
    if order != list(range(1, N_REFS_EXPECTED + 1)):
        die(f"references are not exactly 1..{N_REFS_EXPECTED} in order (found {len(order)})")
    return refs


def rid(n):
    return f"r{n:03d}"


URL_RE = re.compile(r"https?://[^\s<>\"]+")


def split_url(raw):
    """Trailing sentence punctuation stays outside the link; a closing ')' stays only if the URL has its '('."""
    url, tail = raw, ""
    while url and url[-1] in ".,;:)]":
        if url[-1] == ")" and url.count("(") >= url.count(")"):
            break
        tail = url[-1] + tail
        url = url[:-1]
    return url, tail


def ref_to_jsx(text):
    """Reference entry -> JSX children. Plain text is emitted as JS string expressions so no markdown rule
    (underscores, autolinks, entities) can touch it. *em* -> <em>, bare URLs -> <a>."""
    out = []

    def plain(t):
        if t:
            out.append("{" + jstr(t) + "}")

    def with_urls(t):
        if "*" in t:
            die(f"stray '*' in reference: {t[:60]!r}")
        pos = 0
        for m in URL_RE.finditer(t):
            url, tail = split_url(m.group(0))
            plain(t[pos:m.start()])
            out.append(f"<a href={{{jstr(url)}}}>{{{jstr(url)}}}</a>")
            plain(tail)
            pos = m.end()
        plain(t[pos:])

    pos = 0
    for m in re.finditer(r"\*([^*]+)\*", text):
        with_urls(text[pos:m.start()])
        out.append("<em>{" + jstr(m.group(1)) + "}</em>")
        pos = m.end()
    with_urls(text[pos:])
    return "".join(out)


# --------------------------------------------------------------------------------------
# inline rendering
# --------------------------------------------------------------------------------------

CITE_RE = re.compile(r"\[(\d+(?:[–-]\d+)?(?:, \d+(?:[–-]\d+)?)*)\](?!\()")
NUM = r"\d+(?:\.\d+)?"
SEC_RE = re.compile(
    r"(?P<kw>§|Sections?)(?P<sp>\s?)(?P<body>" + NUM +
    r"(?:(?:–|-)§?" + NUM + r"|, §?\d+\.\d+|, §\d+|, " + NUM + r"(?=[,;)]| and)| and §?" + NUM + r")*)")
TBL_RE = re.compile(r"(?P<kw>Tables?)(?P<sp> )(?P<body>" + NUM + r"(?:(?:–)" + NUM + r"|, " + NUM + r")*)")
APP_RE = re.compile(r"(?P<kw>Appendix|Appendices)(?P<sp> )(?P<body>[A-E](?:(?:–|, | and )[A-E])*)(?![A-Za-z])")


class Ctx:
    """Link targets and statistics shared by all chapters."""

    def __init__(self):
        self.sec_ids = {}   # "5.3" -> heading slug
        self.app_ids = {}   # "E" -> heading slug
        self.tbl_ids = {}   # "5.2" -> anchor id
        self.cites = []     # every cited reference number, in document order (for the count)
        self.cite_groups = 0
        self.xrefs = []     # (kind, token, linked)
        self.glossary_used = {}


# The numbers strictly inside a range ("82–86" -> 83, 84, 85) print nowhere, so each gets a visually hidden link
# placed right after the closing bracket. The visible text stays exactly as printed. Placeholders are resolved
# by the output step (render_md, _text_with_links) because md_escape and the JSX/HTML writers must not touch them.
HIDDEN_OPEN, HIDDEN_CLOSE = "\ue000", "\ue001"
HIDDEN_RE = re.compile(HIDDEN_OPEN + r"([\d,]+)" + HIDDEN_CLOSE)


def cite_to_md(text, ctx):
    def repl(m):
        body = m.group(1)
        pieces, hidden = [], []
        prev, dash = None, False
        for tok in re.split(r"(, |–|-)", body):
            if re.fullmatch(r"\d+", tok):
                n = int(tok)
                if not 1 <= n <= N_REFS_EXPECTED:
                    die(f"citation [{body}] cites {n}, outside 1..{N_REFS_EXPECTED}")
                if dash and prev is not None:
                    inner = list(range(prev + 1, n))
                    hidden += inner
                    ctx.cites += inner
                ctx.cites.append(n)
                pieces.append(f"[{tok}](#bib-{rid(n)})")
                prev, dash = n, False
            else:
                if tok in ("–", "-"):
                    dash = True
                pieces.append(tok)
        ctx.cite_groups += 1
        out = "\\[" + "".join(pieces) + "\\]"
        if hidden:
            out += HIDDEN_OPEN + ",".join(str(x) for x in hidden) + HIDDEN_CLOSE
        return out
    return CITE_RE.sub(repl, text)


def hidden_numbers(body):
    return [int(x) for x in body.split(",")]


def link_tokens(body, lookup, ctx, kind):
    def repl(m):
        tok = m.group(0)
        if kind == "table" and tok == getattr(ctx, "own_table", None):
            return tok  # a caption does not link to itself
        tid = lookup.get(tok)
        ctx.xrefs.append((kind, tok, bool(tid)))
        return f"[{tok}](#{tid})" if tid else tok
    return re.sub(NUM if kind != "appendix" else r"[A-E]", repl, body)


def xref_to_md(text, ctx):
    def sec(m):
        return m.group("kw") + m.group("sp") + link_tokens(m.group("body"), ctx.sec_ids, ctx, "section")

    def tbl(m):
        return m.group("kw") + m.group("sp") + link_tokens(m.group("body"), ctx.tbl_ids, ctx, "table")

    def app(m):
        return m.group("kw") + m.group("sp") + link_tokens(m.group("body"), ctx.app_ids, ctx, "appendix")

    text = SEC_RE.sub(sec, text)
    text = TBL_RE.sub(tbl, text)
    text = APP_RE.sub(app, text)
    return text


def md_escape(text):
    """MDX-hostile characters outside code spans."""
    text = text.replace("$", "\\$")
    text = text.replace("{", "\\{").replace("}", "\\}")
    text = text.replace("<", "&lt;")
    return text


def render_md(text, ctx, links=True, glossary=None):
    """Markdown-in-MDX rendering of one paragraph, list item or table cell."""
    out = []
    for is_code, seg in split_code(text):
        if is_code:
            out.append(seg)
            continue
        if links:
            seg = cite_to_md(seg, ctx)
            seg = xref_to_md(seg, ctx)
        # escape after link generation: markup produced above contains none of $ { } <
        seg = md_escape(seg)
        if glossary is not None:
            seg = glossary(seg)
        out.append(seg)
    # hidden range links: inline JSX, written after escaping so the '<' survives
    return HIDDEN_RE.sub(
        lambda m: "".join(f'<a href="#bib-{rid(n)}" className="sr-only">{n}</a>' for n in hidden_numbers(m.group(1))),
        "".join(out))


# --- inline JSX / HTML (captions, figure description) ---------------------------------

CODE_OPEN, CODE_CLOSE = "\ue002", "\ue003"
CODE_PH = re.compile(CODE_OPEN + r"(\d+)" + CODE_CLOSE)


def inline_tree(text):
    """Tiny parser for code spans, **strong**, *em* -> [(kind, payload)] with kind in text/code/strong/em.
    Code spans are set aside first, so emphasis that wraps a code span (**Use `x` here**) still pairs up."""
    codes, parts = [], []
    for is_code, seg in split_code(text):
        if is_code:
            m = CODE_SPAN.fullmatch(seg)
            if m is None:
                die(f"code span does not match its own pattern: {seg[:60]!r}")
            codes.append(m.group(2))
            parts.append(f"{CODE_OPEN}{len(codes) - 1}{CODE_CLOSE}")
        else:
            parts.append(seg)
    return _emphasis_tree("".join(parts), codes)


def _emphasis_tree(seg, codes):
    def plain(t):
        nodes, pos = [], 0
        for m in CODE_PH.finditer(t):
            if m.start() > pos:
                nodes.append(("text", t[pos:m.start()]))
            nodes.append(("code", codes[int(m.group(1))]))
            pos = m.end()
        if pos < len(t):
            nodes.append(("text", t[pos:]))
        return nodes

    nodes, pos = [], 0
    for m in re.finditer(r"\*\*(.+?)\*\*|\*(.+?)\*", seg):
        nodes += plain(seg[pos:m.start()])
        if m.group(1) is not None:
            nodes.append(("strong", _emphasis_tree(m.group(1), codes)))
        else:
            nodes.append(("em", _emphasis_tree(m.group(2), codes)))
        pos = m.end()
    return nodes + plain(seg[pos:])


def _text_with_links(t, ctx, fmt):
    """Text -> output with citation and cross-reference links, via the markdown link syntax as an intermediate."""
    md = xref_to_md(cite_to_md(t, ctx), ctx)
    pieces = []
    pos = 0
    for m in re.finditer(r"\\\[|\\\]|\[([^\]]+)\]\(#([^)]+)\)|" + HIDDEN_OPEN + r"([\d,]+)" + HIDDEN_CLOSE, md):
        if m.start() > pos:
            pieces.append(fmt("text", md[pos:m.start()]))
        if m.group(0) == "\\[":
            pieces.append(fmt("text", "["))
        elif m.group(0) == "\\]":
            pieces.append(fmt("text", "]"))
        elif m.group(3) is not None:
            pieces.append(fmt("hidden", hidden_numbers(m.group(3))))
        else:
            pieces.append(fmt("link", (m.group(1), m.group(2))))
        pos = m.end()
    if pos < len(md):
        pieces.append(fmt("text", md[pos:]))
    return "".join(pieces)


def tree_to_jsx(nodes, ctx):
    def fmt(kind, v):
        if kind == "text":
            return "{" + jstr(v) + "}"
        if kind == "hidden":
            return "".join(f'<a href={{{jstr("#bib-" + rid(n))}}} className="sr-only">{{{jstr(str(n))}}}</a>' for n in v)
        return f'<a href={{{jstr("#" + v[1])}}}>{{{jstr(v[0])}}}</a>'
    out = []
    for kind, payload in nodes:
        if kind == "text":
            out.append(_text_with_links(payload, ctx, fmt))
        elif kind == "code":
            out.append("<code>{" + jstr(payload) + "}</code>")
        else:
            out.append(f"<{kind}>" + tree_to_jsx(payload, ctx) + f"</{kind}>")
    return "".join(out)


def tree_to_html(nodes, ctx):
    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def fmt(kind, v):
        if kind == "text":
            return esc(v)
        if kind == "hidden":
            return "".join(f'<a href="#bib-{rid(n)}" class="sr-only">{n}</a>' for n in v)
        return f'<a href="#{v[1]}">{esc(v[0])}</a>'
    out = []
    for kind, payload in nodes:
        if kind == "text":
            out.append(_text_with_links(payload, ctx, fmt))
        elif kind == "code":
            out.append("<code>" + esc(payload) + "</code>")
        else:
            out.append(f"<{kind}>" + tree_to_html(payload, ctx) + f"</{kind}>")
    return "".join(out)


# --------------------------------------------------------------------------------------
# chapter plan
# --------------------------------------------------------------------------------------

def chapter_plan(sections):
    """(path, group, [H2 section index]) in reading order. Matching by the numbers and names in the H2 text."""
    def find(pred, what):
        hits = [i for i, (h, _) in enumerate(sections) if pred(h)]
        if len(hits) != 1:
            die(f"chapter plan: expected one section for {what}, found {len(hits)}")
        return hits[0]

    num = lambda n: (lambda h: h.startswith(f"{n}. "))
    plan = [
        ("front/01-introduction.mdx", find(num(1), "section 1")),
        ("front/02-background.mdx", find(num(2), "section 2")),
        ("part-1/03-probabilistic-attestation.mdx", find(num(3), "section 3")),
        ("part-2/04-operator-synthesis.mdx", find(num(4), "section 4")),
        ("part-2/05-cost-accounting.mdx", find(num(5), "section 5")),
        ("part-2/06-attestation-centralization.mdx", find(num(6), "section 6")),
        ("closing/07-open-problems.mdx", find(num(7), "section 7")),
        ("closing/08-conclusion.mdx", find(num(8), "section 8")),
        ("back/99-references.mdx", find(lambda h: h == "References", "References")),
        ("back/appendix-a-ethics.mdx", find(lambda h: h.startswith("Appendix A:"), "Appendix A")),
        ("back/appendix-b-open-science.mdx", find(lambda h: h.startswith("Appendix B:"), "Appendix B")),
        ("back/appendix-c-ai-tools.mdx", find(lambda h: h.startswith("Appendix C:"), "Appendix C")),
        ("back/appendix-d-legal.mdx", find(lambda h: h.startswith("Appendix D:"), "Appendix D")),
        ("back/appendix-e-supplementary.mdx", find(lambda h: h.startswith("Appendix E:"), "Appendix E")),
        ("back/appendix-f-server-side.mdx", find(lambda h: h.startswith("Appendix F:"), "Appendix F")),
    ]
    if sorted(i for _, i in plan) != list(range(len(sections))):
        die("chapter plan does not cover every H2 section exactly once")
    return plan


def register_targets(sections, plan, parsed, ctx):
    """Heading ids (per chapter slugger, as rehype-slug runs per MDX file) and table anchors."""
    heads = {}
    for path, idx in plan:
        sl = Slugger()
        h2, body = sections[idx]
        hid = sl.slug(h2)
        heads[path] = {"h2": (h2, hid)}
        m = re.match(r"^(\d+)\. ", h2)
        if m:
            ctx.sec_ids[m.group(1)] = hid
        m = re.match(r"^Appendix ([A-E]):", h2)
        if m:
            ctx.app_ids[m.group(1)] = hid
        h3s = {}
        for b in parsed[path]:
            if b["k"] == "h3":
                s = sl.slug(b["text"])
                h3s[b["text"]] = s
                m = re.match(r"^(\d+\.\d+) ", b["text"])
                if m:
                    ctx.sec_ids[m.group(1)] = s
                m = re.match(r"^(E\.\d+) ", b["text"])
                if m:
                    ctx.sec_ids[m.group(1)] = s
        heads[path]["h3"] = h3s


TABLE_NUM = re.compile(r"^(?:\*\*)?(?:Table\s+)?(\d+\.\d+)\b")


def table_caption_number(caption):
    m = TABLE_NUM.match(caption or "")
    return m.group(1) if m else None


def register_tables(sections, plan, parsed, ctx):
    """tbl-<N-M> for numbered captions, tbl-<section>-<k> otherwise. Also returns table ids in document order."""
    for path, idx in plan:
        h2, body = sections[idx]
        sec_no = (re.match(r"^(\d+)\.", h2) or re.match(r"^Appendix ([A-E])", h2) or [None, "x"])[1]
        blocks = parsed[path]
        k = 0
        for bi, b in enumerate(blocks):
            if b["k"] != "table":
                continue
            k += 1
            cap = b["caption"]
            lead = None
            if cap is None and bi > 0 and blocks[bi - 1]["k"] == "p" and re.match(r"^\*\*Table \d+\.\d+", blocks[bi - 1]["text"]):
                lead = blocks[bi - 1]["text"]
            num = table_caption_number(cap or lead)
            b["id"] = f"tbl-{num.replace('.', '-')}" if num else f"tbl-{sec_no}-{k}"
            b["num"] = num
            if num:
                if num in ctx.tbl_ids:
                    die(f"duplicate table number {num}")
                ctx.tbl_ids[num] = b["id"]
            if lead:
                b["lead_block"] = bi - 1


# --------------------------------------------------------------------------------------
# chapter rendering
# --------------------------------------------------------------------------------------

def parse_table(rows):
    def cells(r):
        r = r.strip()
        if not (r.startswith("|") and r.endswith("|")):
            die(f"table row without outer pipes: {r[:60]!r}")
        return [c.strip() for c in r[1:-1].split("|")]
    parsed = [cells(r) for r in rows]
    if len(parsed) < 3 or not all(re.fullmatch(r":?-{3,}:?", c) for c in parsed[1]):
        die(f"table without a delimiter row: {rows[0][:60]!r}")
    width = len(parsed[0])
    if any(len(r) != width for r in parsed):
        die(f"ragged table (cell count differs): {rows[0][:60]!r}")
    return parsed[0], parsed[1], parsed[2:]


class Comp:
    def __init__(self, cfg, paper_blocks):
        self.cfg = cfg
        self.paper_text = paper_blocks  # {anchor-prefix: block text} resolved lazily
        self.used = {"notes": set(), "sidenotes": set(), "glossary": set(), "accordions": set(), "wide": []}


def find_source_text(all_blocks, anchor):
    hits = []
    for b in all_blocks:
        texts = []
        if b["k"] == "p":
            texts = [b["text"]]
        elif b["k"] in ("ul", "ol"):
            texts = b["items"]
        elif b["k"] == "table":
            texts = [b["caption"] or ""]
        elif b["k"] == "img":
            texts = [b["text"]]
        for t in texts:
            if t.startswith(anchor):
                hits.append(t)
    return hits


# the parts of a rendered segment that are not prose: a markdown link destination, a bare URL, an autolink
LINK_DEST = re.compile(r"\]\([^)\n]*\)|https?://[^\s<>)\]]+|<[^<>\s]+>")


def make_glossary(cfg, all_blocks):
    entries = []
    for g in cfg["glossary"]:
        hits = find_source_text(all_blocks, g["anchor"])
        if not hits:
            die(f"glossary anchor not found: {g['anchor']!r}")
        m = re.search(g["regex"], hits[0])
        if not m:
            die(f"glossary regex does not match its anchor paragraph: {g['term']}")
        definition = strip_md(m.group(1))
        entries.append({"term": g["term"], "definition": definition, "anchor": g["anchor"],
                        "re": re.compile(r"(?<![\w*\[`/-])" + re.escape(g["term"]) + r"(?![\w*\]`-])")})
    return entries


def render_chapter(path, sec, blocks, ctx, cfg, all_blocks, gloss_entries, refs, stats):
    h2, _body = sec
    imports = set()
    out = []
    glossed = set()   # terms already glossed in this chapter

    def gloss_fn(source_text):
        """Replace the first occurrence per chapter of each term; never in the paragraph that defines it."""
        def apply(seg):
            for g in gloss_entries:
                if g["term"] in glossed:
                    continue
                if source_text.startswith(g["anchor"]):
                    continue
                # a term inside a link destination, URL or autolink is not prose: skip those matches
                dead = [mm.span() for mm in LINK_DEST.finditer(seg)]
                m = next((mm for mm in g["re"].finditer(seg)
                          if not any(a <= mm.start() < b for a, b in dead)), None)
                if m:
                    jsx = f'<Glossary term={{{jstr(g["term"])}}} definition={{{jstr(g["definition"])}}} />'
                    seg = seg[:m.start()] + jsx + seg[m.end():]
                    glossed.add(g["term"])
                    imports.add("Glossary")
                    stats["glossary"].setdefault(g["term"], []).append(path)
            return seg
        return apply

    def md(text, links=True, gloss=True, source=None):
        return render_md(text, ctx, links=links, glossary=gloss_fn(source or text) if gloss else None)

    # ---- heading
    if path == "back/99-references.mdx":
        return render_references(path, h2, refs, ctx)
    out.append("## " + md(h2, links=False, gloss=False))
    out.append("")

    note_cfg = {n["anchor"]: n for n in cfg["notes"]}
    acc_cfg = {a["anchor"]: a for a in cfg["accordions"]}
    side_after = {}
    for s in cfg["sidenotes"]:
        side_after.setdefault(s["after_table"], []).append(s)

    def wrap_anchor(text, table):
        for a in note_cfg:
            if text.startswith(a):
                return "note", note_cfg[a]
        for a in acc_cfg:
            if text.startswith(a):
                return "acc", acc_cfg[a]
        return None, None

    for bi, b in enumerate(blocks):
        k = b["k"]
        if k == "h3":
            out += ["### " + md(b["text"], links=False, gloss=False), ""]
        elif k == "p":
            if b.get("consumed"):
                continue
            # Table 5.1: the bold lead-in is the caption of the table that follows
            if bi + 1 < len(blocks) and blocks[bi + 1]["k"] == "table" and blocks[bi + 1].get("lead_block") == bi:
                blocks[bi + 1]["lead_text"] = b["text"]
                continue
            kind, c = wrap_anchor(b["text"], None)
            body_md = md(b["text"])
            # wrap_anchor returns a config entry exactly when kind is set; the guard is for the type checker
            if kind == "note" and c is not None:
                imports.add("Note")
                stats["notes"].add(c["anchor"])
                title = f' title={{{jstr(c["title"])}}}' if c.get("title") else ""
                out += [f'<Note variant="{c["variant"]}"{title}>', "", body_md, "", "</Note>", ""]
            elif kind == "acc" and c is not None:
                imports.add("Accordion")
                stats["accordions"].add(c["anchor"])
                out += [f'<Accordion title={{{jstr(c["title"])}}}>', "", body_md, "", "</Accordion>", ""]
            else:
                out += [body_md, ""]
        elif k in ("ul", "ol"):
            for it in b["items"]:
                out += [md(it), ""]
        elif k == "fence":
            # an info string with a backtick is only valid after a tilde fence, so keep one in that case; the fence is
            # one longer than any fence-like run at the start of a content line
            ch = "~" if "`" in b["lang"] else "`"
            mark = ch * max(3, 1 + max([len(r) for l in b["lines"] for r in re.findall(r"^ {0,3}(" + re.escape(ch) + "+)", l)] or [0]))
            out += [mark + b["lang"]] + b["lines"] + [mark, ""]
        elif k == "img":
            fig = cfg["figure"]
            if not b["text"].startswith(fig["anchor"]):
                die("unexpected image in paper.md")
            m = re.match(r"^!\[(.*)\]\((.+?)\)(\{[^}]*\})?$", b["text"])
            if not m:
                die("cannot parse the figure line")
            cap = m.group(1)
            first, _, rest = cap.partition(". ")
            title = first + "."
            imports.add("HtmlEmbed")
            desc_html = tree_to_html(inline_tree(rest), ctx)
            alt = strip_md(cap)
            # One caption, below the card: the bold first sentence, then the rest (HtmlEmbed's `caption` prop).
            caption_html = "<strong>" + html.escape(title, quote=False) + "</strong> " + desc_html
            out += [
                f'<HtmlEmbed src={{{jstr(fig["embed"])}}} wide data={{{jstr(fig["data"])}}} id="fig-cost-shift"',
                f'  caption={{{jstr(caption_html)}}} />',
                "",
                f'<noscript><img src={{import.meta.env.BASE_URL.replace(/\\/+$/, "") + {jstr("/assets/figures/" + fig["asset"])}}} alt={{{jstr(alt)}}} className="web-figure-fallback" /></noscript>',
                "",
            ]
            stats["figure"] = True
        elif k == "table":
            out += render_table(b, ctx, md, imports, stats, cfg, all_blocks, side_after, tree_to_jsx)
        else:
            die(f"unhandled block kind {k}")

    head = [GEN_JSX, ""]
    comps = sorted(imports)
    for c in comps:
        head.append(f"import {c} from '../../../components/{c}.astro';")
    if comps:
        head.append("")
    return "\n".join(head + out).rstrip("\n") + "\n"


def corner_label(b, cfg, all_blocks):
    """Hidden text for an empty corner header cell: the paper's axis labels for the table's rows and columns, sliced
    verbatim from paper.md (regex group 1 of each side), or None when components.json has no entry for the table."""
    for c in cfg.get("table_corners", []):
        if not (b["caption"] or "").startswith(c["caption_anchor"]):
            continue
        parts = []
        for side in ("rows", "cols"):
            hits = find_source_text(all_blocks, c[side]["anchor"])
            m = re.search(c[side]["regex"], hits[0]) if hits else None
            if not m:
                die(f"table_corners {side} anchor or regex does not match paper.md: {c[side]['anchor']!r}")
            parts.append(m.group(1))
        return f"{parts[0]} (rows), {parts[1]} (columns)"
    return None


def render_table(b, ctx, md, imports, stats, cfg, all_blocks, side_after, to_jsx):
    header, align, rows = parse_table(b["rows"])
    wr = cfg["wide_rule"]
    cols = len(header)
    longest = max(len(c) for r in [header] + rows for c in r)
    wide = cols >= wr["min_columns"] or longest > wr["min_cell_chars"]

    corner = corner_label(b, cfg, all_blocks)

    def row(cells, body_row):
        # glossary only in body rows
        return "| " + " | ".join(md(c, gloss=body_row) for c in cells) + " |"
    if header[0].strip() == "":
        # An empty corner header cell is announced as nothing: it gets visually hidden text built from the paper's own
        # axis labels (components.json "table_corners"). A table with an empty corner and no entry fails the build.
        if corner is None:
            die(f"table {b['id']} has an empty corner header cell and no components.json table_corners entry")
        stats["corners"].add(b["id"])
        head_row = "| " + " | ".join(['<span className="sr-only">' + corner + '</span>'] + [md(c, gloss=False) for c in header[1:]]) + " |"
    else:
        head_row = row(header, False)
    md_table = [head_row, "| " + " | ".join(align) + " |"] + [row(r, True) for r in rows]

    cap_text = b["caption"] if b["caption"] is not None else b.get("lead_text")
    # The caption keeps paper.md's position in the document order (the parity gate compares citation order); web-edition.css
    # shows every table caption above its table, whichever side paper.md puts it on.
    cap_first = b["caption"] is None and b.get("lead_text") is not None
    cap_jsx = None
    if cap_text is not None:
        ctx.own_table = b["num"]
        cap_jsx = "<figcaption>" + to_jsx(inline_tree(cap_text), ctx) + "</figcaption>"
        ctx.own_table = None

    fig = [f'<figure className="paper-table" id="{b["id"]}">', ""]
    if cap_first and cap_jsx:
        fig += [cap_jsx, ""]
    fig += md_table + [""]
    if cap_jsx and not cap_first:
        fig += [cap_jsx, ""]
    fig += ["</figure>", ""]
    out = []
    if wide:
        imports.add("Wide")
        stats["wide"].append((b["id"], cols, longest))
        out += ["<Wide>", ""] + fig + ["</Wide>", ""]
    else:
        out += fig
    # Sidenotes: provenance sentences quoted from paper.md, placed right after the table (margin >= 1280 px)
    for s in side_after.get(b["num"], []):
        hits = find_source_text(all_blocks, s["source_anchor"])
        if not hits:
            die(f"sidenote source not found: {s['source_anchor']!r}")
        m = re.search(s["regex"], hits[0])
        if not m:
            die(f"sidenote regex does not match: {s['regex']!r}")
        imports.add("Sidenote")
        stats["sidenotes"].add(b["num"])
        out += ["<Sidenote>", "", md(m.group(1), gloss=False), "", "</Sidenote>", ""]
    # Interactive companions of a table (components.json "table_embeds"): the table stays, the embed follows it.
    for e in cfg.get("table_embeds", []):
        if e["after_table"] != b["num"]:
            continue
        imports.add("HtmlEmbed")
        stats["table_embeds"].add(b["num"])
        # One caption below the card, like the paper's figure: the bold title, then the description.
        cap_html = "<strong>" + html.escape(e["title"], quote=False) + "</strong> " + html.escape(e["desc"], quote=False)
        out += [
            f'<HtmlEmbed src={{{jstr(e["embed"])}}} data={{{jstr(e["data"])}}} id={{{jstr(e["id"])}}}',
            f'  caption={{{jstr(cap_html)}}} />',
            "",
        ]
    return out


def render_references(path, h2, refs, ctx):
    lines = [GEN_JSX, ""]
    # The footer script of the template moves #refs into the page footer and drops a leading heading, so the
    # heading lives inside the container (see docs/web-edition.md section 3.4).
    lines.append('<div id="refs" className="references csl-bib-body">')
    lines.append(f"<h2>{{{jstr(h2)}}}</h2>")
    lines.append('<ol className="references">')
    for n in sorted(refs):
        lines.append(f'<li id="bib-{rid(n)}">' + ref_to_jsx(refs[n]) + "</li>")
    lines.append("</ol>")
    lines.append("</div>")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------------------
# bibliography.bib
# --------------------------------------------------------------------------------------

def bib_escape(t):
    """BibTeX special characters ($ opens math mode in citation-js, which fails on an unbalanced one)."""
    t = t.replace("\\", "\\textbackslash{}").replace("{", "\\{").replace("}", "\\}")
    for ch in "$%&#":
        t = t.replace(ch, "\\" + ch)
    return t


DOI_RE = re.compile(r"\b10\.\d{4,9}/[^\s\"<>]+")


def make_bib(refs):
    out = []
    for n in sorted(refs):
        t = refs[n]
        fields = [f"  note = {{{bib_escape(t)}}}"]
        m = URL_RE.search(t)
        if m:
            url, _ = split_url(m.group(0))
            fields.append(f"  url = {{{bib_escape(url)}}}")
        d = DOI_RE.search(t)
        if d:
            doi, _ = split_url(d.group(0))
            fields.append(f"  doi = {{{bib_escape(doi)}}}")
        out.append(f"@misc{{{rid(n)},\n" + ",\n".join(fields) + "\n}\n")
    return "% GENERATED from paper.md by web/tools/paper_to_mdx.py - do not edit\n" + "\n".join(out)


# --------------------------------------------------------------------------------------
# article.mdx
# --------------------------------------------------------------------------------------

def make_article(fm, plan_paths, pub):
    """Front matter. The title, author name, abstract and keywords are paper.md's (single source); the author's
    profile URL, date, licence, links, PDF and preview image are the publication block of components.json."""
    author = {"name": fm["authors"], "url": pub["author"]["url"]}
    lines = ["---", GEN_YAML,
             f"title: {jstr(fm['title'])}",
             f"description: {jstr(fm['abstract'])}",
             "authors:",
             f"  - name: {jstr(author['name'])}",
             f"    url: {jstr(author['url'])}",
             f"published: {jstr(pub['published'])}",
             f"licence: {jstr(pub['licence_html'])}",
             f"licenceUrl: {jstr(pub['licence_url'])}",
             "links:"]
    for l in pub["links"]:
        lines += [f"  - label: {jstr(l['label'])}", f"    url: {jstr(l['url'])}"]
    lines += [f"pdfFile: {jstr(pub['pdf_file'])}",
              f"seoThumbImage: {jstr(pub['social_image'])}",
              "tags:"]
    lines += [f"  - {jstr(k)}" for k in fm["keywords"]]
    lines += ["template: article", "banner: false", "showPdf: true", "pdfProOnly: false", "tocExpanded: false", "---", "",
              GEN_JSX, "", "import '../styles/web-edition.css';"]
    names = []
    for p in plan_paths:
        stem = os.path.splitext(os.path.basename(p))[0]
        name = "Ch" + "".join(w.capitalize() for w in re.split(r"[-_]", stem))
        names.append(name)
        lines.append(f"import {name} from './chapters/{p}';")
    lines.append("")
    for name in names:
        lines += [f"<{name} />", ""]
    return "\n".join(lines).rstrip("\n") + "\n"


# --------------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------------

def main():
    lines = read_paper()
    fm, body_start = parse_frontmatter(lines)
    sections = split_sections(lines, body_start)
    with open(os.path.join(HERE, "components.json"), encoding="utf-8") as fh:
        cfg = json.load(fh)

    plan = chapter_plan(sections)
    ctx = Ctx()

    parsed = {p: parse_blocks(sections[i][1]) for p, i in plan if p != "back/99-references.mdx"}
    parsed["back/99-references.mdx"] = []
    register_targets(sections, plan, parsed, ctx)
    register_tables(sections, plan, parsed, ctx)

    ref_idx = dict(plan)["back/99-references.mdx"]
    refs = parse_references(sections[ref_idx][1])

    # blocks of every non-reference section, for anchor lookups of notes, sidenotes and glossary
    all_blocks = []
    for path, idx in plan:
        all_blocks += parsed[path]
    gloss_entries = make_glossary(cfg, all_blocks)

    stats = {"notes": set(), "sidenotes": set(), "accordions": set(), "wide": [], "glossary": {}, "figure": False, "table_embeds": set(), "corners": set()}
    outputs = {}
    counts = {}
    for path, idx in plan:
        text = render_chapter(path, sections[idx], parsed[path], ctx, cfg, all_blocks, gloss_entries, refs, stats)
        outputs[path] = text
        blocks = parsed[path]
        counts[path] = (sum(1 for b in blocks if b["k"] == "h3"), len(blocks))

    # every configured component anchor must have been used
    for n in cfg["notes"]:
        if n["anchor"] not in stats["notes"]:
            die(f"note anchor not applied: {n['anchor']!r}")
    for a in cfg["accordions"]:
        if a["anchor"] not in stats["accordions"]:
            die(f"accordion anchor not applied: {a['anchor']!r}")
    for s in cfg["sidenotes"]:
        if s["after_table"] not in stats["sidenotes"]:
            die(f"sidenote table not found: {s['after_table']!r}")
    for e in cfg.get("table_embeds", []):
        if e["after_table"] not in stats["table_embeds"]:
            die(f"table embed: table not found: {e['after_table']!r}")
    if not stats["figure"]:
        die("cost_shift figure not found in paper.md")
    unlinked = sorted({(k, t) for k, t, ok in ctx.xrefs if not ok})

    # ---- write
    chapters_dir = os.path.join(CONTENT, "chapters")
    keep = set()
    changed = 0
    for path, text in outputs.items():
        full = os.path.join(chapters_dir, path)
        keep.add(os.path.normpath(full))
        changed += write_if_changed(full, text)
    for root, _dirs, files in os.walk(chapters_dir):
        for f in files:
            full = os.path.normpath(os.path.join(root, f))
            if full not in keep:
                os.remove(full)
                changed += 1
    for root, dirs, files in os.walk(chapters_dir, topdown=False):
        if not os.listdir(root) and root != chapters_dir:
            os.rmdir(root)
    changed += write_if_changed(os.path.join(CONTENT, "_article.mdx"), make_article(fm, [p for p, _ in plan], cfg["publication"]))
    changed += write_if_changed(os.path.join(CONTENT, "bibliography.bib"), make_bib(refs))
    changed += copy_if_changed(os.path.join(REPO, "figures", cfg["figure"]["asset"]),
                               os.path.join(PUBLIC, "assets", "figures", cfg["figure"]["asset"]))

    # embed data: import (do not copy) the figure constants
    spec = importlib.util.spec_from_file_location("export_embed_data", os.path.join(HERE, "export_embed_data.py"))
    if spec is None or spec.loader is None:
        die("cannot load web/tools/export_embed_data.py as a module")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.write_all()

    # ---- report
    print("paper_to_mdx: chapters")
    for path, _ in plan:
        h3, nblocks = counts[path]
        h2 = sections[dict(plan)[path]][0]
        print(f"  {path:48s} h2=1 h3={h3:2d} blocks={nblocks:3d}  {h2[:60]}")
    cited = len(ctx.cites)
    print(f"paper_to_mdx: citation groups={ctx.cite_groups} cited numbers={cited} distinct={len(set(ctx.cites))} references={len(refs)}")
    print(f"paper_to_mdx: cross-references linked={sum(1 for *_, ok in ctx.xrefs if ok)} unlinked={len(unlinked)} {unlinked}")
    print(f"paper_to_mdx: tables={len(ctx.tbl_ids)} numbered, wide={[w[0] for w in stats['wide']]}")
    print(f"paper_to_mdx: glossary={ {k: len(v) for k, v in sorted(stats['glossary'].items())} }")
    print(f"paper_to_mdx: files changed={changed}")


if __name__ == "__main__":
    try:
        main()
    except ConvertError as e:
        print(f"paper_to_mdx: ERROR: {e}", file=sys.stderr)
        sys.exit(1)
