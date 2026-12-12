#!/usr/bin/env python3
"""Build the Ham Bone question pool files from the official NCVEC releases.

The NCVEC publishes each pool as a .docx (questions + figures) and a .pdf.
The questions and answers are in the public domain.

Steps:
  1. Download the current .docx file for each license class.
  2. Read the questions (from the community JSON parse of the same .docx,
     maintained at russolsen/ham_radio_question_pool) and check the question
     count against NCVEC's published count.
  3. Extract the figure images from the .docx and give each its NCVEC name.
  4. Write pools/<id>.json, figures/<class>/<figure>.png and index.json.

Run:  python3 tools/build_pools.py
"""

import io
import json
import os
import re
import sys
import urllib.request
import zipfile
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

MIRROR = "https://raw.githubusercontent.com/russolsen/ham_radio_question_pool/main"

POOLS = [
    {
        "id": "technician-2026-2030",
        "licenseClass": "Technician",
        "element": 2,
        "name": "Technician 2026\u20132030",
        "validFrom": "2026-07-01",
        "validUntil": "2030-06-30",
        "examQuestions": 35,
        "passingScore": 26,
        "docx": "https://ncvec.org/downloads/2026-2030%20Technician%20Pool%20and%20Syllabus%20Public%20Release%20Feb%2019%202026.docx",
        "json": MIRROR + "/technician-2026-2030/technician-2026-2030.json",
        "expected": 409,
        "updated": "2026-02-19",
        "figures": ["T-1", "T-2", "T-3"],
        "sections": [
            ("T1", "Commission's Rules", 6),
            ("T2", "Operating Procedures", 3),
            ("T3", "Radio Wave Propagation", 3),
            ("T4", "Amateur Radio Practices", 2),
            ("T5", "Electrical Principles", 4),
            ("T6", "Electronic and Electrical Components", 4),
            ("T7", "Practical Circuits", 4),
            ("T8", "Signals and Emissions", 4),
            ("T9", "Antennas and Feed Lines", 2),
            ("T0", "Safety", 3),
        ],
    },
    {
        "id": "general-2023-2027",
        "licenseClass": "General",
        "element": 3,
        "name": "General 2023\u20132027",
        "validFrom": "2023-07-01",
        "validUntil": "2027-06-30",
        "examQuestions": 35,
        "passingScore": 26,
        "docx": "https://ncvec.org/downloads/General%20Class%20Pool%20and%20Syllabus%202023-2027%20Public%20Release%20with%206th%20Errata%20Feb%204%202026.docx",
        "json": MIRROR + "/general-2023-2027/general-2023-2027.json",
        "expected": 423,
        "updated": "2026-02-04",
        "figures": ["G7-1"],
        "sections": [
            ("G1", "Commission's Rules", 5),
            ("G2", "Operating Procedures", 5),
            ("G3", "Radio Wave Propagation", 3),
            ("G4", "Amateur Radio Practices", 5),
            ("G5", "Electrical Principles", 3),
            ("G6", "Circuit Components", 2),
            ("G7", "Practical Circuits", 3),
            ("G8", "Signals and Emissions", 3),
            ("G9", "Antennas and Feed Lines", 4),
            ("G0", "Electrical and RF Safety", 2),
        ],
    },
    {
        "id": "extra-2024-2028",
        "licenseClass": "Extra",
        "element": 4,
        "name": "Amateur Extra 2024\u20132028",
        "validFrom": "2024-07-01",
        "validUntil": "2028-06-30",
        "examQuestions": 50,
        "passingScore": 37,
        "docx": "https://ncvec.org/downloads/2024-2028%20Extra%20Class%20Question%20Pool%20and%20Syllabus%20Public%20Release%20with%204th%20Errata%20Feb%204%202026.docx",
        "json": MIRROR + "/extra-2024-2028/extra-2024-2028.json",
        "expected": 599,
        "updated": "2026-02-04",
        "figures": [
            "E5-1", "E6-1", "E6-2", "E6-3", "E7-1",
            "E7-2", "E7-3", "E9-1", "E9-2", "E9-3",
        ],
        "sections": [
            ("E1", "Commission Rules", 6),
            ("E2", "Operating Procedures", 5),
            ("E3", "Radio Wave Propagation", 3),
            ("E4", "Amateur Practices", 5),
            ("E5", "Electrical Principles", 4),
            ("E6", "Circuit Components", 6),
            ("E7", "Practical Circuits", 8),
            ("E8", "Signals and Emissions", 4),
            ("E9", "Antennas and Transmission Lines", 8),
            ("E0", "Safety", 1),
        ],
    },
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "HamBone-pool-builder/1"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def extract_figures(docx_bytes, names, out_dir):
    """NCVEC puts one figure per image, in the same order as its figure list."""
    zf = zipfile.ZipFile(io.BytesIO(docx_bytes))
    media = sorted(
        (n for n in zf.namelist() if n.startswith("word/media/")),
        key=lambda n: int(re.sub(r"\D", "", os.path.basename(n)) or 0),
    )
    if len(media) != len(names):
        raise SystemExit("figure count %d != expected %d" % (len(media), len(names)))
    os.makedirs(out_dir, exist_ok=True)
    mapping = {}
    for name, member in zip(names, media):
        ext = os.path.splitext(member)[1].lower().replace(".jpeg", ".jpg")
        data = zf.read(member)
        target = "%s%s" % (name.lower(), ext)
        with open(os.path.join(out_dir, target), "wb") as f:
            f.write(data)
        mapping[name] = target
    return mapping


def build(spec):
    print("== %s" % spec["name"])
    docx = fetch(spec["docx"])
    raw = json.loads(fetch(spec["json"]))
    if len(raw) != spec["expected"]:
        raise SystemExit(
            "%s: %d questions parsed, NCVEC publishes %d"
            % (spec["name"], len(raw), spec["expected"])
        )

    fig_dir = os.path.join(ROOT, "figures", spec["licenseClass"].lower())
    fig_files = extract_figures(docx, spec["figures"], fig_dir)

    questions = []
    seen = set()
    for q in raw:
        number = q["id"].strip().upper()
        if number in seen:
            raise SystemExit("duplicate question %s" % number)
        seen.add(number)
        answers = [a.strip() for a in q["answers"]]
        if len(answers) != 4:
            raise SystemExit("%s has %d answers" % (number, len(answers)))
        figure = (q.get("figure") or "").strip()
        figure_name = None
        if figure:
            figure_name = figure.split(".")[0].upper()
            if figure_name not in fig_files:
                raise SystemExit("%s references unknown figure %s" % (number, figure_name))
        questions.append(
            {
                "id": number,
                "question": q["question"].strip(),
                "answers": answers,
                "correct": int(q["correct"]),
                "refs": (q.get("refs") or "").strip(),
                "figure": figure_name,
            }
        )

    sections = []
    for code, title, count in spec["sections"]:
        have = sum(1 for q in questions if q["id"].startswith(code))
        if have < count * 2:
            raise SystemExit("section %s has only %d questions" % (code, have))
        sections.append({"code": code, "title": title, "examQuestions": count, "poolQuestions": have})
    total = sum(s["examQuestions"] for s in sections)
    if total != spec["examQuestions"]:
        raise SystemExit("section exam counts total %d, expected %d" % (total, spec["examQuestions"]))

    pool = {
        "schema": 1,
        "id": spec["id"],
        "name": spec["name"],
        "licenseClass": spec["licenseClass"],
        "element": spec["element"],
        "validFrom": spec["validFrom"],
        "validUntil": spec["validUntil"],
        "examQuestions": spec["examQuestions"],
        "passingScore": spec["passingScore"],
        "questionCount": len(questions),
        "source": "NCVEC Question Pool Committee (public domain)",
        "updated": spec["updated"],
        "sections": sections,
        "figures": {
            name: "figures/%s/%s" % (spec["licenseClass"].lower(), f)
            for name, f in fig_files.items()
        },
        "questions": questions,
    }
    out = os.path.join(ROOT, "pools", spec["id"] + ".json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(pool, f, ensure_ascii=False, separators=(",", ":"))
    print("   %d questions, %d figures -> %s" % (len(questions), len(fig_files), os.path.relpath(out, ROOT)))
    return pool


def main():
    pools = [build(p) for p in POOLS]
    index = {
        "schema": 1,
        "updated": date.today().isoformat(),
        "source": "NCVEC question pools, public domain",
        "pools": [
            {
                "id": p["id"],
                "name": p["name"],
                "licenseClass": p["licenseClass"],
                "element": p["element"],
                "validFrom": p["validFrom"],
                "validUntil": p["validUntil"],
                "examQuestions": p["examQuestions"],
                "passingScore": p["passingScore"],
                "questionCount": p["questionCount"],
                "updated": p["updated"],
                "poolUrl": "pools/%s.json" % p["id"],
            }
            for p in pools
        ],
    }
    with open(os.path.join(ROOT, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    print("wrote index.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
