# How we inspected Network Anubhav and MySpeed: step log

Started 2026-11-30 (CARE session, round 2 of the speed-test deep dive). Each step lists what was run, what it produced, and what it shows. Arpit asked: "document each step with right cited or inferred or curated evidence. everything we do or say has to be reproducible" and "document and save every step to ensure we understand how u reach to final report or assessment".

Tags:
- **[read]**: read in a saved primary source (file and page or section given).
- **[code]**: read in TRAI's own client code, saved in `js_evidence/` (file and identifier given).
- **[measured]**: computed by a script in `scripts/` from saved data; output in `outputs/`.
- **[inference]**: our reasoning from the above; not stated by TRAI.
- **[search only]**: seen in search results or a secondary source; not verified.

Paths below are relative to `care/analysis/anubhav/` unless they start with `care/`.

## Environment

- macOS, Python 3.13 (system) for the decoder and stats scripts, run with `python3 -I`.
- A scratch virtual environment for two packages the system Python lacks: `pip install 'h3>=4,<5' duckdb` (h3 4.5.1 used). Only `default_location_check.py` and `ookla_india.py` need them.
- Machine location: US. No VPN with an Indian exit is available (only Tailscale, no exit nodes; checked with `tailscale exit-node list`). So no MySpeed test was run from an Indian IP; the method below comes from TRAI's code and documents, not from running tests.

## Step 1. Portal structure (Anubhav home page)

- Fetched `https://anubhav.trai.gov.in` (saved `js_evidence/anubhav_home.html`) and opened it in Aside Browser through `aside repl` (Playwright-style script; scripts were one-off and their outputs are quoted here).
- [read] The home page links: MySpeed dashboard `/citizen/my-speed/dashboard`, drive tests `?dataSource=idt`, a web speed test at `https://myspeed.trai.gov.in/`, Android `trai.gov.in.myspeed`, iOS id 6757907151.
- [read] The "Access SDK" dialog describes a data-access API, not a measurement kit: "The TRAI MySpeed SDK provides programmatic access to India's largest telecom performance dataset built from user data"; "Query network quality by state, district, or operator"; access by interest form, review of eligibility, then "API credentials and documentation via email". TRAI's press release (PR 149/2026) instead says the SDK "enables eligible third- party apps to integrate connectivity- measurement capabilities". The two descriptions differ; both may be true.

## Step 2. Where the map data comes from (network requests)

- In Aside Browser, loaded the dashboard and listed `performance.getEntriesByType('resource')`.
- [read] The map loads vector tiles from `https://tiles.trai.gov.in/myspeed/hex/data/-1-coverage/4/{x}/{y}.pbf?_=v20260908` and calls `https://tiles.trai.gov.in/apiv3/api/config` and `/operators`.
- [read] The `apiv3` endpoints refuse requests without signed headers: `{"detail":"Required headers missing: QOSI-Auth-PublicKey, QOSI-Auth-signature, QOSI-Auth-token"}`. The tiles need no authentication.

## Step 3. Tile URL template and layers (dashboard code)

- Downloaded the dashboard's JavaScript chunks; the relevant ones are saved in `js_evidence/` with `SHA256SUMS`. Searched them with `scripts/js_context.py <file> <regex>`.
- [code] `anubhav_1bvcblfavpr5z.js`: tile URL template `${base}/${source}/${level}/data/${operator}-${metric}/{z}/{x}/{y}.pbf?_=v20260908`, with `X={Crowdsource:"myspeed",Combined:"all"}` and `Y={h3:"hex",district:"district",state:"lsa"}`. Drive tests use `${base}/idt/data/${operator}-${tech}-${metric}...`.
- [code] Operator keys: `J={1:"airtel",5:"jio",2:"vi",4:"bsnl",3:"mtnl"}`; `-1` = all cellular operators, `-2` = fixed broadband (from the layer contents in step 5).
- [code] `anubhav_2gyrxm4rg0b5x.js`: the data-source menu has three options: "User Data Tests (UDT)", "Independent Drive Tests (IDT)", "UDT + IDT (Combined)". No other source is named.
- [code] `anubhav_41m7sb4_k93xm.js`: state and district analytics request `period:"sixmonth", trend_range:"1y"`.

## Step 4. TRAI's own description of the map (locale file)

- Saved `js_evidence/anubhav_locales_en.json` (all user-facing text of the portal).
- [read] `map.p80Note`: "P80 means that 80% of the collected samples perform better than the value displayed." `map.p90Note`: same with 90%. For a speed, the displayed "P80" is therefore the 20th percentile and "P90" the 10th percentile.
- [read] `mySpeed.networkMap.section2P1`: "India is divided into small geographic areas using a hexagonal grid."
- [read] `section3Item1-5`: invalid records and records without usable location are dropped; "Repeated or duplicate submissions do not unfairly influence the result"; "Multiple tests from the same device in the same area are treated fairly". No rule or number is given.
- [read] `section4P1`: "If there is not enough usable data for a particular area, the map may not display a value or may show it as having insufficient data." No threshold is given.
- [read] `section6P1`: "updated periodically". No time window is given for the map.
- [read] `chartInfo.*New`: trend charts cover "the past 6 months".
- [read] `map.combinedMapDescription`: in the Combined view, "When Technology is set to All, each hexagon shows the best performing technology."

## Step 5. Fetch the national tiles

- `scripts/fetch_tiles.sh <empty dir>` fetches 9 layers x 6 zoom-4 tiles (x 10-12, y 6-7; the six tiles the dashboard requests at load, covering India). Run at 2026-11-30T19:17:19Z. Saved in `raw_tiles_20261130/` with `fetch_log.txt` (HTTP code and size per tile; 204 = empty tile) and `SHA256SUMS`.
- The tiles may change; `v20260908` is the version string in the URL. Rerunning the script later may give different numbers.

## Step 6. Decode the tiles and describe the fields

- `scripts/mvt_peek.py <tile.pbf>` prints layer names, keys and the first features. The decoder is a minimal Mapbox Vector Tile (protobuf) reader written for this; it ignores geometry.
- [measured] Hexagon layers carry: `h3` (an H3 cell id; H3 is Uber's hierarchical hexagonal grid), `c` (test count), `minzoom`/`maxzoom`, `district_id`, `lsa_code`, and per technology a headline value and a `_p50` median, e.g. `dl_4G`, `dl_4G_p50`, `c_4G`; technologies 2G, 3G, 4G, 5G, NR_NSA, NR_SA. The coverage layer gives signal strength in dBm (`sig_*`).
- [measured] The H3 resolution of each cell (second hex digit of the id) runs from 3 to 10, one band of resolutions per zoom range.
- [measured] Fixed-broadband layers (`-2`) carry only `WIFI` fields (`dl_WIFI`, `c_WIFI`).
- [measured] District layer: 774 districts; LSA layer: 22 licensed service areas (LSA = DoT's telecom service region).
- [measured] Drive-test (IDT) layers carry individual samples: date, device type, manufacturer, model, OS, technology, LSA, city, RSRP, RSRQ, SINR, SS-RSRP, SS-RSRQ, SS-SINR.

## Step 7. Does the renderer hide low-count hexagons?

- [code] `anubhav_1bvcblfavpr5z.js`, function `C(e,t,r,n)`, called by `getHexFillColor`: it returns false (transparent) only if the zoom is outside `[minzoom,maxzoom]` or the count is null, NaN or 0. So a hexagon with one test is drawn. No minimum sample size is applied in the browser. Whether the server drops cells before making tiles is unknown, but step 8 shows that one-test cells are in the tiles.

## Step 8. Statistics over the tiles

- `python3 -I scripts/anubhav_stats.py raw_tiles_20261130` → `outputs/anubhav_stats_20261130.txt`. Features are deduplicated by id across tiles.
- [measured] Cellular download, resolution 8 (average cell 0.737 km², from the H3 resolution table): 58,952 cells; 53.5% hold 1 test; 85.1% hold fewer than 5; median 1 test.
- [measured] Cellular download, resolution 7 (5.16 km²): 47.2% one test; resolution 6 (36 km²): 34.8%.
- [measured] National totals (LSA layer): cellular 326,906 tests; fixed broadband 3,499,340 tests. Cellular by technology: 4G 148,750; 5G 127,718 (NSA 52,798, SA 78,817); WIFI 50,438.
- [measured] The "Cellular" layers count 50,438 tests tagged WIFI (15.4% of district-layer cellular tests; `outputs/anubhav_outliers_20261130.txt`). [inference] These are tests from phones on Wi-Fi, filed under a mobile operator.
- [measured] Headline (P80) divided by median, by LSA: cellular 0.12 to 0.21; fixed broadband 0.04 to 0.10. Example: Jammu and Kashmir cellular headline 6.114 Mbps, median 44.988 Mbps.
- [measured] Districts: cellular median 226 tests per district; 86 of 774 districts have fewer than 30 tests and 218 fewer than 100.
- [measured] In one-test cells the headline equals the median in 71,245 of 79,514 cellular download cells (so for a single test, the published value is just that test).

## Step 9. One hexagon holds half of all fixed-broadband tests

- `python3 -I scripts/anubhav_outliers.py raw_tiles_20261130` → `outputs/anubhav_outliers_20261130.txt`.
- [measured] H3 cell `883da11507fffff` (resolution 8, 0.765 km², Delhi district `0094_DL`) holds 1,762,506 fixed-broadband tests: 50.4% of the national 3,499,340. Its parents up to resolution 3 carry the same mass. Delhi LSA holds 1,913,749 fixed tests, 55% of India.
- [measured] The same cell is the busiest resolution-8 cell in the cellular layer (428 tests).
- [measured] Cell centre (h3 4.5.1 `cell_to_latlng`): 28.5648, 77.1971. OpenStreetMap Nominatim reverse geocoding: "Safdarjung Enclave, South Delhi, 110029".

## Step 10. Why: the web test's default location

- Fetched `https://myspeed.trai.gov.in/` and its JavaScript; saved `js_evidence/myspeed_web_*.js`.
- [code] `myspeed_web_page-4ba3fc34d895c112.js`, `getStandardizedLocation`: if the browser gives GPS, use it (`source:"GPS"`); else if GeoIP gives a location, use it with accuracy 1,000 m (`source:"GeoIP"`); else `{latitude:28.5658,longitude:77.197,accuracy:0,source:"Default"}`.
- [measured] `scripts/default_location_check.py` (needs h3) → `outputs/default_location_check_20261130.txt`: the default point lies in cell `883da11507fffff` at resolution 8, the 1.76 M-test cell.
- [read] TRAI's address (footer of `js_evidence/trai_privacy_policy.html`): "Tower-F, World Trade Centre, Nauroji Nagar, New Delhi: 110029". [measured] Nominatim geocodes "World Trade Centre, Nauroji Nagar" to 28.5684, 77.1938, 0.43 km from the default point.
- [inference] Tests without GPS or GeoIP are filed at a point near TRAI's office and counted as real Delhi tests. This explains the pile-up, but we have not seen TRAI's server code, so it is an inference. The server may also tag `source:"Default"`; if it does, the tiles do not filter on it.

## Step 11. The web test's method (client code)

- [code] `myspeed_web_694-935b86c3309ef74d.js`, config object `DOWNLOAD`: HTTP GET of `/dl/1000000000.file` from `https://testserver1.trai.gov.in` (unless an environment variable overrides it); `DEFAULT_THREADS:4`; `DEFAULT_WARMUP_DURATION_S:2`; `DEFAULT_MEASUREMENT_DURATION_S:5`; `DEFAULT_TIMEOUT_S:30`; `MIN_VALID_MEASUREMENT_MS:1e3`. `UPLOAD`: POST to `/ul/upload.php`, 4 threads, 2 s warm-up, 5 s measurement, `THEORETICAL_MAX_MBPS:50`.
- [code] `LATENCY`: 200 packets of 160 bytes, one per 15 ms, over WebRTC with a WebSocket fallback (port 8443).
- [code] The client fetches a "scenario" from TRAI's API (`QUICK_TEST_ID:1444`, `FULL_TEST_ID:1478`) and selects a server with `selectBestServer(latitude, longitude, isp)`. The defaults above apply unless the scenario overrides them. [inference] We could not read the live scenario: the API needs the signed headers.
- [code] Vendor names in the client: fallback server `wss://trai-test-server.mozark.ai:8443`, fallback API `https://dev-traiapi.mozark.ai`, `DEFAULT_HOST:"https://qosi-5g.fr"`, web test page `https://test.5gmark.com/kepler/`, video `Mozark-30s-720p.m3u8`; fallback server and STUN on Google Cloud addresses (34.93.140.60, 35.207.244.56). [inference] The 2026 MySpeed was built with Mozark and QoSi (the French maker of the 5Gmark app); the `QOSI-Auth-*` headers point the same way.
- [code] Submission: `user:{locationType:null}`, `sim:{... mccmnc:"null"}`; `DEFAULT_LOCATION_TYPE:"INDOOR"` in config.

## Step 12. App store listing and privacy policy

- [read] `js_evidence/appstore_myspeed_6757907151.html`: version 1.0 dated 26 Jan, 1.1 14 Feb, 1.2 6 Mar, 1.3 9 Apr, 1.4 11 Aug (year not shown on the page; the app id is new in 2026). Captures "Type of network connection (Mobile Data or Wi-Fi)", "Operator / Service Provider information", "Network technology". Apple privacy label: "Data Not Collected". A user review (21 Aug): the app "refused until the speed was restored ... If you only run app when good speed then the data is bias."
- [read] `js_evidence/trai_privacy_policy.html`: MySpeed permissions: location "To correlate your data speed with network at a given location"; phone "To collect sim count, operator name, whether you are using mobile data or Wi-Fi". Also lists a "TRAI Village QoS Survey App": "a field application used for measuring mobile network Quality of Service (QoS) in villages", GPS-tagged, OTP login, "no public sign-up facility".

## Step 13. Drive-test method

- [read] `care/sources/TRAI_IDT_Mumbai_Sep2026_IDT_MB_05112026.pdf` (Mumbai LSA, September 2026; viewer pages):
  - p. 3: TRAI engaged "M/s RedMango Analytics Pvt. Ltd."; routes "finalised based on various objective criteria like reported network performance, consumer complaints etc."
  - p. 4: 212.6 km city drive plus 7 hotspots, 23-25 Sep 2026.
  - p. 51: devices "Samsung Galaxy S23" (5G/4G/3G/2G) and "OnePlus Nord CE3" (3G/2G); software "Azenqos". Download: "500 MB File- 30 Sec Timeout, (Multithread 3- TCP Connection at a time)"; upload 250 MB, same.
  - p. 52: "Airtel server was used for ... Airtel"; "Delhi-based TRAI server was used for ... MTNL"; "RJIL server ... for RJIL"; "VIL server ... for VIL". Each operator is tested against its own server.
  - p. 56: "80th percentile (upper range) & 20th percentile (lower range) value has been calculated for download throughput".
- [measured] The 5G IDT layer on Anubhav: 2,719 samples, all model `SM-S911B` (Galaxy S23), dates 2025-04-02 to 2026-07-24 (`outputs/anubhav_outliers_20261130.txt`).
- [inference] TRAI uses "P80" for opposite ends: on Anubhav it is the value 80% of tests beat (20th percentile); in the drive-test report the 80th percentile is the "upper range".

## Step 14. Is Anubhav using Ookla data?

- [read] `care/sources/Ookla_open_data_README_20261130.md`: Ookla publishes zoom-16 web-Mercator tiles (about 610.8 m at the equator) per quarter, with `avg_d_kbps`, `avg_u_kbps`, `avg_lat_ms`, `tests`, `devices`, `quadkey`; tests only "with GPS-quality location"; mobile = cellular connection type, fixed = "non-cellular connection type (e.g. WiFi, ethernet)"; licence CC BY-NC-SA 4.0. Change log 2026-04-16: "certain geographic areas are no longer available".
- [measured] `scripts/ookla_india.py` on the Q3 2026 mobile parquet (downloaded from the README's URL pattern) → `outputs/ookla_india_mobile_2026q3.txt`: India bounding box (lat 6.5-35.7, lon 68.1-97.4, which also takes in parts of neighbouring countries) holds 561,810 tiles, 4,418,863 tests, 1,722,725 devices; 40.9% of tiles have one test. Ookla tiles around TRAI's default point show 6 to 138 tests each; no pile-up.
- Evidence that Anubhav does not use Ookla data: [code] its only data sources are UDT (MySpeed) and IDT (step 3); [measured] its grid is H3 hexagons, Ookla's is quadkey squares; its fields (signal in dBm, NR_SA/NSA split, district and LSA ids, P80 and median) are not in Ookla's open data, which gives means only; [code] the client is built on Mozark and QoSi code (step 11). [inference] Anubhav is TRAI's own data. Ookla's open data offers an independent comparison for the same areas.

## Step 15. TRAI's 2018 white paper

- Downloaded `https://trai.gov.in/sites/default/files/2024-10/measurement_wireless_data_speed_0.pdf` (74,670,870 bytes): the first `curl -m 900` stopped at 68,116,271 bytes; one resume with `curl -C -` completed it. Saved `care/sources/TRAI_2018_white_paper_measurement_wireless_data_speeds.pdf`. Text per page with `pdftotext -f N -l N -layout`. Viewer page = printed page + 6 (footer "Page N of 54" starts at viewer p. 7).
- [read] Findings are quoted with viewer pages in `care/notes/speedtest_measurement_pitfalls.md` section 2a (2017 method) and 2d (filters, aggregation, conclusions).
- [read] The word "water" does not occur in the white paper (`grep -i water` over all pages), so the round-1 "samples on water bodies" detail stays [search only].

## Step 16. Paul et al. 2021 (IMC'22 reference [43])

- `curl https://arxiv.org/pdf/2110.12038` → `care/sources/Paul2021_Ookla_inequity_arXiv2110.12038.pdf`. Read pp. 1-6 and grepped for bias, sample and income.
- [read] Income bias in test volume: 45-48 states per quarter (p. 6). Urban-rural: about 20 states after normalizing by population (pp. 5-6). Fixed broadband only (p. 2).

## Step 17. The "primarily for" quote and TRAI's 2026 coverage-map proposal

- Web search (extended) for the round-1 phrase led to TRAI's consultation paper of Aug 5, 2026 and Reliance Jio's comments. Downloaded both from trai.gov.in; saved `care/sources/TRAI_CP_05082026_QoS_draft_amendments_coverage_maps.pdf` and `care/sources/RJIL_comments_03092026_on_TRAI_CP_05082026.pdf`.
- `grep -i "primarily\|problem areas"` over per-page text: the phrase "used primarily for" occurs only in Jio's comment (viewer p. 17), followed by "network rating, benchmarking and public information"; "known problem areas" is Jio's (viewer p. 70). TRAI's paper does not contain "identifying problem areas".
- [read] TRAI's proposal: viewer pp. 25, 29-31, 44 (quotes in the notes, section 2f).

## Step 18. Ookla fixed broadband, Q3 2026

- Downloaded `https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=fixed/year=2026/quarter=3/2026-07-01_performance_fixed_tiles.parquet` (365 MB) and the mobile file (190 MB) into a scratch folder (too large to commit; the URLs are fixed by the README's pattern).
- `python scripts/ookla_india.py <parquet>` (needs duckdb) → `outputs/ookla_india_mobile_2026q3.txt`, `outputs/ookla_india_fixed_2026q3.txt`.

## Step 19. Screenshot and portal export

- `scripts/aside_screenshot.js` run with `aside repl "$(cat scripts/aside_screenshot.js)"`; the script prints the JPEG as base64, decoded with `base64 -d`. Saved `screenshots/anubhav_dashboard_20261130_coverage_layer.jpg`. The filter bar shows "Fixed broadband" selected, but the map still shows the coverage layer: filters apply only after "Apply filters", which the script did not click.
- [read] Locale keys `mySpeed.export.*`: the public export is a PDF ("Map with current visualization", "Charts & KPIs (P80 + Median)"); no CSV or test-level export.

## Open

- The time window of the hexagon map (the tiles carry no dates).
- The live test scenario (needs signed API headers).
- Whether the mobile app shares the web test's default location.
- How "repeated or duplicate submissions" are handled (no rule published).

## Step R1. Refetch on 2026-12-06 (blog refresh)

- `scripts/fetch_tiles.sh` into a scratch dir; checksums in `raw_tiles_20261206/SHA256SUMS`. 32 of 54 tiles changed (all MySpeed hex, district and LSA layers); drive-test tiles unchanged. URL version string unchanged (v20260908).
- [measured] `anubhav_stats.py` → `outputs/anubhav_stats_20261206.txt`; `anubhav_outliers.py` → `outputs/anubhav_outliers_20261206.txt`.
- Changes vs Nov 30: home-broadband tests 3,499,340 → 3,551,730; top res-8 Delhi cell (same H3 cell family, district 0094_DL) 1,762,506 → 1,789,432, still 50.4%. Mobile tests 326,906 → 337,209 (+3.2%); Wi-Fi share of mobile 15.4% → 15.0%. One-test cells at res 8: mobile speed 53.5% → 53.6%, signal 56.5% → 56.4%. Districts under 30 mobile tests 86 → 79. Jammu and Kashmir mobile P80 6.114 → 6.185, median 44.988 → 44.474. Ookla Q3 mobile tests / map mobile tests: 13.5 → 13.1.
