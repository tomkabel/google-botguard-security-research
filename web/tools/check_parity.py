#!/usr/bin/env python3
"""Parity gate: the generated web edition matches the canonical manuscript paper.md. Python 3 stdlib only.

Run (from anywhere):  python3 -I web/tools/check_parity.py        (or: make web-check, which regenerates first)
Reads:   paper.md (canonical), web/app/src/content/{_article.mdx,bibliography.bib,chapters/**,embeds/*.html,
         assets/data/*.json}, analysis/figure_cost_shift.py, analysis/params.json, measurement/results/*,
         analysis/check_refs.py (imported for the canonical citation regex and range expansion);
         web/app/dist/index.html when present (headings only, informational when stale).
Writes:  nothing. Exit 1, listing every difference, unless all three gates pass:
  1. citations   reference text per key r001..r128 in bibliography.bib and in the References chapter equals paper.md;
                 per heading region and per paragraph / list item / table row, the ordered citation groups (ranges
                 expanded) equal the web chapter's linked groups; every web citation is a link to its own #bib-rNNN,
                 and every reference 1..128 is the target of at least one link (range-interior links are visually hidden)
  2. headings    every paper.md heading (all levels) appears verbatim, in order, at the mapped level
  3. numbers     bidirectional, per chapter, as a multiset: every numeric token of the web prose equals one of paper.md's
                 and vice versa; embed data and embed HTML numbers must be in paper.md or a declared source

It never imports or reads paper_to_mdx.py; the parsing here is deliberately independent of the converter's.
Numeric exclusions (the only ones, all explicit below): citation groups and reference labels; link targets, ids,
class names, src/data/href attributes and image paths (markup); the text of <style>, code comments and SVG/CSS
geometry in embed HTML; the WCAG contrast constants in embed script code (WCAG_CONSTANTS); hex colours that are
exactly the COLORS of analysis/figure_cost_shift.py; the SHA-256 fingerprints under `inputs` (re-verified instead).
"""
import ast
import collections
import difflib
import hashlib
import html
import html.parser
import importlib.util
import json
import os
import re
import sys
from decimal import Decimal

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
PAPER = os.path.join(REPO, "paper.md")
CONTENT = os.path.join(REPO, "web", "app", "src", "content")
DIST = os.path.join(REPO, "web", "app", "dist", "index.html")
N_REFS = 128

# The WCAG 2.x relative-luminance and contrast-ratio constants: arithmetic in an embed's text-colour picker,
# not data and not prose. Nothing else in embed script code is exempt.
WCAG_CONSTANTS = {"255", "0.03928", "12.92", "0.055", "1.055", "2.4", "0.2126", "0.7152", "0.0722", "0.05", "1.05"}

# Layout constants in embed script code that are not data and not prose, per file, each with its reason.
# Anything else in embed script code must be present in paper.md or a declared source.
EMBED_LAYOUT = {
    "d3-cost-shift.html": {"560": "NARROW: container width in px below which the grid switches to its narrow layout",
                            "-1": "tabindex -1 removes non-focused cells from the tab order"},
    "d3-tier1-token-cost.html": {
        "520": "narrow-layout breakpoint (px)", "190": "right margin (px) that holds the series labels",
        "48": "bottom margin (px)", "280": "minimum chart height (px)", "400": "maximum chart height (px)",
        "0.35": "SVG text dy offset (em) that centres a label vertically",
    },
    "d3-pass-intervals.html": {
        "600": "stacked-layout breakpoint (px)", "250": "maximum row-label width (px)", "0.36": "row-label width as a fraction of the chart width",
        "38": "x-axis title offset (px)", "4.5": "legend marker circle radius (SVG path geometry in a string)",
        "-1": "loop sentinel k = -1 before scanning the variant columns",
        "11.5": "legend marker diamond coordinate (SVG path geometry in a string)",
    },
}

UNLINKED = set()   # reference numbers that appear on the web without a link

errors = {"citations": [], "headings": [], "numbers": [], "structure": []}


def err(kind, msg):
    errors[kind].append(msg)


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def load_check_refs():
    spec = importlib.util.spec_from_file_location("check_refs", os.path.join(REPO, "analysis", "check_refs.py"))
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load analysis/check_refs.py as a module")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CR = load_check_refs()


# ======================================================================================
# paper.md
# ======================================================================================

def paper_lines(text):
    return text.split("\n")


FENCE_LINE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def fence_step(line, fence):
    """CommonMark fence tracking, independent of the converter. `fence` is None outside a fence, else (char, length).
    Returns (new fence state, True when the line is a fence delimiter or inside the fence): a closing fence must use
    the opening character, be at least as long, and carry nothing but spaces after it."""
    m = FENCE_LINE.match(line)
    if fence is None:
        if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            return (m.group(1)[0], len(m.group(1))), True
        return None, False
    if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
        return None, True
    return fence, True


def headings(lines):
    """[(line_no, level, text)] outside code fences."""
    out, fence = [], None
    for i, l in enumerate(lines):
        fence, skip = fence_step(l, fence)
        if not skip:
            m = re.match(r"^(#{1,6}) (.+?)\s*$", l)
            if m:
                out.append((i, len(m.group(1)), m.group(2)))
    return out


def regions(lines):
    """OrderedDict heading-key -> lines of its region (heading line excluded); key (level, text, k) is unique."""
    out = collections.OrderedDict()
    seen = collections.Counter()
    cur = ("front", 0, "", 0)
    out[cur] = []
    fence = None
    for l in lines:
        fence, skip = fence_step(l, fence)
        m = None if skip else re.match(r"^(#{1,6}) (.+?)\s*$", l)
        if m:
            seen[(len(m.group(1)), m.group(2))] += 1
            cur = ("h", len(m.group(1)), m.group(2), seen[(len(m.group(1)), m.group(2))])
            out[cur] = []
        else:
            out[cur].append(l)
    return out


MD_ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")
LINK = re.compile(r"(?<!\\)\[([^\[\]]*)\]\(([^)\s]+)\)")
IMAGE = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\([^)]*\)(?:\{[^}]*\})?")
REF_LABEL = re.compile(r"^\*\*\[\d+\]\*\* ", re.M)
BIB_MARK = re.compile(r"⟪A:#bib-r([0-9]{3})⟫(.*?)⟪/A⟫", re.S)
ANY_MARK = re.compile(r"⟪A:([^⟫]*)⟫(.*?)⟪/A⟫", re.S)
ITEM = r"(?:⟦\d+:\d+⟧|\d+)"
SEP = r"(?:[–-]|[,;]\s*(?:see also\s+)?)"
WEB_GROUP = re.compile(r"\[(" + ITEM + r"(?:" + SEP + ITEM + r")*)\](?!\()")
MARK = re.compile(r"⟦(\d+):(\d+)⟧")
# a bib link whose text is its own number: a citation, whether bracketed or a visually hidden range link
BIB_SELF = re.compile(r"⟦(\d+):\1⟧")


def md_norm(text):
    """Markdown-level normalisation shared by both sides: images -> alt text (path and pandoc attributes are
    markup), links -> link text (internal #bib links become ⟦key:text⟧ markers), backslash escapes removed."""
    text = IMAGE.sub(lambda m: m.group(1), text)
    text = re.sub(r"(?<!\\)\[([^\[\]]*)\]\(#bib-r([0-9]{3})\)", lambda m: f"⟦{int(m.group(2))}:{m.group(1)}⟧", text)
    text = LINK.sub(lambda m: m.group(1) if m.group(2).startswith("#") else f"{m.group(1)} {m.group(2)}", text)
    text = BIB_MARK.sub(lambda m: f"⟦{int(m.group(1))}:{m.group(2)}⟧", text)
    text = ANY_MARK.sub(lambda m: m.group(2), text)
    text = text.replace("\u2212", "-")    # Unicode minus is the same numeric sign as ASCII '-'
    return MD_ESCAPE.sub(r"\1", text)


# ======================================================================================
# web side: MDX -> flow text
# ======================================================================================

BLOCK_TAGS = {"figure", "figcaption", "Wide", "Note", "Accordion", "div", "ol", "li", "noscript"}
INLINE_TAGS = {"em", "strong", "code", "span"}
KNOWN_TAGS = BLOCK_TAGS | INLINE_TAGS | {"a", "Glossary", "HtmlEmbed", "img", "Sidenote", "h2", "h3"}
DEC = json.JSONDecoder()


def parse_tag(s, i):
    """Parse the JSX/HTML tag at s[i] == '<'. Returns (name, closing, attrs, end, selfclosing) or None."""
    m = re.compile(r"<(/?)([A-Za-z][\w.-]*)").match(s, i)
    if not m:
        return None
    closing, name, j, attrs = bool(m.group(1)), m.group(2), m.end(), {}
    while j < len(s):
        while j < len(s) and s[j] in " \t\r\n":
            j += 1
        if s.startswith("/>", j):
            return name, closing, attrs, j + 2, True
        if s[j] == ">":
            return name, closing, attrs, j + 1, False
        am = re.compile(r"[\w:-]+").match(s, j)
        if not am:
            return None
        key, j = am.group(0), am.end()
        val = True
        if j < len(s) and s[j] == "=":
            j += 1
            if s[j] == '"':
                k = s.index('"', j + 1)
                val, j = s[j + 1:k], k + 1
            elif s.startswith('{"', j):
                val, k = DEC.raw_decode(s, j + 1)
                if s[k] != "}":
                    return None
                j = k + 1
            elif s[j] == "{":
                depth, k = 0, j
                while k < len(s):
                    depth += (s[k] == "{") - (s[k] == "}")
                    k += 1
                    if depth == 0:
                        break
                val, j = s[j + 1:k - 1], k
            else:
                return None
        attrs[key] = val
    return None


def html_to_flow(h):
    """HTML fragment (HtmlEmbed desc) -> text with link markers."""
    h = re.sub(r'<a href="([^"]*)"(?: class="[^"]*")?>', lambda m: f"⟪A:{m.group(1)}⟫", h)
    h = h.replace("</a>", "⟪/A⟫")
    h = re.sub(r"</?(?:em|strong|code)>", "", h)
    return html.unescape(h)


def fence_chunks(text):
    """[(in_code, text)] alternating between prose and fenced code blocks; joined with newlines they give `text` back."""
    chunks, cur, fence, in_code = [], [], None, False
    for line in text.split("\n"):
        fence, skip = fence_step(line, fence)
        if skip != in_code:
            chunks.append((in_code, "\n".join(cur)))
            cur, in_code = [], skip
        cur.append(line)
    chunks.append((in_code, "\n".join(cur)))
    return chunks


def outside_fences_chunks(text):
    return [c for code, c in fence_chunks(text) if not code]


def outside_fences(text, fn):
    """Apply fn to the text between fenced code blocks only; fenced blocks pass through unchanged."""
    return "\n".join(c if code else fn(c) for code, c in fence_chunks(text))


def web_flow(src, origin):
    """MDX chapter -> (flow text, extras). Block-level JSX becomes blank lines, {"json"} strings their text, <a>
    link markers; Glossary definitions, Sidenote bodies and <noscript> alt text go to extras (they repeat text
    that stays in the flow)."""
    src = outside_fences(src, lambda t: re.sub(r"(?m)^import .*;\s*$", "", re.sub(r"\{/\*.*?\*/\}", "", t, flags=re.S)))
    stack = [[]]          # output buffers; Sidenote/noscript push one that ends up in extras
    extras = []
    out = lambda t: stack[-1].append(t)
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if (i == 0 or src[i - 1] == "\n") and FENCE_LINE.match(src[i:src.find("\n", i) if src.find("\n", i) >= 0 else n]):
            # a fenced block runs to the CommonMark closer (same character, at least as long, nothing after it)
            fence, end = None, i
            while end < n:
                nl = src.find("\n", end)
                line = src[end:nl if nl >= 0 else n]
                fence, _ = fence_step(line, fence)
                end = (nl if nl >= 0 else n)
                if fence is None:
                    break
                end += 1
            if fence is not None:
                err("structure", f"{origin}: unterminated code fence at offset {i}")
            out(src[i:end])
            i = end
            continue
        if c == "`":
            m = re.compile(r"`+").match(src, i)
            if m is None:
                raise RuntimeError(f"{origin}: backtick run expected at offset {i}")
            run = m.group(0)
            k = src.find(run, m.end())
            if k > 0:
                out(src[i:k + len(run)])
                i = k + len(run)
                continue
        if src.startswith('{"', i):
            val, k = DEC.raw_decode(src, i + 1)
            if src[k] != "}":
                err("structure", f"{origin}: malformed JSX string expression at offset {i}")
            out(val)
            i = k + 1
            continue
        if c == "<":
            t = parse_tag(src, i)
            if t is None:
                err("structure", f"{origin}: unparsable tag at offset {i}: {src[i:i + 60]!r}")
                out(c)
                i += 1
                continue
            name, closing, attrs, end, selfc = t
            i = end
            if name not in KNOWN_TAGS:
                err("structure", f"{origin}: unrecognised tag <{name}> (the parity gate must be taught what it renders)")
            if name == "a":
                out("⟪/A⟫" if closing else f"⟪A:{attrs.get('href', '')}⟫")
            elif name == "Glossary":
                out(str(attrs.get("term", "")))
                extras.append(("glossary definition", str(attrs.get("definition", ""))))
            elif name == "HtmlEmbed":
                # A caption is the `caption` prop (HTML: bold title, then the description) or the older title + desc pair.
                cap = (html_to_flow(str(attrs["caption"])) if "caption" in attrs
                       else str(attrs.get("title", "")) + " " + html_to_flow(str(attrs.get("desc", ""))))
                out("\n\n⟪CAP⟫" + cap + "⟪/CAP⟫\n\n")
            elif name == "img":
                extras.append(("figure alt", str(attrs.get("alt", ""))))
            elif name in ("Sidenote", "noscript"):
                if closing:
                    extras.append((name, "".join(stack.pop())))
                else:
                    stack.append([])
            elif name in ("h2", "h3"):
                out("\n\n" + ("## " if name == "h2" else "### ") if not closing else "\n\n")
            elif name in ("Note", "Accordion") and not closing:
                out("\n\n" + (str(attrs["title"]) + "\n\n" if "title" in attrs else ""))
            elif name in BLOCK_TAGS:
                out("\n\n")
            continue
        out(c)
        i += 1
    if len(stack) != 1:
        err("structure", f"{origin}: unbalanced Sidenote/noscript")
    flow = "".join(stack[0])
    flow = flow.replace("&lt;", "<")
    return md_norm(flow), [(k, md_norm(v.replace("&lt;", "<"))) for k, v in extras]


# ======================================================================================
# splitting into comparison units and citation groups
# ======================================================================================

def units(text):
    """Paragraph / list item / table row / heading-less line group, identical rule on both sides."""
    out, cur, fence = [], [], None

    def flush():
        if cur:
            out.append("\n".join(cur))
            cur.clear()
    for l in text.split("\n"):
        fence, skip = fence_step(l, fence)
        if skip:
            cur.append(l)
            continue
        if not l.strip():
            flush()
        elif re.match(r"^\s*(?:[-*] |\d+\. |\|)", l):
            flush()
            cur.append(l)
        else:
            cur.append(l)
    flush()
    return out


def paper_groups(text):
    return [tuple(CR.expand(g)) for g in CR.CITE.findall(text)]


def web_groups(text, origin):
    """Ordered citation groups of a normalised web text; verifies every number is a link to its own entry."""
    out = []
    for m in WEB_GROUP.finditer(text):
        body = m.group(1)
        for k, shown in MARK.findall(body):
            if k != shown:
                err("citations", f"{origin}: citation shows [{shown}] but links to r{int(k):03d}")
        raw = MARK.sub("", body)
        if re.search(r"\d", raw):
            err("citations", f"{origin}: unlinked citation number(s) in [{MARK.sub(lambda x: x.group(2), body)}]")
            UNLINKED.update(int(x) for x in re.findall(r"\d+", raw))
        plain = MARK.sub(lambda x: x.group(2), body)
        out.append(tuple(CR.expand(plain)))
    return out


def unit_sigs(text, getter):
    """Cited units, each paired with a citation-free text anchor. A citation moved into a neighbouring
    uncited paragraph then changes the signature instead of vanishing from the comparison."""
    sigs = []
    for u in units(text):
        g = getter(u)
        if g:
            anchor = re.sub(r"⟦[^⟧]*⟧|⟪[^⟫]*⟫", "", u)
            anchor = CR.CITE.sub("", anchor)
            anchor = re.sub(r"https?://\S+", "", anchor)
            anchor = re.sub(r"[^0-9A-Za-z]+", " ", anchor).strip()
            anchor = re.sub(r"^(?:Table\s+)+", "", anchor)   # the web embed drops the paper's 'Table:' label(s)
            sigs.append((tuple(g), (anchor or u.strip())[:60]))
    return sigs


# ======================================================================================
# numeric tokens
# ======================================================================================

# A leading '-' is a sign, not a range separator. An en-dash range keeps both endpoints; an ASCII
# hyphen after a digit is a range separator, so its second endpoint is read as unsigned.
NUM = re.compile(r"(?<![\w.#&$/\\-])-?\d+(?:[.,]\d+)*")
# visible embed text: like NUM, but an amount after a currency sign ($0.03) is a number to source too
NUM_TEXT = re.compile(r"(?<![\w.#&/\\-])-?\d+(?:[.,]\d+)*")
NUM_ANY = re.compile(r"(?<!\d)-?\d+(?:[.,]\d+)*")


def prose_tokens(flow, paper_side):
    """Numeric tokens of a normalised prose text, citation groups and reference labels removed."""
    if paper_side:
        flow = REF_LABEL.sub("", flow)
        flow = CR.CITE.sub("", flow)
    else:
        flow = BIB_SELF.sub("", WEB_GROUP.sub("", flow))
    return NUM_ANY.findall(flow)


def canon(tok):
    """Numeric value of a token ('15.60' == '15.6', '1,269' == '1269'); JSON numbers parsed from printed strings are
    compared by value, everything else by exact text."""
    try:
        return str(Decimal(tok.replace(",", "")).normalize())
    except Exception:
        return tok


def tokens_of_value(v):
    if isinstance(v, bool) or v is None:
        return []
    if isinstance(v, (int, float)):
        return NUM_ANY.findall(json.dumps(v))
    if isinstance(v, str):
        return NUM_ANY.findall(v)
    if isinstance(v, list):
        return [t for x in v for t in tokens_of_value(x)]
    if isinstance(v, dict):
        return [t for x in v.values() for t in tokens_of_value(x)]
    return []


# ======================================================================================
# figure constants, evaluated independently of the converter (ast, no import)
# ======================================================================================

def figure_constants():
    tree = ast.parse(read(os.path.join(REPO, "analysis", "figure_cost_shift.py")))
    env = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            try:
                val = eval(compile(ast.Expression(node.value), "<fig>", "eval"), {"range": range, "__builtins__": {}}, env)
            except Exception:
                continue
            tgt = node.targets[0]
            if isinstance(tgt, ast.Name):
                env[tgt.id] = val
            elif isinstance(tgt, ast.Tuple):
                for t, v in zip(tgt.elts, val):
                    if not isinstance(t, ast.Name):
                        raise ValueError("figure_cost_shift.py: tuple assignment target is not a plain name")
                    env[t.id] = v
    return {k: env[k] for k in ("TYPES", "ATTACKERS", "COSTS", "COLORS", "GRID") if k in env}


def declared_source_tokens(fig):
    toks = set(tokens_of_value({k: v for k, v in fig.items() if k != "COLORS"}))
    toks |= set(tokens_of_value(fig.get("GRID", [])))
    with open(os.path.join(REPO, "analysis", "params.json"), encoding="utf-8") as fh:
        toks |= set(tokens_of_value(json.load(fh)))
    rdir = os.path.join(REPO, "measurement", "results")
    for root, _d, files in os.walk(rdir):
        for f in sorted(files):
            try:
                toks |= set(NUM_ANY.findall(read(os.path.join(root, f))))
            except UnicodeDecodeError:
                pass
    return toks


# ======================================================================================
# main checks
# ======================================================================================

def parse_article():
    src = read(os.path.join(CONTENT, "_article.mdx"))
    m = re.match(r"^---\n(.*?)\n---\n", src, re.S)
    if not m:
        err("structure", "_article.mdx has no front matter")
        return {}, []
    fm = {"tags": [], "authors": []}
    for l in m.group(1).split("\n"):
        t = re.match(r"^title: (\".*\")$", l)
        d = re.match(r"^description: (\".*\")$", l)
        a = re.match(r"^\s+- name: (\".*\")$", l)
        g = re.match(r"^\s+- (\".*\")$", l)
        if t:
            fm["title"] = json.loads(t.group(1))
        elif d:
            fm["description"] = json.loads(d.group(1))
        elif a:
            fm["authors"].append(json.loads(a.group(1)))
        elif g:
            fm["tags"].append(json.loads(g.group(1)))
    imports = dict(re.findall(r"^import (\w+) from '\./chapters/(.+?)';$", src, re.M))
    order = re.findall(r"^<(\w+) />$", src, re.M)
    paths = []
    for name in order:
        if name not in imports:
            err("structure", f"_article.mdx renders <{name} /> without importing it")
        else:
            paths.append(imports[name])
    if len(set(paths)) != len(paths):
        err("structure", "_article.mdx renders a chapter twice")
    on_disk = []
    for root, _d, files in os.walk(os.path.join(CONTENT, "chapters")):
        for f in files:
            on_disk.append(os.path.relpath(os.path.join(root, f), os.path.join(CONTENT, "chapters")))
    for p in sorted(set(on_disk) - set(paths)):
        err("structure", f"chapter file not rendered by _article.mdx: {p}")
    for p in sorted(set(paths) - set(on_disk)):
        err("structure", f"_article.mdx imports a missing chapter: {p}")
    return fm, paths


def norm_ref(s):
    s = MD_ESCAPE.sub(r"\1", s)
    return re.sub(r"\s+", " ", s.replace("*", "")).strip()


def parse_bib():
    src = read(os.path.join(CONTENT, "bibliography.bib"))
    entries = {}
    for m in re.finditer(r"@misc\{(r[0-9]{3}),\n(.*?)\n\}\n", src, re.S):
        fields = {}
        for l in m.group(2).split("\n"):
            f = re.match(r"^  (\w+) = \{(.*)\},?$", l)
            if not f:
                err("citations", f"bibliography.bib {m.group(1)}: unparsable line {l[:60]!r}")
                continue
            fields[f.group(1)] = re.sub(r"\\textbackslash\{\}|\\([{}$%&#])", lambda x: "\\" if x.group(1) is None else x.group(1), f.group(2))
        if m.group(1) in entries:
            err("citations", f"bibliography.bib: duplicate entry {m.group(1)}")
        entries[m.group(1)] = fields
    return entries


def main():
    paper = read(PAPER)
    lines = paper_lines(paper)
    fm, chapter_paths = parse_article()

    # ---- author: the web edition names exactly the author paper.md names (single source)
    paper_author = [l[len("**Author:**"):].strip() for l in lines if l.startswith("**Author:**")]
    if len(paper_author) != 1 or not paper_author[0] or "nonymous" in paper_author[0]:
        err("structure", f"paper.md must carry exactly one named **Author:** line, found {paper_author!r}")
    elif fm.get("authors") != paper_author:
        err("structure", f"front matter authors {fm.get('authors')!r} != paper.md Author line {paper_author!r}")

    # ---- paper structure
    p_heads = headings(lines)
    p_regions = regions(lines)
    ref_start = next(i for i, (_n, lv, t) in enumerate(p_heads) if t == "References")

    # ---- web chapters
    flows, extras, ch_by_h2 = {}, {}, {}
    web_heads = []          # (level, text) in render order
    web_regions = collections.OrderedDict()
    declared_data = set()       # data files the chapters' embeds name
    for p in chapter_paths:
        full = os.path.join(CONTENT, "chapters", p)
        if not os.path.exists(full):
            continue
        raw_mdx = read(full)
        # a code example's <HtmlEmbed> is not a dependency: only text outside fences declares data files
        for _chunk in outside_fences_chunks(raw_mdx):
            for dm in re.finditer(r'<HtmlEmbed\b[^>]*?\bdata=\{?"([^"]+)"', _chunk, re.S):
                declared_data.add(dm.group(1))
        flow, ex = web_flow(raw_mdx, p)
        flows[p], extras[p] = flow, ex
        fence = None
        cur = None
        seen = collections.Counter()
        h2 = None
        for l in flow.split("\n"):
            fence, skip = fence_step(l, fence)
            m = None if skip else re.match(r"^(#{2,6}) (.+?)\s*$", l)
            if m:
                level, text = len(m.group(1)), m.group(2)
                web_heads.append((level, text))
                seen[(level, text)] += 1
                cur = ("h", level, text, seen[(level, text)])
                web_regions[cur] = []
                if level == 2:
                    h2 = text
                    ch_by_h2[text] = p
            elif cur is not None:
                web_regions[cur].append(l)
        if h2 is None:
            err("structure", f"{p}: chapter has no H2 heading")

    # ================= 2. headings =================
    paper_h_all = [(lv, t) for _n, lv, t in p_heads]
    H = len(paper_h_all)
    h_ok = 0
    # H1 -> front matter title; "## Abstract" -> front matter description
    if paper_h_all[0][0] == 1 and fm.get("title") == paper_h_all[0][1]:
        h_ok += 1
    else:
        err("headings", f"H1 {paper_h_all[0][1]!r} != front matter title {fm.get('title')!r}")
    abs_i = next((i for i, (lv, t) in enumerate(paper_h_all) if (lv, t) == (2, "Abstract")), None)
    p_abstract = None
    if abs_i is not None:
        j = next(k for k, l in enumerate(lines) if l.strip() == "## Abstract") + 1
        buf = []
        while j < len(lines) and lines[j].strip() != "---":
            buf.append(lines[j].strip())
            j += 1
        p_abstract = norm_ref(" ".join(x for x in buf if x))
        w_abstract = norm_ref(fm.get("description", "")).replace("`", "")
        if p_abstract.replace("`", "") == w_abstract:
            h_ok += 1
        else:
            err("headings", "## Abstract text differs from the front matter description")
    else:
        err("headings", "paper.md has no '## Abstract'")
    rest = [(lv, t) for lv, t in paper_h_all[1:] if (lv, t) != (2, "Abstract")]

    def unesc(t):
        return MD_ESCAPE.sub(r"\1", t)
    web_rest = [(lv, unesc(t)) for lv, t in web_heads]
    sm = difflib.SequenceMatcher(None, rest, web_rest, autojunk=False)
    h_ok += sum(b.size for b in sm.get_matching_blocks())
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        if tag != "equal":
            err("headings", f"paper.md has {rest[a1:a2]} where the web edition has {web_rest[b1:b2]} "
                            f"(after paper heading #{a1 + 3}: {rest[a1 - 1] if a1 else None})")
    if H != len(web_rest) + 2 - (0 if abs_i is not None else 1) and not errors["headings"]:
        err("headings", f"heading count differs: paper {H}, web {len(web_rest) + 2}")

    # ================= 1. citations =================
    bib = parse_bib()
    p_refs = {}
    for l in lines[p_heads[ref_start][0] + 1:]:
        m = re.match(r"^\*\*\[(\d+)\]\*\* (.+)$", l)
        if m:
            p_refs[int(m.group(1))] = m.group(2)
        elif l.startswith("## "):
            break
    if sorted(p_refs) != list(range(1, N_REFS + 1)):
        err("citations", f"paper.md reference entries are not exactly 1..{N_REFS}")
    refs_chapter = ch_by_h2.get("References")
    li_text = {}
    if refs_chapter:
        raw = read(os.path.join(CONTENT, "chapters", refs_chapter))
        for key, inner in re.findall(r'<li id="bib-(r\d{3})">(.*?)</li>', raw, re.S):
            fl, _ex = web_flow(inner, f"{refs_chapter} {key}")
            if key in li_text:
                err("citations", f"{refs_chapter}: duplicate <li id=bib-{key}>")
            li_text[key] = norm_ref(fl)
    else:
        err("citations", "web edition has no References chapter")
    bad = set()
    for n in range(1, N_REFS + 1):
        key = f"r{n:03d}"
        want = norm_ref(p_refs.get(n, ""))
        e = bib.get(key)
        if e is None:
            err("citations", f"bibliography.bib has no entry {key}")
            bad.add(n)
        else:
            if norm_ref(e.get("note", "")) != want:
                err("citations", f"bibliography.bib {key} text differs from paper.md [{n}]:\n      paper: {want[:110]}\n      bib:   {norm_ref(e.get('note', ''))[:110]}")
                bad.add(n)
            for f in ("url", "doi"):
                if f in e and e[f] not in e.get("note", ""):
                    err("citations", f"bibliography.bib {key}: {f} {e[f]!r} does not occur in its note")
                    bad.add(n)
        t = li_text.get(key)
        if t is None:
            err("citations", f"References chapter has no <li id=bib-{key}>")
            bad.add(n)
        elif t != want:
            err("citations", f"References chapter {key} text differs from paper.md [{n}]:\n      paper: {want[:110]}\n      web:   {t[:110]}")
            bad.add(n)
    for key in sorted(set(bib) - {f"r{n:03d}" for n in range(1, N_REFS + 1)}):
        err("citations", f"bibliography.bib has an extra entry {key}")
    for key in sorted(set(li_text) - {f"r{n:03d}" for n in range(1, N_REFS + 1)}):
        err("citations", f"References chapter has an extra entry {key}")

    # canonical citation set, from check_refs itself
    cited, entries, missing, uncited, dup, _ph = CR.check(paper)
    cr_set = set(cited)
    # per region and unit
    p_sig = collections.OrderedDict()
    for key, ls in p_regions.items():
        if key[0] == "front":
            continue
        text = "\n".join(ls)
        text = REF_LABEL.sub("", text)
        p_sig[key] = unit_sigs(text, paper_groups)
    w_sig = collections.OrderedDict()
    for key, ls in web_regions.items():
        w_sig[key] = unit_sigs("\n".join(ls), lambda u, k=key: web_groups(u, f"{ch_by_h2.get(key[2], '?')} [{key[2]}]"))
    p_keys = [k for k in p_sig if k[2] not in ("Abstract",) and not (k[1] == 1)]
    for key in p_keys:
        if key not in w_sig:
            continue   # a missing heading is reported by the headings gate
        a, b = p_sig[key], w_sig[key]
        if a != b:
            for tag, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
                if tag == "equal":
                    continue
                pa = [(list(s), t) for s, t in p_sig[key][a1:a2]]
                wb = [(list(s), t) for s, t in w_sig[key][b1:b2]]
                err("citations", f"citation groups differ in region '{key[2]}':\n      paper: {pa}\n      web:   {wb}")
                pc = collections.Counter(g for s, _t in p_sig[key][a1:a2] for g in s)
                wc = collections.Counter(g for s, _t in w_sig[key][b1:b2] for g in s)
                for g in list((pc - wc).keys()) + list((wc - pc).keys()):
                    bad.update(g)
    for key in w_sig:
        if key not in p_sig and key[2] != "Abstract":
            err("citations", f"web region '{key[2]}' has no counterpart in paper.md")
    if p_abstract is not None and CR.CITE.search(p_abstract):
        err("citations", "the abstract carries a citation, which the front matter description cannot link")
    web_cited = [x for sigs in w_sig.values() for s, _t in sigs for g in s for x in g]
    if set(web_cited) != cr_set:
        err("citations", f"cited reference set differs from check_refs.py: only in paper {sorted(cr_set - set(web_cited))}, "
                         f"only in web {sorted(set(web_cited) - cr_set)}")
        bad.update(cr_set ^ set(web_cited))
    if len(web_cited) != len(cited):
        err("citations", f"cited numbers (ranges expanded): web {len(web_cited)}, check_refs.py {len(cited)}")
    if len(set(web_cited)) != len(set(cited)):
        err("citations", f"distinct cited references: web {len(set(web_cited))}, check_refs.py {len(set(cited))}")
    for n in sorted(cr_set):
        if f"r{n:03d}" not in li_text:
            bad.add(n)
    # every reference must be the target of at least one link (range-interior links are hidden, not absent)
    linked = set()
    for flow in flows.values():
        for k, shown in MARK.findall(flow):
            if k != shown:
                err("citations", f"link to r{int(k):03d} shows {shown!r}")
            linked.add(int(k))
    for n in range(1, N_REFS + 1):
        if n not in linked:
            err("citations", f"reference [{n}] has no link pointing at it in the web edition")
            bad.add(n)
    bad = {n for n in (bad | UNLINKED) if 1 <= n <= N_REFS}
    cit_matched = N_REFS - len(bad)

    # ================= 3. numbers =================
    fig = figure_constants()
    declared = declared_source_tokens(fig)
    paper_all_tokens = set(prose_tokens(md_norm("\n".join(lines)), True))
    unsourced, missing_n = [], []

    # 3a. front matter vs paper preface
    pre_lines = []
    for l in lines:
        if l.startswith("## 1."):
            break
        pre_lines.append(l)
    p_pre = collections.Counter(prose_tokens(md_norm("\n".join(pre_lines)), True))
    front_strings = [str(fm.get("title", "")), str(fm.get("description", ""))] + [str(x) for x in fm["authors"] + fm["tags"]]
    w_pre = collections.Counter(prose_tokens(" ".join(front_strings), False))
    cmp_counts("front matter", p_pre, w_pre, unsourced, missing_n)

    # 3b. chapters, per H2 section
    p_sections = collections.OrderedDict()
    cur = None
    fence = None
    for l in lines:
        fence, skip = fence_step(l, fence)
        m = None if skip else re.match(r"^## (.+?)\s*$", l)
        if m and m.group(1) != "Abstract":
            cur = m.group(1)
            p_sections[cur] = []
        elif cur is not None:
            p_sections[cur].append(l)
    for h2, ls in p_sections.items():
        p = ch_by_h2.get(MD_ESCAPE.sub(r"\1", h2))
        if p is None:
            continue
        p_cnt = collections.Counter(prose_tokens(md_norm("## " + h2 + "\n" + "\n".join(ls)), True))
        body, caps = split_caps(flows[p])
        p_squash = squash(md_norm("\n".join(ls)))
        for cap in caps:
            if squash(cap) in p_squash:
                body += "\n" + cap          # the embed replaces a paper caption verbatim: its numbers count as prose
            else:                           # web-only caption (components.json): numbers must still occur in the section
                for t in sorted(set(prose_tokens(cap, False)) - set(p_cnt)):
                    unsourced.append(f"{p}: web-only embed caption carries {t!r}, which is not in paper.md section '{h2[:40]}'")
        w_cnt = collections.Counter(prose_tokens(body, False))
        cmp_counts(p, p_cnt, w_cnt, unsourced, missing_n)
        for kind, text in extras[p]:
            for t in sorted(set(prose_tokens(text, False)) - set(p_cnt)):
                unsourced.append(f"{p}: {kind} carries {t!r}, which is not in paper.md section '{h2[:40]}'")
    for h2 in ch_by_h2:
        if h2 not in {MD_ESCAPE.sub(r"\1", k) for k in p_sections}:
            err("numbers", f"web chapter '{h2}' has no paper.md section")

    # 3c. embeds and their data
    embed_src = declared | paper_all_tokens
    emb_dir = os.path.join(CONTENT, "embeds")
    n_embed = 0
    if os.path.isdir(emb_dir):
        for f in sorted(os.listdir(emb_dir)):
            if f.endswith((".html", ".htm")):
                n_embed += 1
                allowed = set(EMBED_LAYOUT.get(f, {}))
                for t in sorted(set(embed_html_tokens(read(os.path.join(emb_dir, f)), fig)) - embed_src - allowed):
                    unsourced.append(f"embeds/{f}: hardcoded number {t!r} is in neither paper.md nor a declared source")
    data_dir = os.path.join(CONTENT, "assets", "data")
    for dname in sorted(declared_data):
        if not os.path.isfile(os.path.join(data_dir, dname)):
            err("numbers", f"an embed declares data file assets/data/{dname}, which is missing")
    if os.path.isdir(data_dir):
        for f in sorted(os.listdir(data_dir)):
            if f.endswith(".json"):
                n_embed += 1
                check_data_json(os.path.join(data_dir, f), f, fig, embed_src, unsourced)

    for u in unsourced:
        err("numbers", u)
    for m_ in missing_n:
        err("numbers", m_)

    # ================= optional: built HTML =================
    dist_note = check_dist(rest)

    # ================= report =================
    print(f"{cit_matched}/{N_REFS} citations matched")
    print(f"{h_ok}/{H} section headings matched")
    n_bad_num = len(unsourced) + len(missing_n)
    print("0 unsourced numbers" if n_bad_num == 0 else f"{n_bad_num} unsourced or missing numbers (listed below)")
    if dist_note:
        print(dist_note)
    total = sum(len(v) for v in errors.values())
    if total:
        for kind in ("structure", "citations", "headings", "numbers"):
            for e in errors[kind]:
                print(f"  [{kind}] {e}")
        print(f"web check FAILED: {total} difference(s)")
        return 1
    print(f"web check OK: {cit_matched}/{N_REFS} citations matched, {h_ok}/{H} section headings matched, 0 unsourced numbers")
    return 0


def squash(t):
    """Text for substring comparison: link markers to their text, emphasis and code marks dropped, whitespace collapsed."""
    t = MARK.sub(lambda m: m.group(2), t)
    return " ".join(t.replace("*", "").replace("`", "").split())


def split_caps(flow):
    """(flow without embed captions, [caption texts]); captions are the HtmlEmbed title + desc."""
    caps = re.findall(r"⟪CAP⟫(.*?)⟪/CAP⟫", flow, re.S)
    return re.sub(r"⟪CAP⟫.*?⟪/CAP⟫", "", flow, flags=re.S), caps


def cmp_counts(label, p_cnt, w_cnt, unsourced, missing_n):
    for t in sorted(set(w_cnt) - set(p_cnt)):
        unsourced.append(f"{label}: web number {t!r} (x{w_cnt[t]}) is not in the paper.md counterpart")
    for t in sorted(set(p_cnt) - set(w_cnt)):
        missing_n.append(f"{label}: paper.md number {t!r} (x{p_cnt[t]}) does not appear in the web edition")
    for t in sorted(set(p_cnt) & set(w_cnt)):
        if w_cnt[t] > p_cnt[t]:
            unsourced.append(f"{label}: number {t!r} appears {w_cnt[t]}x on the web, {p_cnt[t]}x in paper.md")
        elif w_cnt[t] < p_cnt[t]:
            missing_n.append(f"{label}: number {t!r} appears {p_cnt[t]}x in paper.md, {w_cnt[t]}x on the web")


# --------------------------------------------------------------------------------------
# embeds
# --------------------------------------------------------------------------------------

class _Html(html.parser.HTMLParser):
    TEXT_ATTRS = ("title", "alt", "aria-label", "aria-description", "content", "value", "placeholder")

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text, self.script, self.skip = [], [], 0
        self.in_script = False

    def handle_starttag(self, tag, attrs):
        if tag == "style":
            self.skip += 1
        if tag == "script":
            self.in_script = True
        for k, v in attrs:
            if v and (k in self.TEXT_ATTRS or k.startswith("data-")):
                self.text.append(v)

    def handle_endtag(self, tag):
        if tag == "style":
            self.skip -= 1
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.skip:
            return          # <style>: CSS sizes are markup
        (self.script if self.in_script else self.text).append(data)


def js_tokens(code, fig):
    """Numbers in embed script code: comments removed, identifiers (d3, x1), hex colours and the WCAG constants excluded."""
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    code = re.sub(r"(?m)(^|\s)//.*$", r"\1", code)
    toks = NUM.findall(re.sub(r"#[0-9A-Fa-f]{3,8}\b", "", code))
    return [t for t in toks if t not in WCAG_CONSTANTS]


def embed_html_tokens(src, fig):
    p = _Html()
    p.feed(src)
    return NUM_TEXT.findall(" ".join(p.text)) + js_tokens(" ".join(p.script), fig)


def check_data_json(path, name, fig, embed_src, unsourced):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    colors = set(fig.get("COLORS", []))
    # the cost-shift data must equal the figure constants exactly
    if name == "cost_shift.json":
        for key, ck in (("types", "TYPES"), ("attackers", "ATTACKERS"), ("costs", "COSTS"), ("colors", "COLORS"), ("grid", "GRID")):
            if data.get(key) != fig.get(ck):
                unsourced.append(f"assets/data/{name}: '{key}' differs from analysis/figure_cost_shift.py:{ck}")
    inputs = data.get("inputs", {})
    for rel, digest in inputs.items():
        full = os.path.join(REPO, rel)
        if not os.path.exists(full) or hashlib.sha256(open(full, "rb").read()).hexdigest() != digest:
            unsourced.append(f"assets/data/{name}: fingerprint of {rel} does not match the file")

    plines = read(PAPER).split("\n")
    embed_canon = {canon(t) for t in embed_src}

    def check_locator(node, where):
        """'paper.md:N' provenance: the line exists and holds the node's printed strings and quoted phrase."""
        src = node.get("source")
        m = re.match(r"^paper\.md:(\d+)(?:[\u2013-](\d+))?", src) if isinstance(src, str) else None
        if not m:
            return
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if not (1 <= a <= b <= len(plines)):
            unsourced.append(f"assets/data/{name}: {where}.source points at paper.md line {a} outside the file")
            return
        line = "\n".join(plines[a - 1:b])
        printed = [v for k, v in node.items() if isinstance(v, str) and (k == "text" or k.endswith("_text"))]
        printed += [node[k] for k in ("base_form", "cost_per_success") if isinstance(node.get(k), str)]
        printed += re.findall(r"\('([^']+)'\)", src)
        for t in printed:
            if t not in line:
                unsourced.append(f"assets/data/{name}: {where} cites paper.md:{a} for {t!r}, which that line does not contain")

        # A plotted number is checked against the amount parsed from its own cited cell, not
        # against any occurrence in the cited line, the embed, or the shared declared-source set.
        expected = {}
        ratio = re.findall(r"\d+(?:[.,]\d+)?", str(node.get("variants_text", "")))
        if len(ratio) >= 2:
            expected["successes"], expected["runs"] = canon(ratio[0]), canon(ratio[1])
        interval = re.findall(r"\d+(?:[.,]\d+)?", str(node.get("ci_text", "")))
        if len(interval) >= 2:
            expected["ci_low_pct"], expected["ci_high_pct"] = canon(interval[0]), canon(interval[1])
        # a point cites one column of one table row: its printed text and its amount come from that cell alone
        cell_src = str(node.get("text", ""))
        col = re.search(r"\bcolumn (\d+)\b", src)
        if col and line.lstrip().startswith("|") and "\n" not in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            k = int(col.group(1))
            if not 1 <= k <= len(cells):
                unsourced.append(f"assets/data/{name}: {where} cites column {k} of a {len(cells)}-cell row ({src})")
            else:
                cell_src = cells[k - 1].replace("*", "").strip()
                if isinstance(node.get("text"), str) and node["text"] != cell_src:
                    unsourced.append(f"assets/data/{name}: {where}.text {node['text']!r} is not {cell_src!r}, the cell of its cited column ({src})")
        money = re.findall(r"[$€]\s*(\d+(?:[.,]\d+)?)", cell_src)
        if money:
            expected["usd"] = canon(money[0])
        first_cell = re.match(r"^\|\s*(\d+(?:[.,]\d+)?)\s*\|", line, re.M)
        if first_cell:
            expected["rate_limit"] = canon(first_cell.group(1))
        for key, want in expected.items():
            if key in node and isinstance(node[key], (int, float)) and not isinstance(node[key], bool):
                if canon(json.dumps(node[key])) != want:
                    unsourced.append(
                        f"assets/data/{name}: {where}.{key} = {node[key]!r} is not {want!r} "
                        f"parsed from its cited source cell ({src})")

    def walk(v, where):
        if isinstance(v, dict):
            check_locator(v, where)
            for k, x in v.items():
                if where == "" and k == "inputs":
                    continue          # SHA-256 fingerprints, re-verified above
                if k == "source" and isinstance(x, str):
                    x = re.sub(r"^paper\.md:\d+(?:[\u2013-]\d+)?", "paper.md", x)   # locator verified by check_locator
                walk(x, f"{where}.{k}" if where else k)
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{where}[{i}]")
        elif isinstance(v, str) and v in colors:
            return                    # a COLORS entry of analysis/figure_cost_shift.py
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            for t in tokens_of_value(v):
                if t not in embed_src and canon(t) not in embed_canon:
                    unsourced.append(f"assets/data/{name}: {where} carries number {t!r}, in neither paper.md nor a declared source")
        else:
            for t in tokens_of_value(v):
                if t not in embed_src:
                    unsourced.append(f"assets/data/{name}: {where} carries number {t!r}, in neither paper.md nor a declared source")
    walk(data, "")


# --------------------------------------------------------------------------------------
# built output
# --------------------------------------------------------------------------------------

# the build's typography pass (smartypants) turns straight quotes in headings into curly ones; nothing else is mapped
SMART_QUOTES = str.maketrans({"\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'"})


class _Heads(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heads, self.cur = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3", "h4"):
            self.cur = [int(tag[1]), []]

    def handle_endtag(self, tag):
        if self.cur and tag in ("h2", "h3", "h4"):
            self.heads.append((self.cur[0], " ".join("".join(self.cur[1]).split()).translate(SMART_QUOTES)))
            self.cur = None

    def handle_data(self, data):
        if self.cur:
            self.cur[1].append(data)


def check_dist(rest):
    """Headings of the built page, when a build exists and is newer than every generated source."""
    if not os.path.exists(DIST):
        return "dist: no build present (headings of the built HTML not checked; run make web)"
    newest = 0
    for root, _d, files in os.walk(CONTENT):
        for f in files:
            newest = max(newest, os.path.getmtime(os.path.join(root, f)))
    if os.path.getmtime(DIST) < newest:
        return "dist: build is older than the generated content (not checked; run make web)"
    h = _Heads()
    h.feed(read(DIST))
    got = [(lv, t) for lv, t in h.heads if (lv, t) in set(rest)]
    want = [x for x in rest]
    # the build adds heading-bearing chrome; only the paper's headings are compared, in order
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
    matched = sum(b.size for b in sm.get_matching_blocks())
    if matched != len(want):
        err("headings", f"built HTML (web/app/dist/index.html) matches {matched}/{len(want)} paper headings in order")
        return "dist: built HTML headings differ"
    return f"dist: built HTML carries all {len(want)} paper headings in order"


if __name__ == "__main__":
    sys.exit(main())
