"""
INF 528 - Assignment #4 - Task 1 & Task 2 Neo4j Pipeline
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Steps performed:
1. Resets the target Neo4j database and executes `cypher/01_lpg_create.cypher`
   to construct the pure Labeled Property Graph (Task 1).
2. Runs Task 1 LPG diagnostic queries (demonstrating what can and cannot be
   answered before ontology & inference).
3. Loads `ontology/solar_system.ttl` into Neo4j using `rdflib-neo4j`
   (Neo4jStore + Neo4jStoreConfig with HANDLE_VOCAB_URI_STRATEGY.SHORTEN).
4. Connects every domain node to its RDFS ontology class via `:INSTANCE_OF`.
5. Executes the Cypher RDFS domain/range validation query (with rdfs:subClassOf*).
6. Executes Cypher inference rules (`ORBITS_SUN_INDIRECTLY`, `INDIRECTLY_LOCATED_IN`)
   marked with `inferred: true`.
7. Runs the post-inference comparison query to verify Task 2 before/after results.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from neo4j import GraphDatabase
from rdflib import Graph, Namespace
from rdflib_neo4j import HANDLE_VOCAB_URI_STRATEGY, Neo4jStore, Neo4jStoreConfig

ROOT_DIR = Path(__file__).resolve().parent.parent
LPG_CYPHER_PATH = ROOT_DIR / "cypher" / "01_lpg_create.cypher"
ONTOLOGY_TTL_PATH = ROOT_DIR / "ontology" / "solar_system.ttl"


def get_neo4j_config() -> dict[str, str]:
    load_dotenv(ROOT_DIR / ".env")
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    pwd = os.getenv("NEO4J_PASSWORD", "")
    db = os.getenv("NEO4J_DATABASE", "solarsystem")
    if not pwd or pwd == "CHANGE_ME":
        raise ValueError("NEO4J_PASSWORD is not configured in .env.")
    return {"uri": uri, "user": user, "pwd": pwd, "database": db}


def run_query(driver, database: str, query: str) -> list[dict[str, Any]]:
    with driver.session(database=database) as session:
        result = session.run(query)
        return [dict(record) for record in result]


def ensure_database_exists(driver, database: str) -> None:
    """Create the target database if running on Neo4j Enterprise / multi-db, else verify default."""
    if database == "neo4j":
        return
    try:
        with driver.session(database="system") as sys_session:
            dbs = [r["name"] for r in sys_session.run("SHOW DATABASES YIELD name")]
            if database not in dbs:
                print(f"Database '{database}' not found; creating it via system database...")
                sys_session.run(f"CREATE DATABASE `{database}` IF NOT EXISTS WAIT")
                print(f"Database '{database}' created and ready.")
    except Exception as exc:
        print(
            f"[Note] Could not auto-create database '{database}' (this is normal on Neo4j Community Edition, "
            f"which supports a single active database): {exc}"
        )


def build_lpg(driver, database: str) -> dict[str, Any]:
    print("\n=== STEP 1: Building Pure LPG (Task 1) ===")
    run_query(driver, database, "MATCH (n) DETACH DELETE n")

    lpg_cypher = LPG_CYPHER_PATH.read_text(encoding="utf-8")
    # Strip full-line comments and execute the single multi-CREATE statement
    lines = [line for line in lpg_cypher.splitlines() if not line.strip().startswith("//")]
    clean_stmt = "\n".join(lines).strip().rstrip(";")
    run_query(driver, database, clean_stmt)

    node_count = run_query(driver, database, "MATCH (n) RETURN count(n) AS c")[0]["c"]
    rel_count = run_query(driver, database, "MATCH ()-[r]->() RETURN count(r) AS c")[0]["c"]
    label_counts = run_query(
        driver,
        database,
        "MATCH (n) UNWIND labels(n) AS lbl RETURN lbl, count(n) AS cnt ORDER BY lbl",
    )
    rel_counts = run_query(
        driver,
        database,
        "MATCH ()-[r]->() RETURN type(r) AS rel_type, count(r) AS cnt ORDER BY rel_type",
    )

    # Task 1 before-inference check: direct ORBITS_SUN_INDIRECTLY does not exist yet
    before_indirect = run_query(
        driver,
        database,
        "MATCH (m:Moon)-[r:ORBITS_SUN_INDIRECTLY]->(s:Star {name: 'Sun'}) RETURN m.name AS moon",
    )
    before_direct_sun = run_query(
        driver,
        database,
        "MATCH (m:Moon)-[:ORBITS]->(s:Star {name: 'Sun'}) RETURN m.name AS moon",
    )
    sample_lpg_answer = run_query(
        driver,
        database,
        "MATCH (m:Moon)-[:ORBITS]->(p:Planet {name: 'Jupiter'}) RETURN m.name AS moon ORDER BY m.name",
    )

    print(f"LPG created: {node_count} nodes, {rel_count} explicit relationships.")
    print(f"Label breakdown: {label_counts}")
    print(f"Relationship breakdown: {rel_counts}")
    print(f"[Before Inference] Moons with direct ORBITS->Sun: {before_direct_sun}")
    print(f"[Before Inference] Moons with ORBITS_SUN_INDIRECTLY->Sun: {before_indirect}")

    return {
        "node_count": node_count,
        "rel_count": rel_count,
        "label_counts": label_counts,
        "rel_counts": rel_counts,
        "sample_lpg_jupiter_moons": [r["moon"] for r in sample_lpg_answer],
        "before_indirect_sun_moons": [r["moon"] for r in before_indirect],
    }


def load_rdfs_ontology_via_rdflib_neo4j(cfg: dict[str, str], driver) -> dict[str, Any]:
    print("\n=== STEP 2: Loading RDFS Ontology via rdflib-neo4j (Task 2) ===")
    if not ONTOLOGY_TTL_PATH.exists():
        raise FileNotFoundError(f"Ontology file missing: {ONTOLOGY_TTL_PATH}. Run ontology/build_ontology.py first.")

    custom_prefixes = {
        "ss": Namespace("http://inf528.gsu.edu.tr/solar-system#"),
    }
    store_config = Neo4jStoreConfig(
        auth_data={
            "uri": cfg["uri"],
            "database": cfg["database"],
            "user": cfg["user"],
            "pwd": cfg["pwd"],
        },
        custom_prefixes=custom_prefixes,
        handle_vocab_uri_strategy=HANDLE_VOCAB_URI_STRATEGY.SHORTEN,
        batching=True,
        batch_size=500,
    )

    rdf_graph = Graph(store=Neo4jStore(config=store_config))
    try:
        rdf_graph.parse(str(ONTOLOGY_TTL_PATH), format="turtle")
    finally:
        rdf_graph.close(True)

    classes = run_query(
        driver,
        cfg["database"],
        """
        MATCH (c:rdfs__Class)
        OPTIONAL MATCH (c)-[:rdfs__subClassOf]->(parent:rdfs__Class)
        RETURN c.rdfs__label AS class_name, parent.rdfs__label AS parent_class
        ORDER BY class_name
        """,
    )
    properties = run_query(
        driver,
        cfg["database"],
        """
        MATCH (p:rdf__Property)
        OPTIONAL MATCH (p)-[:rdfs__domain]->(d:rdfs__Class)
        OPTIONAL MATCH (p)-[:rdfs__range]->(r:rdfs__Class)
        RETURN p.rdfs__label AS property_name, d.rdfs__label AS domain, r.rdfs__label AS range
        ORDER BY property_name
        """,
    )
    print(f"Loaded {len(classes)} RDFS classes: {classes}")
    print(f"Loaded {len(properties)} RDF properties: {properties}")
    return {"classes": classes, "properties": properties}


def link_instances_and_validate(driver, database: str) -> dict[str, Any]:
    print("\n=== STEP 3: Creating INSTANCE_OF Links & Running Domain/Range Check ===")
    run_query(
        driver,
        database,
        """
        MATCH (n)
        WHERE NOT n:Resource
        UNWIND labels(n) AS lbl
        MATCH (cls:rdfs__Class {rdfs__label: lbl})
        MERGE (n)-[:INSTANCE_OF]->(cls)
        """,
    )

    instance_counts = run_query(
        driver,
        database,
        """
        MATCH (n)-[:INSTANCE_OF]->(cls:rdfs__Class)
        RETURN cls.rdfs__label AS ontology_class, count(n) AS instance_count
        ORDER BY ontology_class
        """,
    )
    unlinked = run_query(
        driver,
        database,
        """
        MATCH (n)
        WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->(:rdfs__Class)
        RETURN n.name AS unlinked_node, labels(n) AS labels
        """,
    )

    # Validation check (pre-inference)
    violations_pre = run_query(
        driver,
        database,
        """
        MATCH (s)-[r]->(o)
        WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF'
        MATCH (prop:rdf__Property {rdfs__label: type(r)})
        MATCH (prop)-[:rdfs__domain]->(expectedDomain:rdfs__Class)
        MATCH (prop)-[:rdfs__range]->(expectedRange:rdfs__Class)
        MATCH (s)-[:INSTANCE_OF]->(sClass:rdfs__Class)
        MATCH (o)-[:INSTANCE_OF]->(oClass:rdfs__Class)
        WITH s, r, o, expectedDomain, expectedRange, sClass, oClass,
             EXISTS { MATCH (sClass)-[:rdfs__subClassOf*0..]->(expectedDomain) } AS domainValid,
             EXISTS { MATCH (oClass)-[:rdfs__subClassOf*0..]->(expectedRange) } AS rangeValid
        WHERE NOT domainValid OR NOT rangeValid
        RETURN s.name AS subject, sClass.rdfs__label AS actual_domain,
               expectedDomain.rdfs__label AS expected_domain, type(r) AS relationship,
               o.name AS object, oClass.rdfs__label AS actual_range,
               expectedRange.rdfs__label AS expected_range
        """,
    )

    print(f"INSTANCE_OF counts: {instance_counts}")
    print(f"Unlinked domain nodes: {unlinked}")
    print(f"Domain/Range violations (explicit graph): {len(violations_pre)}")
    return {
        "instance_counts": instance_counts,
        "unlinked_nodes": unlinked,
        "violations_pre_inference": violations_pre,
    }


def apply_inference_and_revalidate(driver, database: str) -> dict[str, Any]:
    print("\n=== STEP 4: Applying Cypher Inference Rules (inferred: true) ===")
    # Rule 1: Transitive Heliocentric Orbit
    run_query(
        driver,
        database,
        """
        MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:ORBITS]->(s:Star)
        MERGE (m)-[r:ORBITS_SUN_INDIRECTLY]->(s)
        SET r.inferred = true,
            r.rule = 'transitive_heliocentric_orbit',
            r.via_planet = p.name
        """,
    )
    # Rule 2: Inherited Spatial Region Membership
    run_query(
        driver,
        database,
        """
        MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:LOCATED_IN]->(reg:Region)
        MERGE (m)-[r:INDIRECTLY_LOCATED_IN]->(reg)
        SET r.inferred = true,
            r.rule = 'inherited_region_membership',
            r.via_planet = p.name
        """,
    )

    inferred_counts = run_query(
        driver,
        database,
        """
        MATCH ()-[r]->()
        WHERE r.inferred = true
        RETURN type(r) AS inferred_rel_type, count(r) AS count
        ORDER BY inferred_rel_type
        """,
    )
    after_indirect_moons = run_query(
        driver,
        database,
        """
        MATCH (m:Moon)-[r:ORBITS_SUN_INDIRECTLY]->(s:Star {name: 'Sun'})
        RETURN m.name AS moon, r.via_planet AS via_planet, r.inferred AS inferred
        ORDER BY m.name
        """,
    )

    # Full domain/range audit summary across explicit + inferred relationships
    validation_audit = run_query(
        driver,
        database,
        """
        MATCH (s)-[r]->(o)
        WHERE NOT s:Resource AND NOT o:Resource AND type(r) <> 'INSTANCE_OF'
        MATCH (prop:rdf__Property {rdfs__label: type(r)})
        MATCH (prop)-[:rdfs__domain]->(expectedDomain:rdfs__Class)
        MATCH (prop)-[:rdfs__range]->(expectedRange:rdfs__Class)
        MATCH (s)-[:INSTANCE_OF]->(sClass:rdfs__Class)
        MATCH (o)-[:INSTANCE_OF]->(oClass:rdfs__Class)
        WITH type(r) AS rel_type,
             expectedDomain.rdfs__label AS expected_domain,
             expectedRange.rdfs__label AS expected_range,
             EXISTS { MATCH (sClass)-[:rdfs__subClassOf*0..]->(expectedDomain) } AS domainValid,
             EXISTS { MATCH (oClass)-[:rdfs__subClassOf*0..]->(expectedRange) } AS rangeValid
        RETURN rel_type,
               expected_domain,
               expected_range,
               count(*) AS checked_edges,
               sum(CASE WHEN domainValid AND rangeValid THEN 1 ELSE 0 END) AS valid_edges,
               sum(CASE WHEN NOT domainValid OR NOT rangeValid THEN 1 ELSE 0 END) AS violations
        ORDER BY rel_type
        """,
    )

    total_nodes = run_query(driver, database, "MATCH (n) RETURN count(n) AS c")[0]["c"]
    total_rels = run_query(driver, database, "MATCH ()-[r]->() RETURN count(r) AS c")[0]["c"]

    print(f"Inferred relationships created: {inferred_counts}")
    print(f"[After Inference] Moons orbiting Sun indirectly ({len(after_indirect_moons)}): {[r['moon'] for r in after_indirect_moons]}")
    print(f"Full KG Domain/Range Audit: {validation_audit}")
    print(f"Final KG totals (including ontology layer): {total_nodes} nodes, {total_rels} relationships.")

    return {
        "inferred_counts": inferred_counts,
        "after_indirect_moons": after_indirect_moons,
        "validation_audit": validation_audit,
        "final_kg_totals": {"total_nodes": total_nodes, "total_rels": total_rels},
    }


def main() -> dict[str, Any]:
    cfg = get_neo4j_config()
    driver = GraphDatabase.driver(cfg["uri"], auth=(cfg["user"], cfg["pwd"]))
    try:
        driver.verify_connectivity()
        print(f"Connected to Neo4j at {cfg['uri']} (target database: {cfg['database']})")
        ensure_database_exists(driver, cfg["database"])

        summary = {
            "task1_lpg": build_lpg(driver, cfg["database"]),
            "task2_ontology": load_rdfs_ontology_via_rdflib_neo4j(cfg, driver),
            "task2_linking_validation": link_instances_and_validate(driver, cfg["database"]),
            "task2_inference": apply_inference_and_revalidate(driver, cfg["database"]),
        }

        out_dir = ROOT_DIR / "outputs"
        out_dir.mkdir(exist_ok=True)
        out_file = out_dir / "kg_pipeline_summary.json"
        out_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"\nSaved pipeline summary to: {out_file}")
        return summary
    finally:
        driver.close()


if __name__ == "__main__":
    main()
