// ============================================================================
// INF 528 - Assignment #4 - Task 2: Ontology Linking & Domain/Range Validation
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// Assumes `ontology/solar_system.ttl` has been loaded into Neo4j via
// `rdflib-neo4j` (with HANDLE_VOCAB_URI_STRATEGY.SHORTEN), creating
// :Resource:rdfs__Class and :Resource:rdf__Property nodes with
// :rdfs__subClassOf, :rdfs__domain, and :rdfs__range relationships.
// ============================================================================

// ----------------------------------------------------------------------------
// 1. Connect every domain node to its RDFS class node via :INSTANCE_OF
// ----------------------------------------------------------------------------
MATCH (n)
WHERE NOT n:Resource
UNWIND labels(n) AS lbl
MATCH (cls:rdfs__Class {rdfs__label: lbl})
MERGE (n)-[:INSTANCE_OF]->(cls);

// Verify all 32 domain nodes are linked to an ontology class
MATCH (n)-[:INSTANCE_OF]->(cls:rdfs__Class)
RETURN cls.rdfs__label AS ontology_class, count(n) AS instance_count
ORDER BY ontology_class;

// ----------------------------------------------------------------------------
// 2. Domain & Range Violation Check (respecting rdfs:subClassOf* hierarchy)
//    Returns 0 rows if all relationships respect the RDFS ontology.
// ----------------------------------------------------------------------------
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
RETURN s.name AS subject,
       sClass.rdfs__label AS actual_domain,
       expectedDomain.rdfs__label AS expected_domain,
       type(r) AS relationship,
       o.name AS object,
       oClass.rdfs__label AS actual_range,
       expectedRange.rdfs__label AS expected_range,
       domainValid,
       rangeValid;

// ----------------------------------------------------------------------------
// 3. Domain & Range Audit Summary by Relationship Type
// ----------------------------------------------------------------------------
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
ORDER BY rel_type;
