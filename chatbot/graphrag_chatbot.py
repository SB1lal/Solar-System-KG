"""
INF 528 - Assignment #4 - Task 3: GraphRAG (Text2Cypher) Chatbot Simulation
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Implements the full GraphRAG pipeline:
    User question -> LLM (Text2Cypher) -> Neo4j -> LLM (grounded answer)

Every response explicitly states whether the retrieved facts come from
explicit relationships/properties or from rule-inferred relationships
(`inferred: true`).
"""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import types
from neo4j import GraphDatabase


# ---------------------------------------------------------------------------
# Graph Schema Description (injected into the Text2Cypher prompt)
# ---------------------------------------------------------------------------
SOLAR_SYSTEM_SCHEMA = """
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
"""

TEXT2CYPHER_SYSTEM_PROMPT = f"""You are an expert Neo4j Cypher query generator for a Solar System Knowledge Graph.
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
7. For path-finding questions (e.g., "How can one get from X to Y?" or "How are X and Y connected?"), use `shortestPath((a)-[:ORBITS|LOCATED_IN|EXPLORED|NEXT_REGION|ORBITS_SUN_INDIRECTLY|INDIRECTLY_LOCATED_IN*..6]-(b))` and return `[n IN nodes(p) | n.name] AS path_nodes`, `[rel IN relationships(p) | type(rel)] AS path_rels`, and `[rel IN relationships(p) | coalesce(rel.inferred, false)] AS rel_inferred_flags`.
8. For moon-count comparisons between planets (e.g., Jupiter vs Saturn), return BOTH `p.known_moons_total AS total_known_moons` AND `count(m) AS modeled_moons_in_kg, collect(m.name) AS modeled_moon_names` using `OPTIONAL MATCH (m:Moon)-[:ORBITS]->(p)`.
"""

GROUNDED_ANSWER_SYSTEM_PROMPT = """You are a grounded Knowledge Graph QA assistant for the Solar System Knowledge Graph.
You MUST answer the user's question STRICTLY based on the Neo4j query results provided below.
Do NOT invent facts that are absent from the query results.

MANDATORY PROVENANCE RULE:
In EVERY answer, you MUST include a clear final sentence stating whether the answer comes from an EXPLICIT relationship/fact in the graph, an INFERRED relationship created by the graph's inference rule (`inferred: true`), or BOTH.
Examples:
- "Provenance: This answer was produced by the graph's inference rule (`ORBITS_SUN_INDIRECTLY`, `inferred: true`)."
- "Provenance: This answer comes from explicit facts stored directly in the Knowledge Graph."
- "Provenance: This answer combines explicit graph facts with relationships produced by the graph's inference rules."

If the Neo4j result list is empty, clearly state that the Knowledge Graph does not contain an answer to the question rather than hallucinating.
Keep the answer clear, accurate, and concise (2-5 sentences).
"""

INFERRED_REL_TYPES = {"ORBITS_SUN_INDIRECTLY", "INDIRECTLY_LOCATED_IN"}
FORBIDDEN_WRITE_PATTERN = re.compile(
    r"\b(CREATE|MERGE|DELETE|DETACH|SET|REMOVE|DROP|LOAD\s+CSV|CALL\s+dbms|CALL\s+apoc)\b",
    re.IGNORECASE,
)


@dataclass
class ChatbotTurn:
    question: str
    question_type: str
    generated_cypher: str
    raw_results: list[dict[str, Any]]
    provenance: str
    answer: str
    error: str | None = None
    initial_cypher_before_fix: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def clean_cypher(raw_text: str) -> str:
    """Strip markdown fences or accidental prefixes from LLM output."""
    text = raw_text.strip()
    text = re.sub(r"^```(?:cypher)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def detect_provenance(cypher: str, rows: list[dict[str, Any]]) -> str:
    """Deterministically classify whether a query relied on explicit, inferred, or mixed facts."""
    uses_inferred = any(rel in cypher for rel in INFERRED_REL_TYPES)
    uses_explicit = any(
        re.search(rf":{rel}\b", cypher)
        for rel in ("ORBITS", "LOCATED_IN", "EXPLORED", "NEXT_REGION", "INSTANCE_OF")
    )

    # Also inspect returned rows for explicit boolean flags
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


class SolarSystemGraphRAGChatbot:
    def __init__(
        self,
        neo4j_uri: str | None = None,
        neo4j_user: str | None = None,
        neo4j_password: str | None = None,
        neo4j_database: str | None = None,
        gemini_api_key: str | None = None,
        gemini_model: str | None = None,
    ) -> None:
        load_dotenv(Path(__file__).resolve().parent.parent / ".env")
        load_dotenv()

        self.neo4j_uri = neo4j_uri or os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = neo4j_user or os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = neo4j_password or os.getenv("NEO4J_PASSWORD", "")
        self.neo4j_database = neo4j_database or os.getenv("NEO4J_DATABASE", "solarsystem")
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY", "")
        self.gemini_model = gemini_model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

        if not self.gemini_api_key or self.gemini_api_key == "CHANGE_ME":
            raise ValueError("GEMINI_API_KEY is not configured. Set it in .env or Colab Secrets.")
        if not self.neo4j_password or self.neo4j_password == "CHANGE_ME":
            raise ValueError("NEO4J_PASSWORD is not configured. Set it in .env or Colab Secrets.")

        self.driver = GraphDatabase.driver(
            self.neo4j_uri,
            auth=(self.neo4j_user, self.neo4j_password),
        )
        self.client = genai.Client(api_key=self.gemini_api_key)

    def close(self) -> None:
        self.driver.close()

    def _call_llm_with_retry(self, contents: str, system_instruction: str, temperature: float) -> str:
        """Call Gemini with automatic backoff on Free-Tier 429 RPM rate limits."""
        for attempt in range(5):
            try:
                response = self.client.models.generate_content(
                    model=self.gemini_model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=temperature,
                    ),
                )
                return (response.text or "").strip()
            except Exception as exc:
                msg = str(exc)
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    wait_s = 18 * (attempt + 1)
                    print(f"[Rate limit 429] Waiting {wait_s}s before retry ({attempt + 1}/5)...")
                    time.sleep(wait_s)
                    continue
                raise
        raise RuntimeError("Exceeded maximum retries after 429 rate limits.")

    def generate_cypher(self, question: str, error_feedback: str | None = None) -> str:
        user_content = f"User question: {question}"
        if error_feedback:
            user_content += (
                f"\n\nYour previous Cypher query failed with this Neo4j error:\n{error_feedback}\n"
                "Fix the Cypher query and return ONLY the corrected read-only Cypher."
            )

        raw = self._call_llm_with_retry(
            contents=user_content,
            system_instruction=TEXT2CYPHER_SYSTEM_PROMPT,
            temperature=0.0,
        )
        return clean_cypher(raw)

    def run_cypher(self, cypher: str) -> list[dict[str, Any]]:
        if FORBIDDEN_WRITE_PATTERN.search(cypher):
            raise ValueError(f"Blocked non-read-only Cypher query: {cypher}")

        with self.driver.session(database=self.neo4j_database) as session:
            result = session.run(cypher)
            rows = []
            for record in result:
                row_dict = {}
                for key in record.keys():
                    val = record[key]
                    if hasattr(val, "items"):  # Neo4j Node / Relationship
                        row_dict[key] = dict(val.items())
                    else:
                        row_dict[key] = val
                rows.append(row_dict)
            return rows

    def generate_grounded_answer(
        self,
        question: str,
        cypher: str,
        rows: list[dict[str, Any]],
        provenance: str,
    ) -> str:
        prompt = (
            f"User question: {question}\n\n"
            f"Executed Cypher query:\n{cypher}\n\n"
            f"Detected relationship provenance: {provenance}\n\n"
            f"Raw Neo4j results (JSON):\n{json.dumps(rows, indent=2, default=str)}\n\n"
            "Produce a concise, factually grounded natural-language answer with the mandatory provenance sentence."
        )
        return self._call_llm_with_retry(
            contents=prompt,
            system_instruction=GROUNDED_ANSWER_SYSTEM_PROMPT,
            temperature=0.1,
        )

    def ask(self, question: str, question_type: str = "General", retry_on_error: bool = True) -> ChatbotTurn:
        cypher = self.generate_cypher(question)
        initial_cypher = None
        error_msg = None

        try:
            rows = self.run_cypher(cypher)
        except Exception as exc:
            error_msg = str(exc)
            if not retry_on_error:
                return ChatbotTurn(
                    question=question,
                    question_type=question_type,
                    generated_cypher=cypher,
                    raw_results=[],
                    provenance="error",
                    answer=f"Query execution failed: {error_msg}",
                    error=error_msg,
                )
            initial_cypher = cypher
            cypher = self.generate_cypher(question, error_feedback=error_msg)
            rows = self.run_cypher(cypher)
            error_msg = f"Initial query failed and was auto-corrected. Original error: {error_msg}"

        provenance = detect_provenance(cypher, rows)
        answer = self.generate_grounded_answer(question, cypher, rows, provenance)

        return ChatbotTurn(
            question=question,
            question_type=question_type,
            generated_cypher=cypher,
            raw_results=rows,
            provenance=provenance,
            answer=answer,
            error=error_msg,
            initial_cypher_before_fix=initial_cypher,
        )


def _print_turn(turn: ChatbotTurn) -> None:
    print(f"\n[Generated Cypher]\n{turn.generated_cypher}\n")
    print(f"[Raw Neo4j Results] ({len(turn.raw_results)} rows): {json.dumps(turn.raw_results, ensure_ascii=False)}")
    print(f"[Provenance] {turn.provenance}")
    if turn.error:
        print(f"[Auto-Repair Note] {turn.error}")
    print(f"\n[Answer]\n{turn.answer}\n")
    print("-" * 72)


if __name__ == "__main__":
    import sys

    bot = SolarSystemGraphRAGChatbot()
    try:
        if len(sys.argv) > 1:
            q = " ".join(sys.argv[1:]).strip()
            print(f"Question: {q}")
            _print_turn(bot.ask(q))
        else:
            print("=" * 72)
            print(" Solar System GraphRAG Chatbot (Neo4j + Gemini 3.5 Flash-Lite)")
            print(" Type your question and press Enter. Type 'exit' or 'q' to quit.")
            print("=" * 72)
            while True:
                try:
                    q = input("\nYou: ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nExiting chatbot.")
                    break
                if not q:
                    continue
                if q.lower() in {"exit", "quit", "q"}:
                    print("Goodbye!")
                    break
                try:
                    _print_turn(bot.ask(q))
                except Exception as exc:
                    print(f"\n[Error] {exc}\n")
    finally:
        bot.close()
