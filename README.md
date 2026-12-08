# PBT — Paper 3 Pipeline (Recommender, In Silico)

Code of the article *Towards a Personalised Basal Tuner: Recommending Optimised
Basal Insulin Rates for Improved Glycaemic Control in Type 1 Diabetes*
(submitted to *Scientific Reports*). It produces every table and data figure
of the article.

| | |
|---|---|
| **Repository** | https://github.com/DanielGascaGarcia/pbt-recommender-pipeline |
| **Implementation notes** | [`docs/NOTES.md`](docs/NOTES.md) |
| **Licence** | MIT |

---

## Contents

1. [Quick start](#quick-start)
2. [What it does](#what-it-does)
3. [Data](#data)
4. [Installation](#installation)
5. [Running](#running)
6. [Where each result comes from](#where-each-result-comes-from)
7. [Other outputs](#other-outputs)
8. [Where each file lives](#where-each-file-lives)
9. [Configuration](#configuration)
10. [Reproducibility](#reproducibility)
11. [Citation](#citation)

---

## Quick start

Run the whole pipeline on the demo participant (public data; the simulator is
not run, but its virtual-patient files are read, so Py‑mgipsim is cloned at the
version used in the paper):

```bash
conda create -n pbt_test python=3.9.12
conda activate pbt_test
pip install -r requirements.txt
git clone https://github.com/illinoistech-itm/py-mgipsim.git
git -C py-mgipsim checkout b985f8c2ea385d1b2b8480957b730866e07772f1
python 17.ScriptforTestExperiment3.py demo
```

The results appear in `demo_output/`.

---

## What it does

The Personalised Basal Tuner (PBT) recommends hour‑by‑hour adjustments to a
basal insulin profile from real CGM and pump records. It evaluates them in
silico with Py‑mgipsim, on two simulated days with meals, before and after the
adjustment.

### Modules

The pipeline runs four modules, in this order:

| # | Module | Folder | Reads | Produces |
|---|---|---|---|---|
| 1 | **data** | `data/` | T1D‑UOM (Zenodo) and the clinical exports | four input files per participant in `raw/<id>/` |
| 2 | **InVivo** | `InVivo/` | `raw/` | composite day, hourly relative change and reliability, guide curve, reference glucose curve, evaluation days, virtual‑patient matching (`InVivo/processed/`, Table 1) |
| 3 | **InSilico** | `InSilico/` | `InVivo/processed/`, basal‑only runs in `simulator_runs/` | the same steps on the simulated day, the recommended basal profile, the four meal scenarios |
| 4 | **metrics** | `metrics/` | scenario results in `simulator_runs/` | metrics, statistical tests, tables and figures (`results/`) |

### Method in brief

1. **Days.** Up to 45 days of CGM data per participant are analysis days; the next two are evaluation days.
2. **Meals.** Glucose within 6 h after each of the four largest meals of each analysis day is removed.
3. **Composite day.** A 24‑hour profile of the hourly relative change of glucose, with a three‑level reliability flag based on the number of contributing days.
4. **Guide curve.** Hours not of high reliability whose value falls outside the 25th–75th percentile are set aside (interquartile trimming) and interpolated, then lightly smoothed.
5. **Virtual patient.** Each participant is matched to a Py‑mgipsim patient by daily basal insulin; its basal‑only simulation is built to follow the participant's high‑reliability hours (a manual step, checked against a written agreement criterion).
6. **Recommendation.** Steps 3–4 are applied to the simulated day, and its deviations are flattened (insulin‑on‑board model, 2‑h lead).
7. **Evaluation.** The two evaluation days are simulated with their four largest meals and boluses, before and after the recommendation.

---

## Data

17 participants from two sources, each paired with a virtual patient of
Py‑mgipsim (`pairs.csv`).

| Source | Participants | Access | How it enters the pipeline |
|---|---|---|---|
| **T1D‑UOM** | 2301, 2304, 2307, 2308, 2309 | Public, Zenodo V1.0.4 (CC BY 4.0) | Downloaded automatically by `data/S.GetZenodoData.py` |
| **Clinical** | Mann01–Mann12 (labelled Man01–Man12 in the manuscript) | On reasonable request from the corresponding authors of the study below; not redistributed here | Exports (`xt_…_man0NN_ol_sleep.txt`) placed in `Sleep XT files/`, converted by `data/S.ConvertClinicalData.py` |

The clinical participants come from the sensor‑augmented pump (open‑loop)
period of a randomised crossover trial in older adults with type 1 diabetes
(Boughton et al., *Lancet Healthy Longev* 2022, doi:10.1016/S2666-7568(22)00005-8;
Thabit et al., *Diabetes Obes Metab* 2023, doi:10.1111/dom.14914). Details of
the conversion are in [`docs/NOTES.md`](docs/NOTES.md).

The simulator inputs and outputs of all 17 participants are included in
`simulator_runs/`, so the metrics can be recomputed without running the
simulator. InVivo and InSilico read the virtual‑patient files of Py‑mgipsim
(daily basal and correction factor), so it must be cloned at the version given
in Installation even when the simulator is not run.

---

## Installation

Two Python environments, kept separate. They communicate only through CSV and
JSON files.

| Environment | Python | Runs |
|---|---|---|
| **Pipeline** | 3.9.12 | data, InVivo, InSilico and metrics |
| **Simulator** | 3.12 | [Py‑mgipsim](https://github.com/illinoistech-itm/py-mgipsim) (only to simulate again) |

Both environments were created and tested with conda (Anaconda/Miniconda), as
below; other environment managers were not used.

```bash
# Pipeline
conda create -n pbt_test python=3.9.12
conda activate pbt_test
pip install -r requirements.txt

# Simulator, cloned into the project root
conda create -n mgipsim python=3.12
conda activate mgipsim
git clone https://github.com/illinoistech-itm/py-mgipsim.git
cd py-mgipsim
git checkout b985f8c2ea385d1b2b8480957b730866e07772f1   # version used in the paper
pip install -r requirements.txt
```

> The results were produced with Py‑mgipsim at commit `b985f8c` (25 February
> 2026). The checkout above fixes that version: the virtual‑patient parameters
> read by the pipeline (daily basal for the matching, correction factor for the
> recommendation) come from its patient files. The only local change was
> `save_directory` in `pymgipsim/Settings/DefaultSettings/scenario_default.json`
> (where the simulator saves its results); it does not affect the simulations.
>
> The scripts read the virtual‑patient files from `py-mgipsim/` in the project
> root. If Py‑mgipsim is installed elsewhere, set `PYMGIPSIM_PATIENTS` to its
> `pymgipsim/VirtualPatient/Models/T1DM/ExtHovorka/Patients/` folder.

---

## Running

### Commands

From the project root, in the pipeline environment:

| Command | What it runs |
|---|---|
| `python 17.ScriptforTestExperiment3.py` | menu |
| `python 17.ScriptforTestExperiment3.py demo` | whole pipeline, demo participant (2308) |
| `python 17.ScriptforTestExperiment3.py data` | prepare `raw/` (once) |
| `python 17.ScriptforTestExperiment3.py invivo` | one module, all participants |
| `python 17.ScriptforTestExperiment3.py insilico Mann01 2308` | one module, some participants |
| `python 17.ScriptforTestExperiment3.py metrics` | metrics, tables and figures |

### Full run (with the original data)

1. Put the twelve clinical exports (`xt_…_man0NN_ol_sleep.txt`) in a folder
   named `Sleep XT files/` in the project root (see [Data](#data)). The five
   T1D‑UOM participants are downloaded from Zenodo by the `data` stage.
2. Run the four modules in order:

   ```bash
   python 17.ScriptforTestExperiment3.py data
   python 17.ScriptforTestExperiment3.py invivo
   python 17.ScriptforTestExperiment3.py insilico
   python 17.ScriptforTestExperiment3.py metrics
   ```

The simulator results of all participants are already in `simulator_runs/`,
so this run reproduces every table and figure without running the simulator.
To check it, copy `results/` before the run (e.g. to `results_github/`) and
compare afterwards: `python compare_results.py results_github results`.
The simulator is only needed to simulate again (next section).

### Simulator steps

To simulate again instead of using `simulator_runs/`, two steps are run in the
simulator environment, between modules:

| When | What is simulated | Kept in |
|---|---|---|
| **Before InSilico** | the basal‑only simulation of each participant | `simulator_runs/<id>/Simulation_<id2>/` |
| **Before metrics** | the four scenarios of each participant (two days, before and after) | `simulator_runs/<id>/Simulation_<id2>/Day<n>/Before/` and `…/After/` |

The pipeline reads `simulator_runs/` but never modifies it. Details:
[`docs/NOTES.md`](docs/NOTES.md#b-insilico-basal-recommendation-and-meal-scenarios).

### Demo

`demo` runs the four modules for participant 2308, the illustrative
participant of the article, with its simulator runs included.

- Inputs are read from `sample_data/`; every output goes to `demo_output/`.
- In demo mode the data stage runs `S.GenerateSampleData.py`, which rebuilds
  `sample_data/` from a full run when one is present (otherwise the shipped
  `sample_data/` is used), and `S.PrepareDemo.py`, which places the demo's
  simulator runs where InSilico and metrics read them.
- The clinical data are not needed, and the simulator is not run: only its
  virtual‑patient files are read (Py‑mgipsim cloned in the project root; see
  Installation).
- The files of a full run are never touched.
- The demo's tables and figures for 2308 match those of the full run.

### Running a single script

The launcher adds the project root to `PYTHONPATH`, so every script finds
`globals.py`. To run one script on its own, set it first, from the script's
module folder:

```bash
cd InVivo
$env:PYTHONPATH = "C:\path\to\the\project"   # PowerShell
# export PYTHONPATH=/path/to/the/project     # Linux / macOS
python S.BasalMatching.py
```

### Execution order

Each module has its own orchestrator, called by the launcher. The step‑by‑step
list is in [`docs/NOTES.md`](docs/NOTES.md).

| Module | Order |
|---|---|
| **data** | `S.GetZenodoData.py` → `S.ConvertClinicalData.py` → `S.CleanRawData.py` |
| **InVivo** | `17.RunAllZenodo.py` (steps 0–13, reference curve, evaluation days) → `S.BasalMatching.py` |
| **InSilico** | `17.ScriptforTestoPy-mgipsimForEGPTest.py` (steps 0–15 on the simulated day) → `S.BuildMealScenarios.py` |
| **metrics** | `S.SyncSimulatorResults.py` → `S.CollectScenarioResults.py` → `S.MealCoverage.py`, `S.InputDescriptives.py`, `S.CurveAgreement.py`, `S.TrimmingEffect.py` → `S.PowerAnalysisTest.py` → `S.SensitivityClosedLoop.py` → `G.Figures.py`, `G.CurveCheck.py`, `G.ScenarioPlot.py`, `G.TrimmingEffect.py` |

---

## Where each result comes from

Tables are written to `results/<module>/tables/` and figures to
`results/<module>/figures/`. In the tables below, paths are relative to
`results/`. The code writes every table it computes; the article reports a
selection.

### Tables of the article

| Article | Content | Script | File |
|---|---|---|---|
| **Table 1** | daily basal and bolus of each participant, and the virtual patient matched | `InVivo/S.BasalMatching.py` | `invivo/tables/Table1_basal_matching.csv` |
| **Table 2** | parameters of the virtual patients | — not generated by code: parameters of Py‑mgipsim | — |
| **Table 3** | variability, excursion and composite stability, Day 1 | `metrics/S.CollectScenarioResults.py` | `metrics/tables/Table3_Day1.csv` |
| **Table 4** | the same, Day 2 | `metrics/S.CollectScenarioResults.py` | `metrics/tables/Table4_Day2.csv` |
| **Table 5** | bias, hours within ±15%, lower‑variability hours, TIR and ΔInsulin | `metrics/S.CollectScenarioResults.py` | `metrics/tables/Table5_Safety.csv` |

### Figures of the article

| Article | Content | Script | File |
|---|---|---|---|
| **Figure 1** | relative change, participant 2308 | `InVivo/12.MergeRChBasalNoActZenodo.py` | `invivo/figures/RelativeChange_2308.png` |
| **Figure 2** | workflow diagram | — not generated by code | — |
| **Figures 3–4** | evaluation of 2308, Days 1 and 2 | `metrics/G.Figures.py` | `metrics/figures/Day1.png`, `Day2.png` |
| **Figures 5 and 8** | SD before vs after | `metrics/G.Figures.py` | `metrics/figures/VariabilityDay1.png`, `VariabilityDay2.png` |
| **Figures 6 and 9** | ΔtaMAE | `metrics/G.Figures.py` | `metrics/figures/MeanDeviationDay1.png`, `MeanDeviationDay2.png` |
| **Figures 7 and 10** | composite stability index | `metrics/G.Figures.py` | `metrics/figures/CompositeStabilityDay1.png`, `CompositeStabilityDay2.png` |

### Values quoted in the text

| Where in the article | Content | Script | File |
|---|---|---|---|
| Results | the planned one‑tailed paired *t* test on the SD, per day (95% CI, dz, Shapiro–Wilk, Wilcoxon, Bonferroni check) | `metrics/S.PowerAnalysisTest.py` | `metrics/tables/PowerAnalysisTest.csv` |
| Results | all metrics, one row per participant and day | `metrics/S.CollectScenarioResults.py` | `metrics/tables/metrics_by_participant.csv` |
| Methods | agreement between the reconstructed and simulated curves (criterion of the manual step) | `metrics/S.CurveAgreement.py` | `metrics/tables/CurveAgreement_summary.csv`, `CurveAgreement_by_participant.csv` |
| Methods, Limitations | share of carbohydrate covered by the four largest meals, and readings near meals not excluded | `metrics/S.MealCoverage.py` | `metrics/tables/MealCoverage_*.csv` |
| Methods | effect of the interquartile trimming on the guide curve | `metrics/S.TrimmingEffect.py` | `metrics/tables/TrimmingEffect_summary.csv` |
| Discussion | the planned test without the four participants who used hybrid closed‑loop systems | `metrics/S.SensitivityClosedLoop.py` | `metrics/tables/SensitivityClosedLoop.csv` |

### Data appendix of the thesis

| Content | Script | File |
|---|---|---|
| CGM coverage of the analysis days, per participant and per day | `metrics/S.InputDescriptives.py` | `metrics/tables/InputDescriptives_by_participant.csv`, `InputCoverage_by_day.csv` |
| descriptive statistics of the variables of the planned test | `metrics/S.PowerAnalysisTest.py` | `metrics/tables/PowerTestDescriptives.csv` |

### The recommended basal profile

| What | Where |
|---|---|
| Recommended profile of each participant (U/h, column `AdjustedRecIns`) | `InSilico/processed/<id>/SampledAdvised<id2>_final.csv`, written by InSilico step 14 |
| The same profile, as simulated | `simulator_runs/<id>/Simulation_<id2>/Day*/After/simulation_settings.json` (`inputs` > `basal_insulin`) |

---

## Other outputs

Diagnostic outputs, written for checking the method and not reported in the
article.

| File | Script | Content |
|---|---|---|
| `invivo/tables/RawDataCheck.csv` | `data/S.CheckRawData.py` (optional) | checks of the input files |
| `metrics/tables/CurveAgreement_by_hour.csv`, `CurveAgreement_by_reliability.csv` | `metrics/S.CurveAgreement.py` | curve agreement by hour and by reliability level |
| `metrics/tables/TrimmingEffect_by_hour.csv`, `TrimmingEffect_by_participant.csv` | `metrics/S.TrimmingEffect.py` | effect of the trimming, in detail |
| `metrics/tables/hourly_mean_and_std_<id>_Day<n>.csv`, `Day1.csv`, `Day2.csv` | `metrics/S.CollectScenarioResults.py` | hourly values behind the evaluation figures |
| `metrics/figures/CurveCheck_<id>.png` | `metrics/G.CurveCheck.py` | input curve against the reference, hours coloured by reliability |
| `metrics/figures/Scenarios_<id>.png` | `metrics/G.ScenarioPlot.py` | simulated glucose before and after, with meals and basal profile |
| `metrics/figures/TrimmingEffect_cohort.png`, `TrimmingEffect_<id>.png` | `metrics/G.TrimmingEffect.py` | effect of the trimming on the guide: every participant‑hour, and one participant over 24 h |

---

## Where each file lives

| Folder | Contents | Created by | Distributed |
|---|---|---|---|
| `data/`, `InVivo/`, `InSilico/`, `metrics/` | the code of each module | — | yes |
| `simulator_runs/` | simulator inputs and outputs of every participant; read, never modified | — | yes |
| `sample_data/` | demo input (participant 2308) | `data/S.GenerateSampleData.py` | yes |
| `results/<module>/tables/` | every table | the modules | yes, so the reported values can be checked without running the code |
| `Sleep XT files/` | clinical exports | provided on request | no |
| `results/<module>/figures/` | every figure | the modules | no |
| `raw/` | input files of each participant | data module | no |
| `data_cache/` | downloaded T1D‑UOM record | `data/S.GetZenodoData.py` | no |
| `InVivo/processed/`, `InSilico/processed/` | intermediate files of each participant | InVivo, InSilico | no |
| `InSilico/simulations/` | working copy of `simulator_runs/`, rebuilt on every run | InSilico | no |
| `logs/` | one log per participant and a summary | InVivo, InSilico | no |
| `demo_output/` | every output of the demo | demo mode | no |
| `py-mgipsim/` | the simulator | cloned separately (see Installation) | no |

```
pbt-recommender-pipeline/
├─ 17.ScriptforTestExperiment3.py   launcher
├─ globals.py                       configuration
├─ pairs.csv                        real participant → virtual patient
├─ data/                            input data: download, conversion, cleaning, checks
├─ InVivo/                          real data → composite day, guide curve, matching
├─ InSilico/                        simulated day → recommendation, meal scenarios
├─ metrics/                         metrics, tables and figures
├─ simulator_runs/                  simulator inputs and outputs of every participant
├─ sample_data/                     demo input (participant 2308)
├─ results/                         tables of every module
├─ docs/NOTES.md                    implementation notes
├─ compare_results.py               compares every table of two runs
└─ requirements.txt · CITATION.cff · RELEASE_NOTES.md · LICENSE
```

Folders that are not distributed are listed in `.gitignore`.

---

## Configuration

`globals.py`, in the project root, holds the paths, the participants and the
parameters shared by several steps. Paths are resolved relative to it, so the
repository runs as cloned.

| Setting | Value | Meaning |
|---|---|---|
| `PAIRS_FILE` | `pairs.csv` | real participant → virtual patient, and the source of each |
| `ZENODO_RECORD` | 17361905 | Zenodo record of the T1D‑UOM version used (V1.0.4) |
| `MAX_ANALYSIS_DAYS`, `RESERVED_DAYS` | 45, 2 | analysis days and evaluation days per participant |
| `N_MEALS`, `MEAL_WINDOW_HOURS` | 4, 6 | the largest meals per day, and the hours removed after each |
| `LEAD_HOURS` | 2 | each basal correction is placed this many hours before the deviation it addresses |
| `NEGATIVE_RATE_SHIFT_MIN` | 120 | a reduction larger than the rate is subtracted this many minutes earlier, never below 0 |
| `MIN_HIGH_REL_HOURS` | 6 | minimum high‑reliability hours to centre the curves in the agreement check |
| `ILLUSTRATIVE_ID` | 2308 | participant of the illustrative figures |
| `MGDL_PER_MMOL` | 18.0182 | the single unit conversion factor |
| `FIGURE_TITLES` | `False` | `False` for submission figures; `True` to render titles for local review |
| `DEMO` | — | set by the launcher in demo mode |

---

## Reproducibility

Every run starts from a clean state:

- InVivo and InSilico clear their intermediate files.
- InSilico rebuilds its working simulations from `simulator_runs/`.
- metrics uses a simulator result only if it was simulated with the settings of the current run, and rebuilds its results from scratch.

The outputs therefore depend only on the input data, the simulator results and
the code. To check that a change leaves the results unchanged, keep a copy of
`results/` and compare every table of the two runs:

```bash
python compare_results.py results_before results
```

---

## Citation

**Article**

> Gasca Garcia D, Thabit H, Nutter PW, Harper S. Towards a Personalised Basal
> Tuner: Recommending Optimised Basal Insulin Rates for Improved Glycaemic
> Control in Type 1 Diabetes. Submitted to *Scientific Reports*.

**Software** (concept DOI: always resolves to the latest version; see `CITATION.cff`)

> Gasca García D. *PBT — Paper 3 Pipeline* [Computer software]. Zenodo.
> doi:10.5281/zenodo.17410200

```bibtex
@software{gasca_garcia_pbt_paper3,
  author  = {Gasca García, Daniel},
  title   = {PBT — Paper 3 Pipeline},
  year    = {2026},
  doi     = {10.5281/zenodo.17410200},
  url     = {https://doi.org/10.5281/zenodo.17410200}
}
```

**Simulator**

> Rashid M, Cinar A. py-mgipsim: An open-source Python library for simulating
> type 1 diabetes with diverse meals and physical activities. *J Diabetes Sci
> Technol.* 2025. doi:10.1177/19322968251328664

**Dataset (T1D‑UOM)**

> Alsuhaymi A, Bilal A, Gasca Garcia D, et al. A Longitudinal Multimodal
> Dataset of Type 1 Diabetes. *Scientific Data.* 2025.
> doi:10.1038/s41597-025-05695-1. Data on Zenodo (V1.0.4):
> doi:10.5281/zenodo.17361905 (CC BY 4.0).

**Related deposits** (concept DOIs)

| Deposit | Concept DOI |
|---|---|
| Paper 1 pipeline | 10.5281/zenodo.17392920 |
| Paper 2 pipeline | 10.5281/zenodo.17393514 |
| Software compendium | 10.5281/zenodo.17675141 |

---

## Licence

MIT. See `LICENSE`.
