"""Link check for paper.md (REVISION_PLAN.md Phase 7 item 2).

  python3 analysis/check_links.py [--verbose] [--selfcheck]

`--selfcheck` runs the script's own self-test — the record parser, the record audit, the tolerated
codes and the spaced second pass's merge against a stub engine — and exits 0; it is a separate entry
because the run below fetches every link `paper.md` holds.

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

Every link a pass fails, other than a tolerated refusal, is checked again, once, five seconds later,
and that spaced second attempt is the verdict: a link that answers then is not a failure, whatever
the first pass saw. archive.org refuses bursts from one client, so a bare refusal in a single pass
says nothing durable about the link. Recorded links take that second pass too — an intermittent
address is the reason a record exists — so a recorded link that answers on the second attempt is
reported as its record's `answered` state, while one that fails both attempts with a status its
record does not list is still a failure, and a link that was not retried, a tolerated refusal, keeps
what the first pass saw. A second pass lychee answers with no JSON gives no verdict and clears
nothing, so a broken attempt cannot turn a failure into an answer. The run prints how many links that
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


def merge(failures, pending, again):
    """`failures` with the second pass's verdict in place of every retried link's first-pass one.

    A retried link that is missing from `again` answered, so it stops being a failure and comes back
    in `answered`; one that is present still fails and carries the status it failed with there; a
    link that was not retried keeps what the first pass saw. `again` is None when the second pass
    did not run — lychee answered with no JSON — and then nothing is cleared on no evidence: every
    retried link keeps its first-pass failure."""
    if again is None:
        return [], dict(failures)
    answered = [url for url in pending if url not in again]
    merged = {url: status for url, status in failures.items() if url not in pending}
    merged.update((url, again[url]) for url in pending if url in again)
    return answered, merged


def retry(failures, pending, engine=check, wait=time.sleep):
    """Check every link in `pending` again, spaced, and merge the two passes with `merge()` — so the
    second attempt is the verdict and a link that answers now is dropped from the failure map.

    Returns the links that answered, the merged failure map, and whether the second pass ran at all:
    a pass lychee answered with no JSON gives no verdict, and then every first-pass failure stands
    rather than being cleared by an empty result.

    `engine` and `wait` stand in for lychee's pass and for the spacing, so the self-test can drive
    this whole path — the listing written, the second pass parsed, the merge — with no request and
    no delay."""
    with tempfile.TemporaryDirectory() as d:
        listing = pathlib.Path(d) / "links.txt"
        listing.write_text("".join(f"{url}\n" for url in sorted(pending)), encoding="utf-8")
        wait(SECOND_PASS_WAIT)
        result, again, _ = engine(str(listing))
    answered, merged = merge(failures, pending, None if result is None else again)
    return answered, merged, result is not None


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


def answered_count(total, failures, exceptions):
    """The links that answered: the scope's whole total, less every link still failing, less the
    recorded links that answered — a recorded link that answered is reported as an exception, not as
    an answer — so the four printed counts add up to the total."""
    from_failures = sum(1 for url, _, _ in exceptions if url in failures)
    return total - len(failures) - (len(exceptions) - from_failures)


def selfcheck():
    """The record parser, the record audit, the tolerated codes and the spaced second pass's merge,
    without touching the network: the merge is driven by a stub engine in place of lychee, so a link
    that fails the first pass and answers the second, and a recorded link on both paths, are pinned
    by every invocation."""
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

    # The spaced second pass, on a stub engine: no request, no delay. A link that fails the first
    # pass and answers the second must not be a failure, and must not reach the verdict as one; a
    # recorded link takes the same pass — answered on the second attempt it is its record's
    # `answered` exception, and a link that fails both attempts with a status its record does not
    # list is still an unexpected failure.
    first = {"https://flaps": (404, "Not Found"),
             "https://dead": (500, "boom"),
             "https://recorded-flaps": (404, "Not Found"),
             "https://recorded-dead": (302, "Found"),
             "https://recorded-moved": (404, "Not Found"),
             "https://blocked": (403, "Forbidden")}
    records = [("link", "https://recorded-flaps", [302, ANSWERED], "flaps"),
               ("link", "https://recorded-dead", [302, ANSWERED], "flaps"),
               ("link", "https://recorded-moved", [302, ANSWERED], "flaps")]
    scope, asked = sorted(first), {}
    second = {"https://dead": (500, "boom"), "https://recorded-dead": (302, "Found"),
              "https://recorded-moved": (404, "Not Found")}

    def engine(path):
        """lychee's second pass, stubbed: what the listing holds, and what failed there."""
        asked["links"] = pathlib.Path(path).read_text(encoding="utf-8").split()
        return {"total": len(asked["links"])}, dict(second), ""

    pending = [url for url in first if first[url][0] not in TOLERATED]
    assert "https://blocked" not in pending, pending  # a tolerated refusal is not retried
    answered, merged, ran = retry(first, pending, engine=engine, wait=lambda _: None)
    assert ran is True, "the stub answered with JSON, so the second pass ran"
    assert asked["links"] == sorted(pending), asked  # the recorded links are asked about too
    assert answered == ["https://flaps", "https://recorded-flaps"], answered
    assert merged == {"https://blocked": (403, "Forbidden"), "https://dead": (500, "boom"),
                      "https://recorded-dead": (302, "Found"),
                      "https://recorded-moved": (404, "Not Found")}, merged
    exceptions, tolerated, unexpected = triage(merged, records, scope)
    assert [(u, c) for u, c, _ in exceptions] == [("https://recorded-dead", 302),
                                                 ("https://recorded-flaps", ANSWERED)], exceptions
    assert [u for u, _, _ in tolerated] == ["https://blocked"], tolerated
    assert [(u, c) for u, c, _ in unexpected] == [("https://dead", 500),
                                                 ("https://recorded-moved", 404)], unexpected
    assert "recorded to fail" in dict((u, w) for u, _, w in unexpected)["https://recorded-moved"]
    total = len(first)
    assert answered_count(total, merged, exceptions) == 1, answered_count(total, merged, exceptions)
    assert (answered_count(total, merged, exceptions) + len(tolerated) + len(exceptions)
            + len(unexpected)) == total, (merged, exceptions, tolerated, unexpected)

    # A second pass lychee answered with no JSON gives no verdict: nothing is cleared on no evidence,
    # so every first-pass failure stands and the run reports it that way.
    blind = lambda path: (None, {}, "lychee: not json")
    answered, merged, ran = retry(first, pending, engine=blind, wait=lambda _: None)
    assert (answered, ran) == ([], False), (answered, ran)
    assert merged == first, merged


def main():
    if "--selfcheck" in sys.argv:
        selfcheck()
        print("link check self-test OK: the record parser, the record audit, the tolerated codes and "
              "the spaced second pass's merge")
        return 0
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
    # every failure that is not a tolerated refusal takes the spaced second pass, recorded links
    # included: an intermittent address is the one a record exists for, so the record is what the
    # second pass's verdict is audited against rather than a reason to skip the attempt.
    pending = [url for url in failures if failures[url][0] not in TOLERATED]
    if pending:
        answered_then, failures, ran = retry(failures, pending)
        retried = [answered_then, pending, ran]

    exceptions, tolerated, unexpected = triage(failures, records, scope)
    hosts = [(target, why) for kind, target, _, why in records if kind == "host"]

    plural = lambda n, word: f"{n} {word}" + ("s" if n != 1 else "")
    answered = answered_count(result["total"], failures, exceptions)
    print(f"link check {'OK' if not unexpected else 'FAILED'}: {result['total']} links in paper.md - "
          f"{answered} answered, {len(tolerated)} tolerated, "
          f"{plural(len(exceptions), 'documented exception')}, "
          f"{plural(len(unexpected), 'unexpected failure')}")
    print(f"  engine     {run(['lychee', '--version']).stdout.strip()}")
    print(f"  scope      every link in paper.md, code spans included: "
          f"{sum(1 for u in scope if u.startswith('http'))} remote URLs "
          f"(web.archive.org snapshots among them) and {sum(1 for u in scope if not u.startswith('http'))} local file")
    if retried:
        answered_then, pending, ran = retried
        stand = "" if ran else "; it did not answer with a result, so their first-pass failures stand"
        print(f"  retried    {plural(len(pending), 'link')} failed a first pass and were checked again "
              f"{SECOND_PASS_WAIT}s later; {len(answered_then)} answered then{stand}")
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
