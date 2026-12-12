# Ham Bone question pools

Machine-readable copies of the current NCVEC amateur radio question pools, with
the figures, for the [Ham Bone](https://github.com/N4ZXI/ham-bone) Android app.

The questions and figures are public domain, released by the NCVEC Question
Pool Committee.

## Pools

| Class | Pool | Valid | Questions | Exam | To pass | Figures |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Technician | 2026–2030 (Element 2) | 2026-07-01 – 2030-06-30 | 409 | 35 | 26 | 3 |
| General | 2023–2027 (Element 3) | 2023-07-01 – 2027-06-30 | 423 | 35 | 26 | 1 |
| Amateur Extra | 2024–2028 (Element 4) | 2024-07-01 – 2028-06-30 | 599 | 50 | 37 | 10 |

All pools include the latest NCVEC errata at build time (Technician errata of
February 19, 2026; General errata of February 4, 2026; Extra errata of
February 4, 2026).

## Files

```
index.json                     list of pools with dates and exam shape
pools/<id>.json                questions, sections, figure index
figures/<class>/<figure>.png   diagrams used by some questions
tools/build_pools.py           rebuild from the official NCVEC .docx files
```

## Pool JSON

```json
{
  "id": "technician-2026-2030",
  "licenseClass": "Technician",
  "validFrom": "2026-07-01",
  "validUntil": "2030-06-30",
  "examQuestions": 35,
  "passingScore": 26,
  "sections": [{ "code": "T1", "title": "Commission's Rules", "examQuestions": 6 }],
  "figures": { "T-1": "figures/technician/t-1.jpg" },
  "questions": [
    {
      "id": "T1A01",
      "question": "Which of the following is part of the Basis and Purpose...",
      "answers": ["...", "...", "...", "..."],
      "correct": 2,
      "refs": "[97.1]",
      "figure": null
    }
  ]
}
```

`correct` is the zero-based index into `answers`. `sections` gives the number
of exam questions per subelement, exactly as the NCVEC syllabus states. The
figure value is the figure name, e.g. `T-2`.

## Rebuild

```bash
python3 tools/build_pools.py
```

The script downloads the current NCVEC `.docx` for each pool, checks the
question count against the NCVEC announcement, extracts the figures from the
document, and writes `pools/` and `index.json`. It fails loudly if a pool is
short or a figure is missing, so a bad pool never ships.

## App update path

Ham Bone reads `index.json`, compares the `updated` value of each pool with the
local copy, downloads changed pools and their figures, and replaces
`index.json` only when every download succeeded. When the NCVEC publishes a new
pool, update the URLs and counts in `tools/build_pools.py`, run it, and commit
the result. Apps then download the new pool before the old one expires.
