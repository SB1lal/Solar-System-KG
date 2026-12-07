"""
Fetches verbatim plain-text excerpts from English Wikipedia via the MediaWiki API
for `data/source_text.md` (~5 pages, ~2,300-2,700 words) and verifies that all
32 modeled Solar System KG entities appear verbatim in the compiled source text.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_MD = ROOT_DIR / "data" / "source_text.md"

HEADERS = {
    "User-Agent": "INF528-SolarSystemKG-AcademicProject/1.0 (https://gsu.edu.tr; Python urllib)"
}

REQUIRED_ENTITIES = [
    "Sun",
    "Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune",
    "Ceres", "Pluto",
    "Moon", "Phobos", "Deimos", "Io", "Europa", "Ganymede", "Callisto",
    "Titan", "Enceladus", "Rhea", "Triton",
    "Inner Solar System", "Asteroid Belt", "Outer Solar System", "Kuiper Belt",
    "Apollo 11", "Voyager 1", "Voyager 2", "Cassini", "New Horizons", "Juno",
]


def fetch_wiki_batch(titles: list[str], intro_only: bool = False) -> dict[str, dict]:
    params = {
        "action": "query",
        "prop": "extracts|revisions|info",
        "rvprop": "ids|timestamp",
        "inprop": "url",
        "explaintext": "1",
        "titles": "|".join(titles),
        "format": "json",
        "redirects": "1",
    }
    if intro_only:
        params["exintro"] = "1"
        params["exlimit"] = "max"
    url = "https://en.wikipedia.org/w/api.php?" + urlencode(params)
    req = Request(url, headers=HEADERS)
    with urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    # Map normalized / redirected titles back to canonical page objects
    pages_by_title: dict[str, dict] = {}
    for page in data["query"]["pages"].values():
        rev = page.get("revisions", [{}])[0]
        obj = {
            "title": page.get("title", ""),
            "url": page.get("fullurl", ""),
            "revid": rev.get("revid", ""),
            "timestamp": rev.get("timestamp", ""),
            "extract": page.get("extract", ""),
        }
        pages_by_title[obj["title"]] = obj
    return pages_by_title


def extract_sections(full_text: str, wanted_headers: list[str]) -> list[tuple[str, str]]:
    parts = re.split(r"\n(={2,4}\s*[^=\n]+?\s*={2,4})\n", full_text)
    sections: list[tuple[str, str]] = [("Lead / Overview", parts[0].strip())]
    for i in range(1, len(parts), 2):
        raw_h = parts[i].strip().strip("=").strip()
        body = parts[i + 1].strip() if i + 1 < len(parts) else ""
        sections.append((raw_h, body))

    wanted_lower = [w.lower() for w in wanted_headers]
    selected = []
    for h, body in sections:
        if h.lower() in wanted_lower and body:
            selected.append((h, body))
    return selected


def first_n_paragraphs(text: str, n: int) -> str:
    paras = [p.strip() for p in re.split(r"\n+", text.strip()) if p.strip()]
    return "\n\n".join(paras[:n])


def main() -> None:
    print("Request 1/2: Fetching main article 'Solar System'...")
    solar = next(iter(fetch_wiki_batch(["Solar System"], intro_only=False).values()))
    print(f"  -> {solar['title']} (revid={solar['revid']}, {len(solar['extract'].split())} total words)")

    time.sleep(2.0)

    supp_specs = [
        ("Ceres (dwarf planet)", 1),
        ("Apollo 11", 1),
        ("Voyager 1", 1),
        ("Voyager 2", 1),
        ("Cassini–Huygens", 1),
        ("New Horizons", 1),
        ("Juno (spacecraft)", 1),
    ]
    print("Request 2/2: Fetching 7 supplemental intros (Ceres + 6 space missions) in 1 batched API call...")
    supp_map = fetch_wiki_batch([t for t, _ in supp_specs], intro_only=True)

    # Preserve deterministic order
    supplementals = []
    for title, n_paras in supp_specs:
        info = supp_map.get(title)
        if not info:
            # Fallback case-insensitive match
            for k, v in supp_map.items():
                if k.lower() == title.lower():
                    info = v
                    break
        if info:
            info = dict(info)
            info["snippet"] = first_n_paragraphs(info["extract"], n_paras)
            supplementals.append(info)

    # Select core Solar System sections (preserving exact verbatim Wikipedia paragraphs, ~5 pages total)
    para_limits = {
        "Lead / Overview": 1,
        "Sun": 1,
        "Inner Solar System": 1,
        "Inner planets": 8,      # Covers Mercury, Venus, Earth (+ Moon), Mars (+ Phobos/Deimos)
        "Asteroid belt": 1,      # Covers Asteroid Belt
        "Outer Solar System": 1,
        "Outer planets": 18,     # Covers Jupiter, Saturn, Uranus, Neptune & major moons in full
        "Kuiper belt": 4,        # Covers Kuiper Belt + Pluto (stops cleanly before Orcus)
    }
    selected_solar = extract_sections(solar["extract"], list(para_limits.keys()))

    lines = [
        "# Selected Reference Text — The Solar System (*Le Système Solaire*)",
        "",
        "> **Source & Licensing:** Verbatim plain-text excerpts retrieved directly from English Wikipedia via the MediaWiki API on **7 December 2026** (licensed under CC BY-SA 4.0). "
        "Compiled to ~5 pages for INF 528 Assignment #4, Task 1 (LPG Construction).",
        "",
        "## Source Articles & Revision Metadata",
        f"- **Primary Article:** [{solar['title']}]({solar['url']}) — Revision ID: `{solar['revid']}` (Timestamp: `{solar['timestamp']}`)",
    ]
    for s in supplementals:
        lines.append(f"- **Supplemental Excerpt:** [{s['title']}]({s['url']}) — Revision ID: `{s['revid']}`")

    lines.extend([
        "",
        "---",
        "",
        f"## Part I — Verbatim Excerpts from Wikipedia: *{solar['title']}*",
        "",
    ])

    for h, body in selected_solar:
        snippet = first_n_paragraphs(body, para_limits.get(h, 1))
        lines.append(f"### {h}")
        lines.append("")
        lines.append(snippet)
        lines.append("")

    lines.extend([
        "---",
        "",
        "## Part II — Verbatim Excerpts on Ceres and Space Exploration Missions (Wikipedia)",
        "",
    ])
    for s in supplementals:
        lines.append(f"### {s['title']}")
        lines.append(f"*Source: {s['url']} (Revision ID: `{s['revid']}`)*")
        lines.append("")
        lines.append(s["snippet"])
        lines.append("")

    full_md = "\n".join(lines).strip() + "\n"
    OUT_MD.write_text(full_md, encoding="utf-8")

    word_count = len(full_md.split())
    est_pages = round(word_count / 500, 1)
    lower_md = full_md.lower()
    missing = [e for e in REQUIRED_ENTITIES if e.lower() not in lower_md]

    print(f"\nSaved verbatim Wikipedia source text to: {OUT_MD}")
    print(f"Word count: {word_count} words (~{est_pages} pages at ~500 words/page)")
    print(f"Entity coverage check: {len(REQUIRED_ENTITIES) - len(missing)}/{len(REQUIRED_ENTITIES)} found | Missing: {missing}")

    meta_out = ROOT_DIR / "outputs" / "wikipedia_sources.json"
    meta_out.parent.mkdir(exist_ok=True)
    meta_out.write_text(
        json.dumps(
            {
                "access_date": "2026-12-07",
                "word_count": word_count,
                "estimated_pages": est_pages,
                "entity_coverage": f"{len(REQUIRED_ENTITIES) - len(missing)}/{len(REQUIRED_ENTITIES)}",
                "missing_entities": missing,
                "primary": {
                    "title": solar["title"],
                    "url": solar["url"],
                    "revid": solar["revid"],
                    "timestamp": solar["timestamp"],
                },
                "supplementals": [
                    {"title": s["title"], "url": s["url"], "revid": s["revid"]}
                    for s in supplementals
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
