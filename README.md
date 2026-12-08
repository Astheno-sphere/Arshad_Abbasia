# Arshad Abbasia

**Mechanical engineer · transport modeller · MSc, HiMolde**

![Computational logistics](https://img.shields.io/badge/computational-logistics-0b7285)
![Operations research](https://img.shields.io/badge/operations-research-1971c2)
![Transport modelling](https://img.shields.io/badge/transport-modelling-2b8a3e)
![Norway](https://img.shields.io/badge/geography-real_Norwegian_maps-c92a2a)
![Interactive site](https://img.shields.io/badge/site-interactive_companion-6741d9)

**Interactive companion site:** [astheno-sphere.github.io/Arshad_Abbasia/site](https://astheno-sphere.github.io/Arshad_Abbasia/site/) — search and filter across the tools, systems and Molde plates.

I build working systems for transport and logistics — not slideware. Each one below runs end to end, on real Norwegian geography and data where it claims to, and says plainly where it does not.

> **Rule I work by:** Reproduce first, pictures last. No number reaches a film, a post, or a table until it has passed a gate — and synthetic numbers are labelled synthetic.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero.svg" />
  <img alt="Arshad Abbasia — real ferry route, proof chips, gates G0-G6" src="assets/hero-light.svg" />
</picture>

---

## Systems at a glance

Five systems, one proof number each. The full story of each is under The systems below; the tools behind them are in the nine Tools sections.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/systems.svg" />
  <img alt="Five systems, one proof number in every row" src="assets/systems-light.svg" />
</picture>

---

## The systems

### 1. Robust pathways to low-emission regional mobility — the PhD engine
**[`computational_Logistics`](https://github.com/Astheno-sphere/computational_Logistics)**

- **What it does:** Estimated travel preferences (discrete choice model) drive commuters in an agent-based model, across many futures and policy packages. Each package is judged by the share of futures in which it reaches the 2050 target, and by whether it stays acceptable and affordable.
- **What runs:** DCM → ABM → ensemble → robustness, PRIM, backcast milestones. 60 futures × 25 packages in the prototype. Real OpenStreetMap networks for Molde and Kristiansund. 87 tests in CI.
- **What proves it:** The chain runs end to end and its figures are rebuilt from code. Behaviour is synthetic and parameters illustrative — the README says so; the numbers show the chain works, not what will happen in Norway.

### 2. Offshore simulation studio — paper to film, with the gates first
**[`offshore_simulations`](https://github.com/Astheno-sphere/offshore_simulations)**

- **What it does:** Operations-research papers on offshore supply vessels, ferries, helicopter crew transport, and offshore wind report results as tables. This repo turns a paper into a running simulation on a real map, checks it against physics and against the paper's own numbers, and only then renders it as a short 2.5D video.
- **What runs:** Paper → scenario.yaml → solve (PyVRP · OR-Tools · Pyomo/HiGHS) → simulate in time (SimPy) → trajectory → corrector gates → scene → render. Trajectory contract: one row per vessel per moment. Real Oslofjord coastline (4,753 coastline ways fetched); sea lanes computed from the real coastline.
- **What proves it:** Four corrector gates caught a PyVRP index change that produced a plan 35% longer than the solver's objective, plus an overloaded vessel. Both would have looked fine on screen.

### 3. NORA Build Day — a decision engine, not nine demos
**[`NORA_BUILD_DAY`](https://github.com/Astheno-sphere/NORA_BUILD_DAY)**

- **What it does:** Toolkit for Problem-Solving Day: AI Students Meet Companies (NORA + Digital Norway, 16 Dec 2026, Domus Bibliotheca, Oslo). Companies: Grieg, Siemens, FUSen, Statsbygg, Glitre Nett, Statens vegvesen. Problem statement in, defended decision out — one demo per company, baseline, then ML, then optimisation, on real Norwegian data, running offline.
- **What runs:** 25 MCP tools, CLI (nbd), GitHub Actions as the network arm (ci, daily fetch-data, weekly live-check), gates G0–G6. report.json is the only number source.
- **What proves it:** Live → cache → synthetic fallback, every output carrying its data_source. Demo numbers are from synthetic, seeded data and show the method — never presented as company results. Four of eight connectors answered live at the last check (NVDB, Trafikkdata, Brønnøysund, Entur); temperature, spot prices, and BarentsWatch AIS were still synthetic or unset.

### 4. Verifiable crypto-erasure for cross-border health data — the MSc thesis
**[`TRF-thesis`](https://github.com/Astheno-sphere/TRF-thesis)** · [TRF](https://github.com/Astheno-sphere/TRF)

- **What it does:** MSc thesis, HiMolde, submitted 27 Nov 2026. Supervisor: Prof. João Ferreira. One audit record is bound by three obligations at once — a retention floor (EHDS), a right to erasure (GDPR Art. 17), and a deletion ceiling (EHDS Art. 68(12)). The thesis writes them as constraints and shows that under an accountability reading they are jointly satisfiable.
- **What runs:** Crypto-Erasure by Invalidation — destroy a per-record payload key (AES-256-GCM) and keep accessor, event metadata, a commitment, and a logged invalidation entry in a tamper-evident Merkle log. Feasibility checker, bounded Z3 check, Streamlit viewer. Zenodo DOI 10.5281/zenodo.23819274.
- **What proves it:** Semantics I finds 95 violations across 90 of 200 records; Semantics II finds 0. 56 checks in the test suite. Not claimed: no novel cryptographic primitive, informal proofs, synthetic data, key destruction attested not proven, residue pseudonymised not anonymous.

### 5. Birdye — a natal ephemeris engine, in progress
**[`Birdye_Natal_ephimeris`](https://github.com/Astheno-sphere/Birdye_Natal_ephimeris)**

- **What it does:** A multi-stream astrology engine with a truth checker and a bird-eye visualisation: ephemeris and timekeeping first, then systems, then a check of every claim against its source.
- **What runs:** Created 4 Dec 2026. Early — listed here as work in progress, not as a finished system.
- **What proves it:** In progress; no finished-system claims.

## Also in the portfolio

| Repo | What it is |
|---|---|
| [norsk-job-hunt-](https://github.com/Astheno-sphere/norsk-job-hunt-) | Job-hunt system: warm-first doctrine, one placement identity, CV system in Norwegian |
| [NGHS-](https://github.com/Astheno-sphere/NGHS-) | Site for NGHS — Norden Global Handelhus: monochrome, IBM Plex Mono, full-bleed B&W photography |
| [Arshad_Abbasia](https://github.com/Astheno-sphere/Arshad_Abbasia) | This portfolio repo: systems, tools map and the interactive companion site |

`claude-mcp-servers` is **not** listed as a system: it holds a LICENSE only.

---

## Tools — the sections

Only tools actually used — wired, tested, or installed in a catalog row, a pyproject, or a run. Scouted tools are labelled scouted, never listed as used.

### World / Maps / GIS — the ground everything runs on

<img src="https://cdn.simpleicons.org/openstreetmap/e8a33d" width="28" title="openstreetmap" alt="openstreetmap logo" /> <img src="https://cdn.simpleicons.org/qgis/e8a33d" width="28" title="qgis" alt="qgis logo" /> <img src="https://cdn.simpleicons.org/geopandas/e8a33d" width="28" title="geopandas" alt="geopandas logo" />

Real Norwegian geography under every simulation — coastline, roads, buildings, facilities — never a stock map, never a straight line over land.

**Tools:** OpenStreetMap + Overpass (POST) · Geofabrik Norway PBF + pyrosm · OSMnx · GeoPandas · Shapely · NetworkX · pyproj · Kartverket stedsnavn API · Sodir FactMaps · scikit-image · pydelatin

**Proof:** Oslofjord: 4,753 coastline ways. Molde: 2,772 junctions, 9,178 buildings. Bergen world: 361,428 buildings. See [offshore_simulations](https://github.com/Astheno-sphere/offshore_simulations).

*Scouted, not used: Kartverket DTM, GEBCO, PMTiles, QGIS MCP.*

### Live Norway / Traffic / AIS — the data that moves

<img src="https://cdn.simpleicons.org/pandas/e8a33d" width="28" title="pandas" alt="pandas logo" />

Real timetables, vehicle positions, and ship traffic feeding the Molde film and the NORA Grieg demo.

**Tools:** Entur GTFS + Journey Planner + Vehicle Positions · BarentsWatch AIS · MovingPandas · GTFS Kit · r5py · Datashader · NVDB API v4 · Trafikkdata GraphQL · Brønnøysund (brreg)

**Proof:** Molde: 289 trips, 5,963 km, peak 67 at 07:35. See [NORA_BUILD_DAY](https://github.com/Astheno-sphere/NORA_BUILD_DAY).

*Scouted, not used: AISdb, Danish AIS datasets.*

### Weather / Sea — the conditions that cancel flights

Real wind and wave hindcast deciding whether a helicopter or vessel can actually go.

**Tools:** MET Norway NORA3 + NorKyst v3 · Frost API · xarray + netCDF4 · hvakosterstrommen spot prices · PVGIS (EU JRC)

**Proof:** One winter Dec 2024–Feb 2025, 2,160 h, wind max 30.9 m/s, Hs 0.02–11.74 m. Gribkovskaia helicopter pilot: lean 4-heli vs actual 5-heli through NORA3 winters. See [offshore_simulations](https://github.com/Astheno-sphere/offshore_simulations).

*Scouted, not used: ERA5, Copernicus Marine, OpenDrift — '24 winters' is NOT done, one winter only.*

### Solve / Optimise — the plan before the picture

<img src="https://cdn.simpleicons.org/scipy/e8a33d" width="28" title="scipy" alt="scipy logo" />

Exact and heuristic optimisation, certified on small instances, never a picture of a plan that was never solved.

**Tools:** AMPL (amplpy) + HiGHS / CBC · Pyomo + HiGHS · OR-Tools (CP-SAT, routing) · PyVRP · Biogeme · EMA Workbench + PRIM · scipy.optimize · scikit-learn · LightGBM · statsmodels

**Proof:** PhD engine: 60 futures × 25 packages, 1,500 runs. Biogeme Swissmetro LL −5214.9, N=6,768. NORA forecast MAPE 10.8% → 7.7% (synthetic). See [computational_Logistics](https://github.com/Astheno-sphere/computational_Logistics).

*Scouted, not used: ALNS, VROOM, Timefold, RL4CO.*

### Simulate — many futures, same seeds

Discrete-event simulation in time, Monte Carlo with common random numbers, closed-loop replay — the trajectory is the one table everything shares.

**Tools:** SimPy · OpenCLSim · WOMBAT + ORBIT (NREL) · Taichi · PhiFlow · PyVista · trimesh · ensemble (ours) + regret ladder

**Proof:** Offshore trajectory contract + gates 0–4; NORA gates G0–G6. See [offshore_simulations](https://github.com/Astheno-sphere/offshore_simulations).

*Scouted, not used: Mesa, salabim, Capytaine.*

### Verify / Thesis — crypto-erasure, checked by code

<img src="https://cdn.simpleicons.org/streamlit/e8a33d" width="28" title="streamlit" alt="streamlit logo" />

The MSc thesis artefact — feasibility, bounded proof, and a mechanism that keeps, erases and deletes at once.

**Tools:** Z3 · AES-256-GCM · Merkle log · Streamlit · Synthea · pytest

**Proof:** Z3 bounded check 9/9. Semantics I: 95 violations / 90 of 200 records; Semantics II: 0. 56 checks. Zenodo DOI 10.5281/zenodo.23819274. See [TRF-thesis](https://github.com/Astheno-sphere/TRF-thesis).

### Render / Video / Narrative — pictures last, numbers first

<img src="https://cdn.simpleicons.org/blender/e8a33d" width="28" title="blender" alt="blender logo" /> <img src="https://cdn.simpleicons.org/ffmpeg/e8a33d" width="28" title="ffmpeg" alt="ffmpeg logo" />

2.5D films on the real map, rendered only after the gates pass.

**Tools:** skia-python · deck.gl (TripsLayer) · Blender (bpy 5.2, low-poly glTF models, ours) · FFmpeg · Remotion · Manim · HyperFrames · GSAP · Matplotlib · Pillow

**Proof:** Molde morning v4 (whipster PASS), Oslofjord gale v10, ferry-multiplier film. Rule: no colour legend, denotation by naming; numbers from the gated run only. See [offshore_simulations](https://github.com/Astheno-sphere/offshore_simulations).

### Agent / MCP / Code — the stitching

<img src="https://cdn.simpleicons.org/github/e8a33d" width="28" title="github" alt="github logo" /> <img src="https://cdn.simpleicons.org/docker/e8a33d" width="28" title="docker" alt="docker logo" />

Skills and MCP servers that let Claude drive every system, with CI as the shared executor.

**Tools:** Claude Code skills: 11 in computational_Logistics, 9 in offshore_simulations, 17 in NORA · MCP servers (ours): Asthenosphere, AMPL (5 tools), Rhino (244 tools), NORA nbd-mcp (25 tools) · GitHub Actions · Python venvs · Node 24 · git

**Proof:** NORA PR #24 — circuit breaker + deterministic evals grader, CI green. See [NORA_BUILD_DAY](https://github.com/Astheno-sphere/NORA_BUILD_DAY).

*Scouted, not used: 3,047 harvested skill entries + 84 harvested MCP servers in the knowledge-bank — a search library, NOT a stack.*

### Design / CAD — the Abhinav spine

<img src="https://cdn.simpleicons.org/blender/e8a33d" width="28" title="blender" alt="blender logo" />

Computed figures and CAD, not decorated screenshots.

**Tools:** Rhino 8 + rhino3dm (244 tools, verified standalone) · Grasshopper / Hops · Blender 4.2 headless · CadQuery / build123d · OpenFOAM 13 (smoke test) · Abhinav poster system (135 posters reverse-engineered) · anatomy (isometric SVG figures)

**Proof:** NGHS Arkham rebuild (Inspector 92/100), Documenting Journey v6 portfolio. Limits: live Rhino bridge + Tailscale step still pending; live Grasshopper drive not yet verified. See [NGHS-](https://github.com/Astheno-sphere/NGHS-).

---

## Molde, computed on the real map

Plates from the PhD engine, built from the real OpenStreetMap network — not a stock photo. Full plates and the proposal in [`computational_Logistics`](https://github.com/Astheno-sphere/computational_Logistics).

| Freight pinch points | Where the detour goes |
|---|---|
| ![Freight pinch points](https://raw.githubusercontent.com/Astheno-sphere/computational_Logistics/main/docs/plates/01-freight-pinch-points.png) | ![Where the detour goes](https://raw.githubusercontent.com/Astheno-sphere/computational_Logistics/main/docs/plates/02-where-the-detour-goes.png) |

| Five-minute depot | Shortest loop, VRP |
|---|---|
| ![Five-minute depot](https://raw.githubusercontent.com/Astheno-sphere/computational_Logistics/main/docs/plates/03-the-five-minute-depot.png) | ![Shortest loop, VRP](https://raw.githubusercontent.com/Astheno-sphere/computational_Logistics/main/docs/plates/04-the-shortest-loop.png) |

---

## How I work

- **Reproduce, don't retype.** A paper's table is a target to hit, not a quote to paste. When a reproduction fails, the failure is the finding.
- **One contract, many tools.** The trajectory in offshore, `report.json` in NORA, the claim ledger in the thesis: one table everything shares.
- **Gates, not vibes.** Four corrector gates in the studio, G0–G6 in NORA, gated patches and a concordance check in the thesis.
- **Honest labels.** Synthetic, illustrative, attested-not-proven, scouted-not-wired — the qualifier stays attached to the number.
- **Think before coding, simplest change, surgical edits.** The Karpathy four, applied to every repo here.

---

## Honest counts — 2026-12-07

- **10 public repos, 5 stars total, 0 followers.** This profile is early. The work above is the argument, not the star count.
- **Offshore tool catalog:** 154 entries listed, **49 used (28 tested + 13 wired + 8 installed)**, 101 scouted.
- **NORA tool catalog:** 131 rows, **48 wired**, 56 candidate, 22 watch, 5 parked.
- **Knowledge-bank:** 3047 harvested skills + 84 harvested MCP servers — a search library, not a stack.
- **What is still synthetic:** the PhD prototype's behaviour and parameters; NORA's demo numbers; the thesis counts. Each repo says so in its own README.
- **What is still open:** the NORA live-data split, the offshore film's validated report, and the PhD's survey and calibration. Open is stated, not hidden.

---

## Find me

- LinkedIn: [arshad-abbasiaa](https://www.linkedin.com/in/arshad-abbasiaa/)
- ORCID: [0000-0001-9461-9442](https://orcid.org/0000-0001-9461-9442)
- Thesis demo: [trfhimolde.streamlit.app](https://trfhimolde.streamlit.app/)

## Keywords

Arshad Abbasia, computational logistics, transport modelling, operations
research, vehicle routing, robust optimisation, offshore logistics, simulation,
discrete-event simulation, sustainable energy logistics, HiMolde, Molde, Norway,
decision engine, crypto-erasure, portfolio

<!-- Generated by generate.py from systems.yaml. Do not hand-edit: edit systems.yaml and re-run. -->
