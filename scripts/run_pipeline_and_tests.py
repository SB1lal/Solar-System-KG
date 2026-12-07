"""
INF 528 - Assignment #4 - End-to-End Pipeline & GraphRAG Chatbot Test Runner
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Runs:
  1. Task 1 & Task 2 KG pipeline (`ontology/load_ontology_neo4j.py`)
  2. Task 3 GraphRAG Chatbot across all 5 required question types
     (Entity information, Relationship, Path-finding, Listing, Comparison)
     covering both explicit and inferred relationships, plus a non-hallucination probe.
  3. Saves structured outputs to `outputs/chatbot_test_results.json`.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from chatbot.graphrag_chatbot import SolarSystemGraphRAGChatbot
from ontology.load_ontology_neo4j import main as run_kg_pipeline


TEST_QUESTIONS = [
    {
        "id": "T1",
        "type": "Entity information",
        "expected_provenance": "explicit",
        "question": "Tell me about Europa, including its diameter, orbital period, discovery year, and notable feature.",
    },
    {
        "id": "T2",
        "type": "Relationship",
        "expected_provenance": "explicit",
        "question": "What is the relationship between Cassini-Huygens and Titan?",
    },
    {
        "id": "T3",
        "type": "Relationship",
        "expected_provenance": "inferred",
        "question": "Does Europa indirectly orbit the Sun, and via which planet?",
    },
    {
        "id": "T4",
        "type": "Listing",
        "expected_provenance": "explicit",
        "question": "Which planets are located in the Outer Solar System?",
    },
    {
        "id": "T5",
        "type": "Listing",
        "expected_provenance": "inferred",
        "question": "Which moons indirectly orbit the Sun?",
    },
    {
        "id": "T6",
        "type": "Listing",
        "expected_provenance": "inferred",
        "question": "Which moons are indirectly located in the Outer Solar System?",
    },
    {
        "id": "T7",
        "type": "Path-finding",
        "expected_provenance": "explicit / mixed",
        "question": "How can one get from Europa to the Kuiper Belt in the Solar System graph?",
    },
    {
        "id": "T8",
        "type": "Comparison",
        "expected_provenance": "explicit",
        "question": "Compare the number of moons of Jupiter and Saturn.",
    },
    {
        "id": "T9",
        "type": "Hallucination Guard (Out-of-KG)",
        "expected_provenance": "explicit (empty result)",
        "question": "Which space missions explored Mars?",
    },
]


def main() -> None:
    print("=" * 72)
    print("PART 1 & 2: Building LPG, Loading RDFS Ontology (rdflib-neo4j) & Inference")
    print("=" * 72)
    run_kg_pipeline()

    print("\n" + "=" * 72)
    print("PART 3: Running Live GraphRAG Chatbot Test Suite (Gemini + Neo4j)")
    print("=" * 72)
    bot = SolarSystemGraphRAGChatbot()
    results = []

    try:
        for item in TEST_QUESTIONS:
            print(f"\n--- [{item['id']}] {item['type']} ---")
            print(f"Q: {item['question']}")
            turn = bot.ask(item["question"], question_type=item["type"])
            print(f"Generated Cypher:\n{turn.generated_cypher}")
            print(f"Raw Results ({len(turn.raw_results)} rows): {json.dumps(turn.raw_results, default=str)[:300]}")
            print(f"Detected Provenance: {turn.provenance}")
            if turn.error:
                print(f"[Error/Recovery Note]: {turn.error}")
            print(f"Answer:\n{turn.answer}")

            record = turn.to_dict()
            record["id"] = item["id"]
            record["expected_provenance"] = item["expected_provenance"]
            results.append(record)

            # Polite pacing to stay comfortably inside Free-Tier 15 RPM limit
            time.sleep(5.0)
    finally:
        bot.close()

    out_path = ROOT_DIR / "outputs" / "chatbot_test_results.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(f"\nSaved {len(results)} live chatbot test results to: {out_path}")


if __name__ == "__main__":
    main()
