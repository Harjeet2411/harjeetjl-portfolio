"""Build journal.json for the lab's logbook from a daily-log markdown table.

Usage: python tools/build_journal.py path/to/daily-log.md [journal.json]
Rows look like `| 2026-11-27 | 10:53 | repo | what was done |` (the time column is optional).
Entries already in journal.json are kept; days in the log replace the same day.
"""
import json, re, sys
from pathlib import Path

LABELS = {
    "Harjeet2411": "GitHub profile", "Build-Forge": "Build Forge", "centralized-waf-security-platform": "WAF platform",
    "algo-vista-explore": "Algorithm visualiser", "EaseMySSH": "EaseMySSH", "harjeetjl-portfolio": "This lab",
}

def label(repo):
    if repo.startswith("nextwork-"):
        return "NextWork lab · " + repo[len("nextwork-"):].replace("-", " ")
    return LABELS.get(repo, repo)

def main(log, out="journal.json"):
    days = {}
    for line in Path(log).read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cells[0]):
            continue
        rest = cells[1:]
        if rest and re.fullmatch(r"\d{1,2}:\d{2}", rest[0]):
            rest = rest[1:]
        if len(rest) < 2:
            continue
        days.setdefault(cells[0], []).append({"p": label(rest[0]), "t": rest[1]})
    path = Path(out)
    old = {d["date"]: d for d in json.loads(path.read_text())["days"]} if path.exists() else {}
    old.update({d: {"date": d, "items": items} for d, items in days.items()})
    data = {"source": "Daily activity from Harjeet's GitHub, newest first", "days": sorted(old.values(), key=lambda d: d["date"], reverse=True)}
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(data['days'])} days in {out}")

if __name__ == "__main__":
    main(*sys.argv[1:])
