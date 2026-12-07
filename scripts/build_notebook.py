"""
Builds the Google Colab-compatible Jupyter Notebook:
    chatbot/Solar_System_GraphRAG_Chatbot.ipynb
"""

from pathlib import Path
import nbformat as nbf

ROOT_DIR = Path(__file__).resolve().parent.parent
NB_PATH = ROOT_DIR / "chatbot" / "Solar_System_GraphRAG_Chatbot.ipynb"


def build_notebook() -> None:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(
        nbf.v4.new_markdown_cell(
            """# INF 528 — Assignment #4: Solar System Knowledge Graph & GraphRAG Chatbot

**Topic:** The Solar System (*Le Système Solaire*)  
**Author:** Seyit Bilal Çelik (17411007)

This notebook implements the complete **GraphRAG (Text2Cypher)** pipeline on top of our Solar System Knowledge Graph:

```text
User Question -> LLM (Gemini 3.5 Flash-Lite, Text2Cypher) -> Neo4j -> LLM (Grounded Answer + Provenance)
```

### Environment Support (Google Colab & Local Jupyter)
- **Google Colab (Cloud):** Store `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`, `NEO4J_DATABASE`, and `GEMINI_API_KEY` in **Colab Secrets** (left sidebar key icon). Use either a Neo4j Aura URI or an `ngrok` tunnel to your local Neo4j instance, or attach Colab to a **Local Runtime**.
- **Local Jupyter / VS Code:** Place the same keys in a local `.env` file (excluded from Git via `.gitignore`). **No API keys or passwords are stored in this notebook.**
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell("## 1. Install Dependencies (for Google Colab)")
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# Uncomment the line below when running in a fresh Google Colab runtime:
# !pip install -q neo4j rdflib rdflib-neo4j google-genai python-dotenv
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell("## 2. Load Configuration (Colab Secrets or `.env`)")
    )

    cells.append(
        nbf.v4.new_code_cell(
            """import json
import os
import re
import time
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from neo4j import GraphDatabase


def get_secret(key: str, default: str = "") -> str:
    \"\"\"Load secret from Google Colab userdata if available, else environment / .env.\"\"\"
    try:
        from google.colab import userdata  # type: ignore
        val = userdata.get(key)
        if val:
            return val
    except Exception:
        pass
    return os.getenv(key, default)


# Search for .env in current directory or parent directory (local execution)
for env_candidate in [Path(".env"), Path("../.env")]:
    if env_candidate.exists():
        load_dotenv(env_candidate)
        break

NEO4J_URI = get_secret("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = get_secret("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = get_secret("NEO4J_PASSWORD", "")
NEO4J_DATABASE = get_secret("NEO4J_DATABASE", "solarsystem")
GEMINI_API_KEY = get_secret("GEMINI_API_KEY", "")
GEMINI_MODEL = get_secret("GEMINI_MODEL", "gemini-3.5-flash-lite")

assert NEO4J_PASSWORD and NEO4J_PASSWORD != "CHANGE_ME", "Set NEO4J_PASSWORD in .env or Colab Secrets."
assert GEMINI_API_KEY and GEMINI_API_KEY != "CHANGE_ME", "Set GEMINI_API_KEY in .env or Colab Secrets."

print(f"Configured Neo4j URI: {NEO4J_URI} | Database: {NEO4J_DATABASE}")
print(f"Configured Gemini model: {GEMINI_MODEL}")
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "## 3. Connect to Neo4j & Inspect Knowledge Graph Summary (Explicit vs. Inferred)"
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
driver.verify_connectivity()

with driver.session(database=NEO4J_DATABASE) as session:
    domain_nodes = session.run("MATCH (n) WHERE NOT n:Resource RETURN count(n) AS c").single()["c"]
    ont_nodes = session.run("MATCH (n:Resource) RETURN count(n) AS c").single()["c"]
    explicit_rels = session.run(
        "MATCH (s)-[r]->(o) WHERE NOT s:Resource AND NOT o:Resource "
        "AND coalesce(r.inferred, false) = false RETURN count(r) AS c"
    ).single()["c"]
    inferred_rels = session.run(
        "MATCH ()-[r]->() WHERE r.inferred = true RETURN count(r) AS c"
    ).single()["c"]
    instance_links = session.run("MATCH ()-[r:INSTANCE_OF]->() RETURN count(r) AS c").single()["c"]

print(f"Domain nodes (LPG)           : {domain_nodes}")
print(f"RDFS ontology nodes          : {ont_nodes}")
print(f"INSTANCE_OF links            : {instance_links}")
print(f"Explicit domain relationships: {explicit_rels}")
print(f"Inferred relationships       : {inferred_rels} (marked with inferred: true)")
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "## 4. Graph Schema & Prompts for GraphRAG (Text2Cypher + Grounded Answer)"
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """SOLAR_SYSTEM_SCHEMA = \"\"\"
NODE LABELS AND PROPERTIES (Domain Layer):
- :Star {name, spectral_type, diameter_km, mass_earth, age_billion_years, description}
  Example: 'Sun'
- :Planet {name, planet_type, order_from_sun, distance_au, diameter_km, orbital_period_days, has_rings, known_moons_total}
  Examples: 'Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune'
  Note: planet_type values are 'Terrestrial', 'Gas Giant', 'Ice Giant'.
  Note: `known_moons_total` stores the real-world total confirmed moons as of 2026 (e.g., Jupiter: 115, Saturn: 293), while modeled major moons also exist as :Moon nodes connected via (:Moon)-[:ORBITS]->(:Planet).
- :DwarfPlanet {name, distance_au, diameter_km, orbital_period_days, discovery_year}
  Examples: 'Ceres', 'Pluto'
- :Moon {name, diameter_km, orbital_period_days, discovery_year, notable_feature}
  Examples: 'Moon', 'Phobos', 'Deimos', 'Io', 'Europa', 'Ganymede', 'Callisto', 'Titan', 'Enceladus', 'Rhea', 'Triton'
- :Region {name, range_au, description}
  Examples: 'Inner Solar System', 'Asteroid Belt', 'Outer Solar System', 'Kuiper Belt'
- :SpaceMission {name, agency, launch_year, mission_type}
  Examples: 'Apollo 11', 'Voyager 1', 'Voyager 2', 'Cassini-Huygens', 'New Horizons', 'Juno'

ONTOLOGY LAYER (RDFS loaded via rdflib-neo4j):
- Ontology classes: CelestialBody, Star, Planet, DwarfPlanet, Moon, Region, SpaceMission
- Subclass hierarchy: Star, Planet, DwarfPlanet, Moon are rdfs:subClassOf CelestialBody
- Every domain node is linked to its ontology class node via (:DomainNode)-[:INSTANCE_OF]->(classNode)

RELATIONSHIP TYPES AND DIRECTIONS:
Explicit relationships (stored directly in the LPG):
- (:Planet|:DwarfPlanet)-[:ORBITS]->(:Star)
- (:Moon)-[:ORBITS]->(:Planet)
- (:Planet|:DwarfPlanet)-[:LOCATED_IN]->(:Region)
- (:SpaceMission)-[:EXPLORED {year}]->(:Planet|:DwarfPlanet|:Moon)
- (:Region)-[:NEXT_REGION]->(:Region)

Inferred relationships (created by Cypher inference rules; carry property `inferred: true`, `rule`, `via_planet`):
- (:Moon)-[:ORBITS_SUN_INDIRECTLY {inferred: true, rule, via_planet}]->(:Star)
- (:Moon)-[:INDIRECTLY_LOCATED_IN {inferred: true, rule, via_planet}]->(:Region)
\"\"\"

TEXT2CYPHER_SYSTEM_PROMPT = f\"\"\"You are an expert Neo4j Cypher query generator for a Solar System Knowledge Graph.
Translate the user's natural-language question into a single, valid, read-only Cypher query.

GRAPH SCHEMA:
{SOLAR_SYSTEM_SCHEMA}

STRICT RULES:
1. Return ONLY raw Cypher — no markdown code fences, no explanations, no comments.
2. Only use read-only clauses (MATCH, OPTIONAL MATCH, WHERE, WITH, RETURN, ORDER BY, LIMIT, shortestPath). NEVER use CREATE, MERGE, SET, DELETE, REMOVE, or DROP.
3. Match entity names accurately using the exact names listed in the schema.
4. When a question asks whether a moon indirectly orbits the Sun (or which moons indirectly orbit the Sun), query the inferred relationship `:ORBITS_SUN_INDIRECTLY` and return `r.inferred AS is_inferred, r.via_planet AS via_planet`.
5. When a question asks which region a moon is indirectly located in (or which moons are located in a region), query the inferred relationship `:INDIRECTLY_LOCATED_IN` and return `r.inferred AS is_inferred, r.via_planet AS via_planet`.
6. When querying explicit relationships, also return `type(r) AS rel_type, coalesce(r.inferred, false) AS is_inferred` whenever a relationship variable `r` is bound so provenance can be audited.
7. For path-finding questions, use `shortestPath((a)-[:ORBITS|LOCATED_IN|EXPLORED|NEXT_REGION|ORBITS_SUN_INDIRECTLY|INDIRECTLY_LOCATED_IN*..6]-(b))` and return `[n IN nodes(p) | n.name] AS path_nodes`, `[rel IN relationships(p) | type(rel)] AS path_rels`, and `[rel IN relationships(p) | coalesce(rel.inferred, false)] AS rel_inferred_flags`.
8. For moon-count comparisons between planets (e.g., Jupiter vs Saturn), return BOTH `p.known_moons_total AS total_known_moons` AND `count(m) AS modeled_moons_in_kg, collect(m.name) AS modeled_moon_names` using `OPTIONAL MATCH (m:Moon)-[:ORBITS]->(p)`.
\"\"\"

GROUNDED_ANSWER_SYSTEM_PROMPT = \"\"\"You are a grounded Knowledge Graph QA assistant for the Solar System Knowledge Graph.
You MUST answer the user's question STRICTLY based on the Neo4j query results provided below.
Do NOT invent facts that are absent from the query results.

MANDATORY PROVENANCE RULE:
In EVERY answer, you MUST include a clear final sentence stating whether the answer comes from an EXPLICIT relationship/fact in the graph, an INFERRED relationship created by the graph's inference rule (`inferred: true`), or BOTH.
If the Neo4j result list is empty, clearly state that the Knowledge Graph does not contain an answer rather than hallucinating.
Keep the answer clear, accurate, and concise (2-5 sentences).
\"\"\"

INFERRED_REL_TYPES = {"ORBITS_SUN_INDIRECTLY", "INDIRECTLY_LOCATED_IN"}
FORBIDDEN_WRITE_PATTERN = re.compile(
    r"\\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\\s+CSV|CALL\\s+dbms|CALL\\s+apoc)\\b",
    re.IGNORECASE,
)

client = genai.Client(api_key=GEMINI_API_KEY)


def clean_cypher(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:cypher)?\\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\\s*```$", "", text)
    return text.strip()


def detect_provenance(cypher: str, rows: list[dict[str, Any]]) -> str:
    uses_inferred = any(rel in cypher for rel in INFERRED_REL_TYPES)
    uses_explicit = any(
        re.search(rf":{rel}\\b", cypher)
        for rel in ("ORBITS", "LOCATED_IN", "EXPLORED", "NEXT_REGION", "INSTANCE_OF")
    )
    for row in rows:
        for k, v in row.items():
            if "inferred" in k.lower():
                if v is True or (isinstance(v, list) and any(x is True for x in v)):
                    uses_inferred = True
                if v is False or (isinstance(v, list) and any(x is False for x in v)):
                    uses_explicit = True
    if uses_inferred and uses_explicit:
        return "mixed (explicit + inferred)"
    if uses_inferred:
        return "inferred"
    return "explicit"


def call_gemini(contents: str, system_instruction: str, temperature: float) -> str:
    for attempt in range(5):
        try:
            resp = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                ),
            )
            return (resp.text or "").strip()
        except Exception as exc:
            if "429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc):
                wait_s = 18 * (attempt + 1)
                print(f"[Rate limit 429] Waiting {wait_s}s before retry ({attempt + 1}/5)...")
                time.sleep(wait_s)
                continue
            raise
    raise RuntimeError("Exceeded max retries for Gemini API.")


def ask_graphrag(question: str, question_type: str = "General") -> dict[str, Any]:
    # Step 1: Text2Cypher via Gemini
    cypher = clean_cypher(call_gemini(f"User question: {question}", TEXT2CYPHER_SYSTEM_PROMPT, 0.0))
    initial_cypher = None
    error_note = None

    # Step 2: Execute Cypher on Neo4j (with read-only safety guard + 1 auto-repair retry)
    def _exec(q: str) -> list[dict[str, Any]]:
        if FORBIDDEN_WRITE_PATTERN.search(q):
            raise ValueError(f"Blocked non-read-only query: {q}")
        with driver.session(database=NEO4J_DATABASE) as session:
            out = []
            for rec in session.run(q):
                row = {}
                for k in rec.keys():
                    val = rec[k]
                    row[k] = dict(val.items()) if hasattr(val, "items") else val
                out.append(row)
            return out

    try:
        rows = _exec(cypher)
    except Exception as exc:
        initial_cypher = cypher
        error_note = str(exc)
        cypher = clean_cypher(
            call_gemini(
                f"User question: {question}\\n\\n"
                f"Previous Cypher failed with Neo4j error: {exc}\\n"
                "Return ONLY the corrected read-only Cypher query.",
                TEXT2CYPHER_SYSTEM_PROMPT,
                0.0,
            )
        )
        rows = _exec(cypher)

    provenance = detect_provenance(cypher, rows)

    # Step 3: Grounded Natural-Language Answer via Gemini
    grounded_prompt = (
        f"User question: {question}\\n\\n"
        f"Executed Cypher query:\\n{cypher}\\n\\n"
        f"Detected relationship provenance: {provenance}\\n\\n"
        f"Raw Neo4j results (JSON):\\n{json.dumps(rows, indent=2, default=str)}\\n\\n"
        "Generate a concise grounded answer with the mandatory provenance sentence."
    )
    answer = call_gemini(grounded_prompt, GROUNDED_ANSWER_SYSTEM_PROMPT, 0.1)

    return {
        "question_type": question_type,
        "question": question,
        "generated_cypher": cypher,
        "raw_results": rows,
        "provenance": provenance,
        "answer": answer,
        "initial_cypher_before_fix": initial_cypher,
        "error_note": error_note,
    }
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "## 5. Run Full Test Suite Across All 5 Question Types (Explicit & Inferred)"
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """test_suite = [
    ("T1", "Entity information", "Tell me about Europa, including its diameter, orbital period, discovery year, and notable feature."),
    ("T2", "Relationship (Explicit)", "What is the relationship between Cassini-Huygens and Titan?"),
    ("T3", "Relationship (Inferred)", "Does Europa indirectly orbit the Sun, and via which planet?"),
    ("T4", "Listing (Explicit)", "Which planets are located in the Outer Solar System?"),
    ("T5", "Listing (Inferred)", "Which moons indirectly orbit the Sun?"),
    ("T6", "Listing (Inferred)", "Which moons are indirectly located in the Outer Solar System?"),
    ("T7", "Path-finding", "How can one get from Europa to the Kuiper Belt in the Solar System graph?"),
    ("T8", "Comparison", "Compare the number of moons of Jupiter and Saturn."),
    ("T9", "Hallucination Guard (Out-of-KG)", "Which space missions explored Mars?"),
]

all_results = []
for tid, qtype, q in test_suite:
    print("=" * 80)
    print(f"[{tid}] {qtype}")
    print(f"Question: {q}")
    res = ask_graphrag(q, qtype)
    res["id"] = tid
    all_results.append(res)
    print(f"\\nGenerated Cypher:\\n{res['generated_cypher']}")
    print(f"\\nRaw Neo4j Results ({len(res['raw_results'])} rows):\\n{json.dumps(res['raw_results'], indent=2, default=str)}")
    print(f"\\nDetected Provenance: {res['provenance']}")
    print(f"\\nGrounded Answer:\\n{res['answer']}\\n")
    time.sleep(5.0)
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            "## 6. Error Analysis Demonstration: Unconstrained Prompt vs. Schema-Grounded Prompt\n"
            "Below we demonstrate a common Text2Cypher failure mode (missing schema direction/property guidance) and verify how our refined schema prompt resolves it."
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            """# Minimal naive prompt without explicit inferred-relationship or direction rules
naive_prompt = "Convert this Solar System question to a Neo4j Cypher query. Return only Cypher."
probe_q = "Which moons indirectly orbit the Sun?"

naive_cypher = clean_cypher(call_gemini(probe_q, naive_prompt, 0.0))
print("Naive (unconstrained) LLM Cypher:\\n", naive_cypher)

try:
    with driver.session(database=NEO4J_DATABASE) as session:
        naive_rows = [dict(r) for r in session.run(naive_cypher)]
    print(f"Naive query returned {len(naive_rows)} rows: {naive_rows[:3]}")
except Exception as e:
    print(f"Naive query FAILED in Neo4j: {e}")

# Compare with our schema-grounded GraphRAG pipeline:
fixed_res = ask_graphrag(probe_q, "Error-Analysis Fixed")
print("\\nSchema-grounded Cypher:\\n", fixed_res["generated_cypher"])
print(f"Schema-grounded rows returned: {len(fixed_res['raw_results'])}")
print("Grounded Answer:\\n", fixed_res["answer"])
"""
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell("## 7. Clean Up Neo4j Driver Connection")
    )

    cells.append(
        nbf.v4.new_code_cell("driver.close()\nprint('Neo4j driver closed cleanly.')")
    )

    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "version": "3.12"},
    }

    NB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with NB_PATH.open("w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Wrote Colab-ready notebook to: {NB_PATH}")


if __name__ == "__main__":
    build_notebook()
