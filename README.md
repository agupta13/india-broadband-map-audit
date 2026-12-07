# India broadband map audit

Scripts, step log and outputs behind the counts in the post "Measure Before You Spend: What India's Broadband Regulators Can Learn From the US Experience" (Arpit Gupta, UC Santa Barbara). They let anyone repeat our analysis of the public data behind TRAI's Network Anubhav map (https://anubhav.trai.gov.in).

## What is here

| Folder | Contents |
|---|---|
| `STEPS.md` | Every step we took, tagged [read] (a saved primary source), [code] (TRAI's own client code), [measured] (a script here), [inference] (our reasoning) or [search only] |
| `scripts/` | `fetch_tiles.sh` downloads the national map tiles; `mvt_peek.py` / `mvt_dump.py` decode them; `anubhav_stats.py` and `anubhav_outliers.py` compute the counts; `default_location_check.py` locates the default test location; `ookla_india.py` compares with Ookla's open data; `js_context.py` searches TRAI's client code; `aside_*.js` are the browser scripts used to list the portal's network requests |
| `outputs/` | Script outputs from the November 30 and December 6, 2026 fetches. Every number in the post comes from the December 6 files |
| `checksums/` | SHA-256 checksums and HTTP logs for every map tile we fetched, by date |
| `trai_code_references/` | Checksums of the TRAI web pages and JavaScript files cited as [code] or [read] in STEPS.md |
| `overture/` | Our query of Overture Maps' address data (none for India) |

We do not redistribute TRAI's map tiles or website code. Fetch them yourself and compare against our checksums: a match means you have the same data we analysed; a mismatch means TRAI has changed it since.

## Reproduce the main numbers

Requirements: Python 3.11+; for `default_location_check.py` and `ookla_india.py`, `pip install 'h3>=4,<5' duckdb`.

```
bash scripts/fetch_tiles.sh tiles/          # 54 national tiles (9 layers x 6 zoom-4 tiles)
shasum -a 256 tiles/*.pbf | diff - checksums/raw_tiles_20261206/SHA256SUMS
python3 -I scripts/anubhav_stats.py tiles/      > stats.txt
python3 -I scripts/anubhav_outliers.py tiles/   > outliers.txt
python3 -I scripts/default_location_check.py tiles/
```

| Claim in the post | Where it comes from |
|---|---|
| One South Delhi patch (under 1 km²) holds 1.79 million of 3.55 million home-broadband tests | `outputs/anubhav_outliers_20261206.txt` (top res-8 cell, 50.4%); `outputs/default_location_check_20261206.txt` |
| The website records tests without a location at one fixed point inside that patch | STEPS.md steps 9-10 ([code]) |
| 56.4% of neighbourhood signal cells and 53.6% of mobile-speed cells rest on one measurement | `outputs/anubhav_stats_20261206.txt` (resolution 8 rows) |
| 79 of 774 districts have fewer than 30 mobile tests | same file, district layer |
| 15% of tests filed as mobile ran over Wi-Fi | same file, "tests by technology" |
| Jammu and Kashmir: headline "P80" 6.2 Mbps vs median 44 Mbps | same file, service-area table |
| Ookla recorded about 13 times more mobile tests in one quarter | `outputs/ookla_india_mobile_2026q3.txt` vs the map's mobile total |

## Notes

- The tiles change as TRAI adds tests; between November 30 and December 6, 2026, mobile tests grew about 3% and every finding held. The tile URL carries a version string (`v20260908` at the time of writing).
- STEPS.md was written in our working repository: paths starting `care/` point to saved sources there (news reports, TRAI and Ookla documents), which are cited in the post rather than copied here. Files named `js_evidence/...` are the TRAI pages and scripts listed in `trai_code_references/SHA256SUMS`; JavaScript chunk names change when TRAI redeploys the site.
- We could not run tests from inside India. Statements about TRAI's server-side processing are inferences; TRAI's server code is not public.

Licence: MIT for our scripts and text (see LICENSE). Data and code from TRAI, Ookla and Overture remain under their owners' terms.
