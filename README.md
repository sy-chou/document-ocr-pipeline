# Semi-Automated Archival Ingestion Pipeline: Human-in-the-Loop Document Digitization

## Overview
This repository contains a Python-based computer-assisted ingestion pipeline designed to digitize, validate, and structure legacy anthropological field notes from the 1960s. By bridging the gap between raw optical character recognition (OCR) and relational databases, this pipeline demonstrates a robust **Human-in-the-Loop (HITL)** architecture—a gold-standard workflow in both digital humanities and clinical informatics (e.g., Electronic Health Record abstraction).

## Core Engineering Challenge
Standard automated pipelines frequently fail when processing legacy typewritten documents due to historical typos, handwritten margin notes, and inconsistent spatial layouts. Relying on "magic regex" to perfectly parse unstructured archival images is fragile. 

**The Solution:** This project utilizes a hybrid architecture. The machine performs the heavy lifting of raw OCR digitization. A human expert then performs rapid QA by enforcing a strict **9-line metadata frontmatter** and a deterministic `[End of Index]` delimiter. Finally, a programmatic Python engine ingests these formatted texts, utilizing a streaming buffer to aggregate cross-page observation sessions into a clean relational database.

## 3-Phase Pipeline Architecture
The system is divided into three distinct lifecycle stages, isolating raw images, messy text, and validated data:

### Phase 1: The OCR Digitization Engine (`src/ocr_engine.py`)
* Automatically sweeps the `01_raw_images/` directory.
* Utilizes the `pytesseract` (Tesseract OCR) engine to extract raw optical characters.
* Dumps uncleaned, unstructured text logs into `02_raw_ocr_txt/`.

### Phase 2: Human-in-the-Loop Validation (Manual QA)
* A researcher reviews the raw OCR output, corrects historical typewriter typos, and standardizes the metadata using a strict spatial template (Page, Date, IDs, Chinese Characters, Pinyin, etc.).
* Observation events spanning multiple pages or splitting mid-page are capped with a deterministic `[End of Index]` tag.
* Validated files are saved to `03_proofread_txt/`.

### Phase 3: The Structured Ingestion Engine (`src/ingestion_engine.py`)
* Programmatically sweeps the validated text files, utilizing Regex to dynamically extract the frontmatter blocks (intelligently handling omitted metadata lines).
* Deploys a **Streaming Data Buffer** to hold variables in memory across multiple `.txt` files, successfully aggregating multi-page sessions into a single continuous database row.
* Deduplicates nested arrays (e.g., combining and sorting `Main_People_ID`s across 7 pages) and exports a unified `structured_database.xlsx`.

## Repository Structure & Data Privacy
> **Note on Confidentiality:** The original 1960s field notes contain restricted socio-demographic data. To maintain absolute data privacy, the actual images and texts are excluded via `.gitignore`. 

To ensure the pipeline is fully reproducible for reviewers, this repository includes a **Privacy-Preserving Data Simulator** (`src/generate_mock_documents.py`). This script dynamically generates synthetic images and pre-formatted text files so the pipeline can be executed out-of-the-box.

```text
document-metadata-ingestion-pipeline/
├── main.py                     # Master execution harness
├── data/                       # Directory structure for data lifecycles
│   ├── 01_raw_images/          
│   ├── 02_raw_ocr_txt/         
│   └── 03_proofread_txt/       
├── src/
│   ├── config.py               # Global architecture paths
│   ├── generate_mock_documents.py # Synthetic data simulator
│   ├── ocr_engine.py           
│   └── ingestion_engine.py     
└── results/
    └── structured_database.xlsx # Auto-compiled Excel output
```

## How to Run & Replicate
Ensure you have Python 3.11+ installed, alongside the system-level Tesseract OCR engine (e.g., `brew install tesseract` on macOS).

```
# 1. Clone the repository and initialize the environment
git clone [https://github.com/yourusername/document-metadata-ingestion-pipeline.git](https://github.com/yourusername/document-metadata-ingestion-pipeline.git)
cd document-metadata-ingestion-pipeline
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Execute the Master Pipeline
python main.py
```

Upon completion, the system will output a simulated `structured_database.xlsx` to the `results/` folder, proving the automated parsing, cross-file streaming buffer, and dataset compilation logic.