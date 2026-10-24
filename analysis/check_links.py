"""Link check for paper.md (REVISION_PLAN.md Phase 7 item 2).

  python3 analysis/check_links.py [--verbose]

Scope: every link `paper.md` holds, wherever it appears — body, reference list and appendices,
`web.archive.org` snapshots included (six sources have no other durable address, reference [98]
among them), and code spans included, so a URL cannot drop out of the check by being written in
backticks. Local links (the figure path) are checked too. Nothing is excluded: what does not answer
is carried in `analysis/links-exceptions.txt` with what it does instead and why, so it stays visible
in the run output instead of silently leaving the check.

Engine: `lychee` on PATH (JSON output; 0.24 verified). Two outcomes are not failures, and both are
printed with the run so neither is silent:
  * 403 and 429 — the host refused an automated client, which says nothing about whether the page
    exists for a reader.
  * a link or host recorded in `analysis/links-exceptions.txt` — a link whose address does not serve
    reliably, or a host the manuscript names as unreachable without linking it. A link record must
    still name a link `paper.md` holds and must still behave as recorded; a record that outlives its
    reason fails the check.

The links a first pass fails are checked again, once, five seconds later, and count as failures only
if that spaced second attempt fails too: archive.org refuses bursts from one client, so a bare
refusal in a single pass says nothing durable about the link. The run prints how many links that
second pass took and how many of them answered.

Exit status 1 when a link fails, a record is stale, or the exception file is malformed; 0 when every
link answers or behaves as a documented record says.
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
EXCEPTIONS = HERE / "links-exceptions.txt"

PAPER = "paper.md"
BASIC = ["lychee", "--no-progress", "--include-verbatim"]
CHECK = BASIC + ["--format", "json", "--max-concurrency", "8", "--max-retries", "3", "--timeout", "30"]
TOLERATED = {403: "refused an automated client, not a missing page",
             429: "rate-limited the automated client"}
SECOND_PASS_WAIT = 5
ANSWERED = "answered"


def values_of(field, where, problems):
    """A link record's values: status codes, and the word `answered` for an address that also serves."""
    values = []
    for value in field.split(","):
        value = value.strip()
        if not value:
            continue
        if value == ANSWERED:
            values.append(ANSWERED)
        elif value.isdigit():
            values.append(int(value))
        else:
            problems.append(f"{where}: a link record's values are status codes or `{ANSWERED}`")
            return []
    if not values:
        problems.append(f"{where}: a link record needs at least one value")
    return values


def read_exceptions(path=EXCEPTIONS):
    """The record list: `kind <TAB> target <TAB> values <TAB> why`, `#` lines are comments.
    kind `link` takes comma-separated status codes and the word `answered`; kind `host` takes `-`."""
    records, problems = [], []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        where = f"{path.name}:{n}"
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) != 4 or parts[0] not in ("link", "host"):
            problems.append(f"{where}: expected `<link|host>TAB<target>TAB<values>TAB<why>`")
            continue
        if parts[0] == "host":
            if parts[2] != "-":
                problems.append(f"{where}: a host record's values are `-` (a host is not probed)")
                continue
            records.append(("host", parts[1], ["-"], parts[3]))
            continue
        values = values_of(parts[2], where, problems)
        if values:
            records.append(("link", parts[1], values, parts[3]))
    return records, problems


def run(args):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True)


def links(paper=PAPER):
    """The links lychee extracts from paper.md — the check's own scope, not a second parser."""
    proc = run(BASIC + ["--dump", paper])
    return [line.strip() for line in proc.stdout.splitlines() if line.strip()]


def check(paper=PAPER):
    """One lychee pass over `paper`: its JSON counters, and url -> (status, text) for what failed."""
    proc = run(CHECK + [paper])
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None, {}, proc.stderr.strip()
    failures = {}
    for section in ("error_map", "timeout_map"):
        for items in (result.get(section) or {}).values():
            for item in items:
                status = item.get("status") or {}
                failures[item["url"]] = (status.get("code") or 0, status.get("text") or section)
    return result, failures, proc.stderr.strip()


def retry(failures):
    """A second, spaced pass over the failed links; a link that answers now is dropped."""
    with tempfile.TemporaryDirectory() as d:
        listing = pathlib.Path(d) / "links.txt"
        listing.write_text("".join(f"{url}\n" for url in sorted(failures)), encoding="utf-8")
        time.sleep(SECOND_PASS_WAIT)
        _, again, _ = check(str(listing))
    answered = [url for url in failures if url not in again]
    return answered, {url: again.get(url, failures[url]) for url in failures}


def triage(failures, records, scope):
    """Split the failed links into documented exceptions, tolerated refusals, and unexpected
    failures, and audit every link record: it must name a link `paper.md` holds and must still
    behave as it records, or it is stale and belongs in the failure list."""
    links_recorded = {target: values for kind, target, values, _ in records if kind == "link"}
    why_of = {target: why for _, target, _, why in records}
    exceptions, tolerated, unexpected = [], [], []
    for url in sorted(failures):
        if url in links_recorded:
            continue
        code, text = failures[url]
        if code in TOLERATED:
            tolerated.append((url, code, TOLERATED[code]))
        else:
            unexpected.append((url, code, text))
    for url in sorted(links_recorded):
        values, why = links_recorded[url], why_of[url]
        if url not in scope:
            unexpected.append((url, values[0], "names no link paper.md holds, remove the record"))
        elif url not in failures:
            if ANSWERED in values:
                exceptions.append((url, ANSWERED, why))
            else:
                unexpected.append((url, values[0],
                                   "no longer needed: the link answers now, remove the record"))
        elif failures[url][0] not in values:
            code = failures[url][0]
            note = (f"recorded to fail {values}, not this" if code
                    else f"could not be reached this run; the record says {values}")
            unexpected.append((url, code, note))
        else:
            exceptions.append((url, failures[url][0], why))
    return exceptions, tolerated, unexpected


def selfcheck():
    """The record parser, the record audit and the tolerated codes, without touching the network."""
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "e.txt"
        p.write_text("# comment\n\nlink\thttps://x\t302,answered\twhy\nhost\texample.com\t-\twhy\n"
                     "link\thttps://y\t-\tbad values\nbroken line\n", encoding="utf-8")
        records, problems = read_exceptions(p)
        assert records == [("link", "https://x", [302, ANSWERED], "why"),
                           ("host", "example.com", ["-"], "why")], records
        assert len(problems) == 2 and "e.txt:5" in problems[0] and "e.txt:6" in problems[1], problems

    records = [("link", "https://dead", [302], "loops"), ("link", "https://flappy", [302, ANSWERED], "flaps"),
               ("link", "https://wrong", [302], "recorded the wrong code"), ("link", "https://gone", [404], "no such link"),
               ("link", "https://live", [404], "answers now"), ("host", "unreachable.example", ["-"], "named, not linked")]
    scope = ["https://live", "https://dead", "https://flappy", "https://blocked", "https://wrong"]
    failures = {"https://dead": (302, "loop"), "https://wrong": (500, "boom"),
                "https://blocked": (403, "forbidden"), "https://boom": (500, "boom")}
    exceptions, tolerated, unexpected = triage(failures, records, scope)
    assert [(u, c) for u, c, _ in exceptions] == [("https://dead", 302), ("https://flappy", ANSWERED)], exceptions
    assert [u for u, _, _ in tolerated] == ["https://blocked"], tolerated
    assert sorted(u for u, _, _ in unexpected) == [
        "https://boom", "https://gone", "https://live", "https://wrong"], unexpected
    said = dict((u, w) for u, _, w in unexpected)
    assert "no longer needed" in said["https://live"] and "recorded to fail" in said["https://wrong"]
    assert "names no link" in said["https://gone"], said


def main():
    selfcheck()
    if shutil.which("lychee") is None:
        print("link check FAILED: `lychee` is not on PATH (install it, e.g. `pacman -S lychee`)")
        return 1
    records, problems = read_exceptions()
    if problems:
        print("link check FAILED: " + "; ".join(problems))
        return 1
    scope = links()

    result, failures, stderr = check()
    if result is None:
        print("link check FAILED: lychee produced no JSON result")
        print(stderr)
        return 1

    retried = []
    recorded_links = {target for kind, target, _, _ in records if kind == "link"}
    pending = [url for url in failures
               if url not in recorded_links and failures[url][0] not in TOLERATED]
    if pending:
        answered, failures = retry(failures)
        retried = [answered, pending]

    exceptions, tolerated, unexpected = triage(failures, records, scope)
    hosts = [(target, why) for kind, target, _, why in records if kind == "host"]

    plural = lambda n, word: f"{n} {word}" + ("s" if n != 1 else "")
    # a recorded link that answered is an exception, not an answer: keep the four counts adding to total
    from_failures = sum(1 for url, _, _ in exceptions if url in failures)
    answered = result["total"] - len(failures) - (len(exceptions) - from_failures)
    print(f"link check {'OK' if not unexpected else 'FAILED'}: {result['total']} links in paper.md - "
          f"{answered} answered, {len(tolerated)} tolerated, "
          f"{plural(len(exceptions), 'documented exception')}, "
          f"{plural(len(unexpected), 'unexpected failure')}")
    print(f"  engine     {run(['lychee', '--version']).stdout.strip()}")
    print(f"  scope      every link in paper.md, code spans included: "
          f"{sum(1 for u in scope if u.startswith('http'))} remote URLs "
          f"(web.archive.org snapshots among them) and {sum(1 for u in scope if not u.startswith('http'))} local file")
    if retried:
        answered, pending = retried
        print(f"  retried    {plural(len(pending), 'link')} failed a first pass and were checked again "
              f"{SECOND_PASS_WAIT}s later; {len(answered)} answered then")
    for url, code, why in tolerated:
        print(f"  tolerated  [{code}] {url} - {why}")
    for url, code, why in exceptions:
        print(f"  exception  [{code}] {url} - {why}")
    for target, why in hosts:
        print(f"  documented {target} is unreachable and unlinked - {why}")
    for url, code, why in unexpected:
        observed = f"[{code}]" if code else "[unreachable this run]"
        print(f"  FAILED     {observed} {url} - {why}")
    if "--verbose" in sys.argv:
        for line in stderr.splitlines():
            print(f"  lychee     {line}")
    return 1 if unexpected else 0


if __name__ == "__main__":
    sys.exit(main())
