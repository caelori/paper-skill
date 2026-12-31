"""Verify EPB identifiers and DOI metadata in UTF-8 manuscripts.

Offline misses and unavailable services remain unverified. Strict mode exits 1
for warnings or failures. Only DOI strings are submitted to remote services.
"""
import argparse
from collections import defaultdict
from http.client import HTTPException
import json
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen

INDEX = Path(__file__).resolve().parents[1] / "distillation" / "distillation_index.jsonl"
DOI = re.compile(r"""(?<!\d)10\.\d{4,9}/[^\s<>"'{}\[\]|]+""", re.I)
EPB = re.compile(r"\bEPB-\d{3}\b", re.I)
YEAR = re.compile(r"(?<![\w./-])(?:18|19|20)\d{2}(?!\d)")
AGENT = "EPB-CitationVerifier/1.0 (https://github.com/caelori/paper-skill)"


def normalize(value):
    match = DOI.search(value or "")
    if not match:
        return ""
    doi = unquote(match[0]).lower().split("?")[0].split("#")[0]
    while True:
        doi = doi.rstrip(".,:;*!~" + chr(96))
        if doi.endswith(")") and doi.count(")") > doi.count("("):
            doi = doi[:-1]
        else:
            return doi


def read_index():
    ids, dois = {}, {}
    with INDEX.open(encoding="utf-8-sig") as source:
        for line in source:
            if not line.strip():
                continue
            row = json.loads(line)
            authors = row.get("authors") or []
            record = dict(corpus_id=row["corpus_id"], doi=normalize(row.get("doi")),
                          first_author=authors[0] if authors else None, title=row.get("title"),
                          journal=row.get("journal_name"), year=row.get("publication_year"))
            ids[record["corpus_id"]] = record
            if record["doi"]:
                dois[record["doi"]] = record
    return ids, dois


def extract(text):
    """Track repeated occurrences and unambiguous years without parsing DOI digits."""
    found = defaultdict(list)
    previous = ""
    lines = text.splitlines()
    bib_year = None
    for number, line in enumerate(lines, 1):
        if re.match(r"^\s*@\w+\s*[{(]", line):
            # BibTeX fields are unordered. Look ahead only inside this entry.
            bib_year = None
            for index in range(number - 1, len(lines)):
                field = lines[index]
                if index >= number and field.lstrip().startswith(("@", "}", ")")):
                    break
                year = re.search(r'\byear\s*=\s*["{ ]*(\d{4})', field, re.I)
                if year:
                    bib_year = int(year[1])
                    break
        clean = DOI.sub(" ", line)
        years = set(map(int, YEAR.findall(clean)))
        if not years and re.match(r"^\s*(?:doi\b|https?://(?:dx\.)?doi\.org/|10\.)", line, re.I):
            years = set(map(int, YEAR.findall(previous)))
        cited = bib_year or (next(iter(years)) if len(years) == 1 else None)
        ids = {m.upper() for m in EPB.findall(clean)}
        dois = {normalize(m) for m in DOI.findall(line)} - {""}
        for key in sorted(ids | dois):
            found[key].append(dict(line=number, year=cited,
                                   paired_doi=next(iter(dois)) if key in ids and len(ids) == len(dois) == 1 else None))
        previous = "" if ids or dois else line
        if line.strip().startswith(("}", ")")) or re.search(r"^\s*@.*[})]\s*$", line):
            bib_year = None
    return found


def first(values):
    return values[0] if values else None


def metadata(service, data, doi):
    if service == "Crossref":
        row = data["message"]
        author = first(row.get("author")) or {}
        name = " ".join(filter(None, (author.get("given"), author.get("family"))))
        year = None
        for field in ("published", "published-print", "published-online", "issued"):
            parts = first((row.get(field) or {}).get("date-parts"))
            if parts and parts[0]:
                year = parts[0]
                break
        result = dict(title=first(row.get("title")), journal=first(row.get("container-title")),
                      year=year, first_author=name or author.get("name"))
        returned = row.get("DOI")
    else:
        authorship = first(data.get("authorships")) or {}
        source = (data.get("primary_location") or {}).get("source") or {}
        result = dict(title=data.get("title") or data.get("display_name"),
                      first_author=(authorship.get("author") or {}).get("display_name"),
                      journal=source.get("display_name"), year=data.get("publication_year"))
        returned = data.get("doi")
    if normalize(returned) != doi:
        raise ValueError("Response DOI does not match the request.")
    return result


class Resolver:
    """Pace all requests, including fallbacks, and cache each distinct DOI."""

    def __init__(self):
        self.cache = {}
        self.next_request = 0.0

    def resolve(self, doi):
        if doi in self.cache:
            return self.cache[doi]
        attempts = {}
        encoded = quote(doi, safe="/")
        for service, url in (
            ("Crossref", "https://api.crossref.org/works/" + encoded),
            ("OpenAlex", "https://api.openalex.org/works/https://doi.org/" + encoded),
        ):
            time.sleep(max(0, self.next_request - time.monotonic()))
            self.next_request = time.monotonic() + 0.5
            request = Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
            try:
                with urlopen(request, timeout=8) as response:
                    if response.status != 200:
                        attempts[service] = f"HTTP {response.status}"
                        continue
                    result = metadata(service, json.load(response), doi)
            except HTTPError as exc:
                attempts[service] = f"HTTP {exc.code}"
                exc.close()
            except (OSError, HTTPException, ValueError, KeyError, TypeError, AttributeError) as exc:
                attempts[service] = f"Unavailable or invalid response ({type(exc).__name__})"
            else:
                attempts[service] = "HTTP 200"
                self.cache[doi] = (service, result, attempts)
                break
        else:
            self.cache[doi] = (None, None, attempts)
        return self.cache[doi]


def verify(text, offline=False, max_live=30):
    ids, dois = read_index()
    resolver = Resolver()
    records = []
    for key, occurrences in extract(text).items():
        is_id = key.startswith("EPB-")
        local = (ids if is_id else dois).get(key)
        errors, warnings = [], []
        row = dict(identifier=key, occurrences=occurrences, corpus_match=bool(local),
                   metadata=local, source="Corpus" if local else None,
                   errors=errors, warnings=warnings)
        if is_id:
            if not local:
                errors.append("Unknown corpus identifier.")
            elif any(o["paired_doi"] and o["paired_doi"] != local["doi"] for o in occurrences):
                errors.append(f"Corpus DOI mismatch. Expected {local['doi']}.")
        elif offline:
            if not local:
                warnings.append("DOI absent from the local corpus. Live verification disabled.")
        elif len(resolver.cache) >= max_live:
            warnings.append("Live DOI limit reached.")
        else:
            source, live, attempts = resolver.resolve(key)
            row["attempts"] = attempts
            if live:
                row.update(source=source, metadata=live)
                missing = [k for k, value in live.items() if not value]
                if missing:
                    warnings.append("Missing metadata: " + ", ".join(missing))
                if local and live["year"] and local["year"] and str(local["year"]) != str(live["year"]):
                    warnings.append(f"Registry year differs from corpus year {local['year']}.")
            elif all(v == "HTTP 404" for v in attempts.values()):
                errors.append("DOI not found by either registry (HTTP 404).")
            else:
                warnings.append("Live verification inconclusive. " +
                                ", ".join(f"{k}: {v}" for k, v in attempts.items()))
        year = (row["metadata"] or {}).get("year")
        for item in occurrences:
            if year and item["year"] and str(year) != str(item["year"]):
                errors.append(f"Year mismatch on line {item['line']}: cited {item['year']}, expected {year}.")
        row["status"] = "FAIL" if errors else "WARN" if warnings else "PASS"
        records.append(row)
    statuses = {row["status"] for row in records}
    status = "FAIL" if "FAIL" in statuses else "WARN" if not records or "WARN" in statuses else "PASS"
    return dict(status=status, unique_identifiers=len(records), live_dois=len(resolver.cache),
                warnings=[] if records else ["No DOI or EPB identifiers found."], records=records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manuscript", type=Path)
    parser.add_argument("--offline-corpus-only", action="store_true")
    parser.add_argument("--max-live", type=int, default=30, help="Limit distinct live DOI lookups")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="Exit 1 for warnings or failures")
    args = parser.parse_args()
    if args.max_live < 0:
        parser.error("--max-live must be nonnegative")
    try:
        result = verify(args.manuscript.read_text(encoding="utf-8-sig"),
                        args.offline_corpus_only, args.max_live)
    except (OSError, ValueError, KeyError) as exc:
        message = f"Cannot read manuscript or corpus index ({type(exc).__name__})."
        print(json.dumps(dict(status="FAIL", error=message)) if args.json else message)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['status']} | {len(result['records'])} unique identifiers | {result['live_dois']} live lookups")
        for warning in result["warnings"]:
            print(warning)
        for row in result["records"]:
            print(f"{row['status']:4} | {row['identifier']} | {row['source'] or 'Unverified'}")
            if row["metadata"]:
                print("  " + " | ".join(str(row["metadata"].get(k) or "Unknown")
                                        for k in ("first_author", "year", "journal", "title")))
            for finding in row["errors"] + row["warnings"]:
                print("  " + finding)
    return int(args.strict and result["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
