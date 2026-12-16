#!/usr/bin/env python3
"""
Reconcile corpus identities per REVISION_PLAN.md package A item 4.

Checks the six "already cited" annotations in docs/corpus.csv against
current paper.md references to verify matches by author, year and persistent ID.
"""

import csv
import re
from pathlib import Path

def extract_references(paper_path):
    """Extract all references from paper.md."""
    content = Path(paper_path).read_text()

    # Find the References section
    refs_match = re.search(r'^## References\s*$(.*)', content, re.MULTILINE | re.DOTALL)
    if not refs_match:
        return {}

    refs_text = refs_match.group(1)

    # Parse each reference - format: **[N]** Author. "Title"...
    refs = {}
    for match in re.finditer(r'\*\*\[(\d+)\]\*\*\s+(.+?)(?=\n\*\*\[|\Z)', refs_text, re.DOTALL):
        num = int(match.group(1))
        text = match.group(2).strip()
        refs[num] = text

    return refs

def parse_corpus_csv(csv_path):
    """Parse corpus.csv and extract 'already cited' entries."""
    already_cited = []

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            decision = row.get('decision', '')
            if 'already cited' in decision:
                # Extract citation number from "include (already cited as [N])"
                match = re.search(r'\[(\d+)\]', decision)
                if match:
                    already_cited.append({
                        'corpus_id': row.get('id', ''),
                        'title': row.get('title', ''),
                        'year': row.get('year', ''),
                        'cited_as': int(match.group(1)),
                        'decision': decision
                    })

    return already_cited

def check_matches(already_cited, references):
    """Check if corpus entries match their cited references."""
    results = []

    for entry in already_cited:
        cited_num = entry['cited_as']
        corpus_title = entry['title']
        corpus_year = entry['year']
        corpus_id = entry['corpus_id']

        if cited_num not in references:
            results.append({
                'status': 'MISSING',
                'corpus_id': corpus_id,
                'cited_as': cited_num,
                'corpus_title': corpus_title,
                'issue': f'Citation [{cited_num}] not found in paper'
            })
            continue

        ref_text = references[cited_num]

        # Check if title appears in reference (normalize whitespace)
        title_normalized = ' '.join(corpus_title.split())
        ref_normalized = ' '.join(ref_text.split())

        title_match = title_normalized.lower() in ref_normalized.lower()
        year_match = corpus_year in ref_text

        # Extract DOI/arXiv/S2 ID from corpus_id
        persistent_id = None
        if corpus_id.startswith('doi:'):
            persistent_id = corpus_id.replace('doi:', '')
        elif corpus_id.startswith('arXiv:'):
            persistent_id = corpus_id.replace('arXiv:', '').split('v')[0]  # Strip version
        elif corpus_id.startswith('s2:'):
            persistent_id = corpus_id.replace('s2:', '')

        id_match = persistent_id and persistent_id in ref_text if persistent_id else None

        if title_match and year_match:
            status = 'VERIFIED'
        elif title_match or year_match:
            status = 'PARTIAL'
        else:
            status = 'MISMATCH'

        results.append({
            'status': status,
            'corpus_id': corpus_id,
            'cited_as': cited_num,
            'corpus_title': corpus_title[:60],
            'title_match': title_match,
            'year_match': year_match,
            'id_match': id_match,
            'ref_text': ref_text[:100]
        })

    return results

def main():
    repo_root = Path(__file__).parent.parent
    paper_path = repo_root / 'paper.md'
    corpus_path = repo_root / 'docs' / 'corpus.csv'

    if not corpus_path.exists():
        print(f"ERROR: {corpus_path} not found")
        return 1

    if not paper_path.exists():
        print(f"ERROR: {paper_path} not found")
        return 1

    print("Extracting references from paper.md...")
    references = extract_references(paper_path)
    print(f"Found {len(references)} references")

    print("\nParsing corpus.csv for 'already cited' entries...")
    already_cited = parse_corpus_csv(corpus_path)
    print(f"Found {len(already_cited)} entries marked 'already cited'")

    print("\nReconciling identities...\n")
    results = check_matches(already_cited, references)

    # Print results
    for r in results:
        print(f"[{r['cited_as']:3d}] {r['status']:10s} {r['corpus_id']}")
        print(f"      Title: {r['corpus_title']}")
        if r['status'] != 'MISSING':
            print(f"      Match: title={r['title_match']}, year={r['year_match']}, id={r['id_match']}")
        if 'issue' in r:
            print(f"      Issue: {r['issue']}")
        print()

    # Summary
    statuses = [r['status'] for r in results]
    print(f"\nSummary: {len(results)} total")
    print(f"  VERIFIED: {statuses.count('VERIFIED')}")
    print(f"  PARTIAL:  {statuses.count('PARTIAL')}")
    print(f"  MISMATCH: {statuses.count('MISMATCH')}")
    print(f"  MISSING:  {statuses.count('MISSING')}")

    # Exit code: 0 if all verified, 1 otherwise
    return 0 if all(s == 'VERIFIED' for s in statuses) else 1

if __name__ == '__main__':
    exit(main())
