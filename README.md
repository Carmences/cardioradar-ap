# CardioRadar AP

**English** · [Español](README.es.md)

**A nightly engine that reviews a whole Primary Care patient list and, for every patient with cardio-renal-metabolic risk, prepares what needs to be done. Doctors and nurses only authorise.**

> We do not try to predict risk better: we already know how to calculate it. We try to turn that risk into an action that gets done, for the patient nobody is seeing today.

Team project built in 48 hours by **Grupo 46** during the Boehringer Ingelheim España hackathon (November 2026), Challenge 1: *"How many at-risk patients go unnoticed every day?"*. Not affiliated with or endorsed by Boehringer Ingelheim.

> [!WARNING]
> **Hackathon prototype. Not a medical device and not for clinical use.** All data in this repository are synthetic. The clinical validation (level 5, see below) has not been done.

![Weekly worklist](docs/img/bandeja.png)

*The user interface and the clinical documentation are in Spanish, because the tool was designed for Spanish Primary Care.*

## The clinical problem

In a Primary Care list of about 1,500 patients, many people with cardiovascular, renal or metabolic risk are not being followed up. A kidney function that drops year after year while still looking "acceptable", a missing urine albumin test in a patient with diabetes, or patients who have not come to the practice for years. The data are already in the health record, but they are scattered, and no professional has time to review 1,500 records.

In our calibrated synthetic list (1,505 patients), for example, 88 of 136 patients with diabetes had no urine albumin test in the last year, although the guidelines ask for it every year.

## What it does

Every night, for every patient on the list:

```mermaid
flowchart LR
    A[Health record<br>23 markers] --> B[Data quality<br>impossible value → quarantine]
    B --> C[Core coverage<br>markers 1-12]
    C --> D[Output 2<br>risk grade + confidence]
    D --> E[49 detection rules]
    E --> F[Output 1<br>action package]
    F --> G[Weekly list<br>with capacity cap]
    G --> H{{The professional<br>authorises or dismisses}}
    H -. the result goes back to the record .-> A
```

| | What it answers | Real example from the engine (`python -m cardioradar demo`) |
|---|---|---|
| **Output 1 · What to do and why** | Priority P0–P4, who decides, by when, and what is prepared for authorisation | "P3 · Medicine · 14 days. eGFR 68 → 52 (−24 % in 6 months). Prepared: medical review, lab request (creatinine with eGFR, urine albumin/creatinine ratio, potassium), record update." |
| **Output 2 · Overall risk grade** | G1–G4 following the ESC guidelines, with its confidence: confirmed, provisional or not classifiable | "G3 high, confirmed. SCORE2-Diabetes = 12.4 %. Core 12/12 up to date." |

- **23 markers**, split into a *core* (1–12: age, sex, smoking, blood pressure, BMI, LDL, HDL, HbA1c, creatinine/eGFR, urine albumin/creatinine ratio, total cholesterol, triglycerides) and *complementary* markers (13–23). A missing core marker is never assumed normal: the test is added to the lab request and the grade becomes "provisional". A missing complementary marker triggers nothing.
- **49 rules**, each with its trigger, what it prepares, who authorises it, when it closes and the guideline it comes from ([docs/PROTOCOLO_ACTUACION.md](docs/PROTOCOLO_ACTUACION.md)). The system never prescribes: for a treatment opportunity it prepares a summary card for the doctor.
- **Workload split between medicine and nursing**, with a weekly cap per professional. Safety cases (alarm symptom, BP ≥180/110, high potassium, hypoglycaemia) always enter the list.

![Patient card: Joan (DEMO-01)](docs/img/ficha_joan.png)

## Data

- **Calibrated synthetic list** (`data/`): 1,505 synthetic patients generated to reproduce published Spanish prevalence figures (IBERICAN, di@bet.es and others; method and sources in [docs/fuentes_datos.md](docs/fuentes_datos.md)). Patient names are fictitious.
- **Example list** (`data/ejemplo/`): 1,500 synthetic patients used by the automated tests.
- **Public datasets for validation** (levels 1 and 3): three Kaggle datasets, downloaded with `scripts/descargar_datos.sh`. They are **not redistributed** in this repository and keep their own licences.

## Method

Rules derived from clinical guidelines, not a predictive model:

- **Published equations, with no logic of our own:** SCORE2, SCORE2-OP, SCORE2-Diabetes, CKD-EPI, KDIGO classification and Life's Essential 8.
- **The "what" lives in JSON, the "when" in Python.** A nurse can change a test, a deadline or a text in `src/cardioradar/config/` without touching code. An automated test checks that every rule in the JSON has its function and vice versa.
- **No number without a source.** Each of the 54 parameters is labelled GUIDELINE, MODEL or DESIGN, with its link. The clinical documentation is generated from the configuration, and continuous integration fails if it is out of date.
- **Stateless and deterministic engine:** same data, same output. Requests already made are not repeated, dismissed proposals stay silent for 90 days, and a proposal disappears when its result arrives.
- **No dependencies:** the engine uses only the Python standard library. The interface uses Streamlit.
- **Interoperability:** proposals can be exported as draft FHIR R4 resources with LOINC codes (reference structure, not validated against a server).

## Results: validation in five levels

A guideline-based rule engine is not validated like a predictive model. The full report, with real figures, is in [docs/VALIDACION.md](docs/VALIDACION.md) and is regenerated with one command.

| Level | Against what | Result |
|---|---|---|
| 1. Verification | Published SCORE2 examples; 25,800 rows with labelled KDIGO classification | 4/4 exact; KDIGO 100 % agreement (κ = 1.00) |
| 2. Design properties | 8 invariants, 18,470 checks on the calibrated list (1,505 patients) | 0 failures |
| 3. External data | Two public datasets (7,000 rows; 1,750 patients with 4 visits) | Exploratory: AUC 0.63 of the grade against the event label |
| 4. Sensitivity | Each design decision, changed one at a time | Moving data validity from 12 to 24 months changes the priority of 8.8 % of patients |
| 5. Clinical validation | 30-case panel, shadow mode, real cohort | **Not done.** Plan and thresholds in the report |

64 automated tests run on every change with GitHub Actions.

## Limitations

- The public datasets used for validation are **synthetic**. They verify the code and rehearse the protocol; they are not clinical validation.
- The calibrated list is synthetic: its figures describe how the engine behaves, not the workload of a real practice.
- The P0–P4 scale, data validity periods, the weekly cap and the detection of discordant values are design decisions (marked `DISEÑO`) that still need validation with clinicians.
- SCORE2-Diabetes was transcribed from the article's supplementary material; it has not been checked against the official ESC calculator.
- The FHIR export has not been validated against a server.
- As a product it would be medical device software under Regulation (EU) 2017/745 (preliminary assessment: class IIa, rule 11; see [docs/regulacion_rgpd_mdr.md](docs/regulacion_rgpd_mdr.md)).

## Next version (not started)

1. Clinical validation: a 30-case double-blind panel with doctors and nurses.
2. Check SCORE2-Diabetes against the official ESC calculator.
3. Agree on data validity periods and the weekly cap with a clinical team.
4. Validate the FHIR export against a test server.

## How to run it

Requires Python 3.10 or later. From the repository folder (Windows PowerShell, macOS or Linux):

```bash
python -m pip install -r requirements.txt   # engine + Streamlit app + tests
python -m cardioradar demo                  # three reference cases in the console
python -m pytest -q                         # 64 automated tests
python -m streamlit run app/streamlit_app.py
```

The app opens in the browser with the calibrated synthetic list. To open a patient card directly: `http://localhost:8501/?paciente=DEMO-01`.

Full validation (needs `bash`; on Windows, Git Bash):

```bash
bash scripts/descargar_datos.sh             # downloads the public datasets to data/raw/
python -m cardioradar validar --pacientes data/pacientes.csv --seguimiento data/observaciones.csv
```

## Repository structure

```
├── app/              Streamlit interface: worklist by role, patient card, validation
├── src/cardioradar/  Engine and its clinical configuration (config/*.json)
├── tests/            64 automated tests
├── scripts/          Download of the public validation datasets
├── data/             Calibrated synthetic list (1,505 patients), Excel workbook and data/ejemplo/
├── docs/             Clinical, technical, product and regulatory documentation (Spanish)
└── presentaciones/   Checkpoint 2 and 3 slides (Spanish)
```

## Privacy

- **No real patient data.** Everything in `data/` is synthetic and the names are invented.
- The public datasets are not included; `.gitignore` excludes `data/raw/`, `data/privado/` and `.streamlit/secrets.toml`.
- No API keys, passwords or credentials in the repository.
- The regulatory assessment (GDPR, Spanish LOPDGDD, MDR, EU AI Act, European Health Data Space) is in [docs/regulacion_rgpd_mdr.md](docs/regulacion_rgpd_mdr.md).

## Team

Team project by Grupo 46. This repository is a copy, published with the team's permission, of our original team repository, which is private.

- **Carmen Estades**: nursing (clinical validity, care workflow and regulation).
- **Eloi Rivas**: biotechnology (engine specification, evidence and presentation).
- **Lucía Rodríguez**: data engineering (data, engine and integration).
- A fourth member contributed to the initial engine specification before leaving the team.

**My contribution (Carmen):** clinical requirements and criteria (rules, risk scales, medicine and nursing workflow, prioritisation); functional testing and review of the prototype (permissions by role, accessibility, counters, wording); management of the team repository; technical and regulatory documentation; presentations to the jury. Responsibilities by component are in [docs/propuesta_valor.md](docs/propuesta_valor.md), section 9.

## Main sources

SCORE2 and SCORE2-OP ([ESC 2021](https://academic.oup.com/eurheartj/article/42/34/3227/6358713)) · SCORE2-Diabetes and diabetes ([ESC 2023](https://academic.oup.com/eurheartj/article/44/39/4043/7238227)) · hypertension ([ESC 2024](https://academic.oup.com/eurheartj/article/45/38/3912/7741010)) · lipids ([ESC/EAS 2019](https://academic.oup.com/eurheartj/article/41/1/111/5556353)) · chronic kidney disease ([KDIGO 2024](https://kdigo.org/wp-content/uploads/2024/03/KDIGO-2024-CKD-Guideline.pdf)) · Lp(a) ([EAS 2022](https://eas-society.org/wp-content/uploads/2024/01/ehac361.pdf)) · diabetes care ([ADA Standards of Care](https://professional.diabetes.org/standards-of-care)) · lifestyle ([Life's Essential 8](https://www.ahajournals.org/doi/10.1161/CIR.0000000000001078)). Parameter by parameter in [docs/PARAMETROS.md](docs/PARAMETROS.md).

## Licence

© 2026 the CardioRadar AP team (Grupo 46). **All rights reserved.** No licence is granted to use, copy, modify or distribute this code or its documentation. You may view the repository and fork it on GitHub as allowed by GitHub's Terms of Service. The public datasets downloaded by `scripts/descargar_datos.sh` keep their own licences.
