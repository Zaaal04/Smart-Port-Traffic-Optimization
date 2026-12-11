# Smart Port Traffic Optimization

An integrated research application for AIS arrival prediction, handling-time estimation, genetic scheduling, and container OCR with manual gate review.

## Working source

There is one integrated Python source file per module:

| File | Responsibility |
|---|---|
| `module1/module1.py` | AIS preparation and LSTM/iTransformer/PatchTST arrival prediction |
| `module2/module2.py` | Handling prediction and yard resource planning |
| `module3/module3.py` | Container OCR, plate evidence and manifest verification |
| `module4/module4.py` | Genetic scheduling, shared integration and interactive dashboard |

`artifacts/refactor_four_files/component_map.json` is required configuration for historical component names and saved checkpoint compatibility. It is tracked in Git. Models, datasets and results remain ordinary external files; they are not embedded in the Python source.

## Setup

Use Python 3.13 and run these commands from this folder:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

The prepared local copy already contains the required runtime assets. After cloning from GitHub, download `runtime-assets.zip` from this repository's Releases, place it in the repository root, and restore it:

```powershell
python -m zipfile -e runtime-assets.zip .
```

The expected archive size and SHA-256 are in `runtime-assets.json`. Verify the hash before extracting. The archive includes original image bytes, pretrained weights, saved predictions and two complete scenario sets. It excludes the full raw AIS training collection and historical development code, which are not required to run the supplied application.

## Run

```powershell
.venv/Scripts/python.exe module4/module4.py
```

Alternatively, double-click `Start Project.cmd`. The dashboard supports automatic replay, pause/restart, FIFO--GA benchmark execution, saved results and container-number image review.

Module 2 CSV prediction:

```powershell
.venv/Scripts/python.exe module2/module2.py --input handling_features.csv --output predictions.csv
```

Required columns: `vessel_class_code,n_containers,avg_weight_t,reefer_share,share_40ft,n_cranes`.

Full-image container OCR:

```powershell
.venv/Scripts/python.exe module3/module3.py --component module3.run_vote_gate_ocr --image gate.jpg --out module3/outputs/new_review
```

Recognition results are unconfirmed evidence for manual review. Full-image inference may take several minutes.

## Upload to GitHub

Use this folder as the repository root. The `.gitignore` excludes large assets, virtual environments, caches, local databases and generated outputs. Commit the four module files, configuration, requirements and documentation. Upload the included `runtime-assets.zip` separately as a GitHub Release asset so that a clone can reproduce the local runtime. Do not force-add the ignored dataset and model folders to ordinary Git.

No GitHub remote has been configured. Configure your repository URL before pushing. No license for the authors' project code has been selected; choose one before granting reuse rights. Third-party data/model licenses are separate.

## Evidence boundaries

- Arrival targets are geometric proxies; independent arrival-log validation is pending.
- Handling and operating worlds are synthetic.
- The OCR voting re-test recovered 118/152 codes (77.63%) on a reused 121-image benchmark; the final 81-image cohort was 74.47%.
- Pooled GA waiting was 16.2% lower than FIFO across 30 synthetic worlds; paired confidence intervals include zero.
- Truck-plate assignments and demonstration permissions are synthetic. No physical gate actuation or verified real truck/container pairing is claimed.

## Data and model attribution

TRUDI: Emre Gulsoylu and collaborators, 2025; original images under CC BY-SA 4.0. Source: https://github.com/egulsoylu/trudi . License: https://creativecommons.org/licenses/by-sa/4.0/ .

NOAA AIS source: https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/ .

Ultralytics, RapidOCR and pretrained model assets retain their upstream licenses and source receipts. See `THIRD_PARTY_NOTICES.txt` and the source metadata supplied with the runtime assets. The attribution file is retained in Git; generated datasets and model files are distributed separately.

## Packaging verification

Tested from this folder with the parent project removed from Python search paths: the dashboard rendered, a fresh FIFO--GA pair completed with both audits passing, and all 121 saved review images with 151 OCR candidates were available. `VERIFICATION.json` records the source hashes. These checks do not constitute a new accuracy study.
