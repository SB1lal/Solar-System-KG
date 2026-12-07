// ============================================================================
// INF 528 - Assignment #4 - Task 2: Cypher-Based Inference Rules
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// All inferred relationships are explicitly marked with `inferred: true`
// so both validation queries and the GraphRAG chatbot can distinguish
// explicit facts from rule-derived knowledge.
// ============================================================================

// ----------------------------------------------------------------------------
// Inference Rule 1 (Transitivity of Orbital Motion):
//   IF (m:Moon)-[:ORBITS]->(p:Planet) AND (p:Planet)-[:ORBITS]->(s:Star)
//   THEN (m)-[:ORBITS_SUN_INDIRECTLY {inferred: true}]->(s)
// Expected output: 11 new inferred relationships (one per modeled moon)
// ----------------------------------------------------------------------------
MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:ORBITS]->(s:Star)
MERGE (m)-[r:ORBITS_SUN_INDIRECTLY]->(s)
SET r.inferred = true,
    r.rule = 'transitive_heliocentric_orbit',
    r.via_planet = p.name;

// ----------------------------------------------------------------------------
// Inference Rule 2 (Inherited Spatial Region Membership):
//   IF (m:Moon)-[:ORBITS]->(p:Planet) AND (p:Planet)-[:LOCATED_IN]->(reg:Region)
//   THEN (m)-[:INDIRECTLY_LOCATED_IN {inferred: true}]->(reg)
// Expected output: 11 new inferred relationships (one per modeled moon)
// ----------------------------------------------------------------------------
MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:LOCATED_IN]->(reg:Region)
MERGE (m)-[r:INDIRECTLY_LOCATED_IN]->(reg)
SET r.inferred = true,
    r.rule = 'inherited_region_membership',
    r.via_planet = p.name;

// ----------------------------------------------------------------------------
// Verification Query: Count newly created inferred relationships by type
// ----------------------------------------------------------------------------
MATCH ()-[r]->()
WHERE r.inferred = true
RETURN type(r) AS inferred_relationship_type, count(r) AS count
ORDER BY inferred_relationship_type;
