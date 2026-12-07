# INF 528 Assignment #4 — Solar System Knowledge Graph & GraphRAG Chatbot

**Topic:** The Solar System (*Le Système Solaire*)  
**Author:** Seyit Bilal Çelik (17411007)  
**Course:** INF 528 — Advanced Topics in Computer Engineering (Galatasaray University)

This repository demonstrates the complete transformation:

> **Labeled Property Graph (LPG) + RDFS Ontology + Cypher Inference = Knowledge Graph (KG)**

followed by a **GraphRAG (Text2Cypher)** chatbot pipeline:

> **User Question → LLM (`gemini-3.5-flash-lite`, Text2Cypher) → Neo4j → LLM (Grounded Answer with Explicit/Inferred Provenance)**

---

## Repository Structure

```text
.
├── .env.example                                  # Environment variable template (no secrets committed)
├── .gitignore                                    # Excludes .env, .venv, caches
├── README.md                                     # Setup and execution instructions
├── requirements.txt                              # Python dependencies
├── data/
│   ├── source_text.md                            # ~5-page verbatim English Wikipedia corpus (2,922 words, 32/32 entities)
│   └── entity_relationship_list.md               # Flat list of 32 entities and 48 explicit relationships
├── cypher/
│   ├── 01_lpg_create.cypher                      # Task 1: Pure LPG CREATE statements (32 nodes, 48 rels)
│   ├── 02_ontology_links_and_validation.cypher   # Task 2: INSTANCE_OF links + RDFS domain/range validation
│   ├── 03_inference_rules.cypher                 # Task 2: Cypher inference rules (inferred: true)
│   └── solar_system_full_export.cypher           # Complete reproducible Cypher export (LPG + Ontology + Inference)
├── ontology/
│   ├── build_ontology.py                         # Generates RDFS ontology (.ttl) using Python rdflib
│   ├── solar_system.ttl                          # RDFS ontology in Turtle format
│   └── load_ontology_neo4j.py                    # Loads .ttl into Neo4j via rdflib-neo4j + runs validation & inference
├── chatbot/
│   ├── graphrag_chatbot.py                       # Reusable GraphRAG (Text2Cypher) chatbot module
│   └── Solar_System_GraphRAG_Chatbot.ipynb       # Google Colab-compatible notebook with full 5-type test suite
├── outputs/
│   ├── kg_pipeline_summary.json                  # Live Neo4j node/relationship/validation/inference counts
│   ├── chatbot_test_results.json                 # Saved 9-query GraphRAG evaluation results (T1–T9)
│   └── wikipedia_sources.json                    # MediaWiki revision metadata for verbatim source text
├── scripts/
│   ├── fetch_wikipedia_source.py                 # Fetches verbatim Wikipedia Solar System corpus via MediaWiki API
│   ├── run_pipeline_and_tests.py                 # End-to-end verification and test runner
│   ├── build_notebook.py                         # Generates the Colab-compatible chatbot notebook
│   ├── execute_notebook.py                       # Executes the notebook end-to-end with saved outputs
│   └── generate_figures.py                       # Generates 300 DPI LPG, KG, and GraphRAG pipeline figures
├── report/
│   ├── fig1a_lpg.png / fig1b_kg.png / fig2_*.png # High-resolution architecture & graph figures
│   └── Solar_System_KG_Report.pdf                # Final PDF report + References + AI-use note + Appendices 1–5
└── presentation/
    └── Solar_System_KG_Presentation.pdf          # Final minimalist 10-minute presentation deck (PDF)
```

---

## Prerequisites

1. **Neo4j** (Local Neo4j Desktop / Server 5.x, or Neo4j Aura Free).
   - Create an empty database (e.g., `solarsystem` or `neo4j`).
2. **Python 3.10+** (tested on Python 3.12).
3. **Gemini API Key** from [Google AI Studio](https://aistudio.google.com/apikey) (free tier is sufficient).

---

## Quick Start (Local Execution)

### 1. Clone & Create Virtual Environment
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Credentials (`.env`)
Copy `.env.example` to `.env` and fill in your Neo4j credentials and `GEMINI_API_KEY`:
```bash
cp .env.example .env
```
> **Security Note:** `.env` is ignored by `.gitignore`. Never commit API keys or database passwords.

### 3. Build the RDFS Ontology (`.ttl`)
```bash
python ontology/build_ontology.py
```
This creates `ontology/solar_system.ttl` with 3 top-level `rdfs:Class` definitions (`CelestialBody`, `Region`, `SpaceMission`), 4 `rdfs:subClassOf` classes (`Star`, `Planet`, `DwarfPlanet`, `Moon`), and `rdfs:domain` / `rdfs:range` declarations for all 6 relationship types.

### 4. Build the LPG, Load the Ontology via `rdflib-neo4j`, Validate & Run Inference
```bash
python ontology/load_ontology_neo4j.py
```
This script:
1. Executes `cypher/01_lpg_create.cypher` to construct the pure LPG (32 nodes, 48 explicit relationships).
2. Loads `ontology/solar_system.ttl` into Neo4j using **`rdflib-neo4j`** (`Neo4jStore` + `Neo4jStoreConfig`).
3. Links every domain node to its corresponding ontology class via `:INSTANCE_OF`.
4. Runs the Cypher RDFS `domain`/`range` validation query (respecting `rdfs:subClassOf*`) and reports any violations.
5. Executes the Cypher inference rules (`ORBITS_SUN_INDIRECTLY` and `INDIRECTLY_LOCATED_IN`, all tagged with `inferred: true`), creating 22 new inferred relationships.

*(Alternatively, `cypher/solar_system_full_export.cypher` can be executed directly in Neo4j Browser to reproduce the entire Knowledge Graph.)*

### 5. Run the GraphRAG Chatbot & Test Suite
* **Interactive CLI chatbot:**
  ```bash
  python chatbot/graphrag_chatbot.py
  ```
* **Automated 9-query evaluation runner:**
  ```bash
  python scripts/run_pipeline_and_tests.py
  ```
* **Interactive Notebook (Google Colab / Jupyter):**
  Open `chatbot/Solar_System_GraphRAG_Chatbot.ipynb`.
  - In **Google Colab (cloud)**, store `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE`, and `GEMINI_API_KEY` in **Colab Secrets** (using a Neo4j Aura URI or an `ngrok` tunnel to your local Neo4j instance), or connect Colab to a **Local Runtime**.
  - In **local Jupyter / VS Code**, the notebook reads `.env` automatically.
