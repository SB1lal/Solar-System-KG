// ============================================================================
// INF 528 - Assignment #4 - Complete Neo4j Cypher Export
// Topic: The Solar System (Le Systeme Solaire)
// Author: Seyit Bilal Celik (17411007)
//
// Contains all CREATE / MERGE statements to reproduce the full Knowledge Graph:
//   Part A: Pure Labeled Property Graph (32 domain nodes, 48 explicit rels)
//   Part B: RDFS Ontology Layer (equivalent to rdflib-neo4j SHORTEN import)
//   Part C: INSTANCE_OF links connecting every domain node to its RDFS class
//   Part D: Cypher Inference Rules (22 inferred relationships, inferred: true)
// ============================================================================

// ----------------------------------------------------------------------------
// PART A: LABELED PROPERTY GRAPH (32 nodes, 48 explicit relationships)
// ----------------------------------------------------------------------------
CREATE (sun:Star {
    name: 'Sun',
    spectral_type: 'G2V',
    diameter_km: 1392700,
    mass_earth: 332950.0,
    age_billion_years: 4.6,
    description: 'G-type main-sequence star at the center of the Solar System'
})
CREATE (mercury:Planet {name: 'Mercury', planet_type: 'Terrestrial', order_from_sun: 1, distance_au: 0.39, diameter_km: 4879, orbital_period_days: 88.0, has_rings: false, known_moons_total: 0})
CREATE (venus:Planet {name: 'Venus', planet_type: 'Terrestrial', order_from_sun: 2, distance_au: 0.72, diameter_km: 12104, orbital_period_days: 224.7, has_rings: false, known_moons_total: 0})
CREATE (earth:Planet {name: 'Earth', planet_type: 'Terrestrial', order_from_sun: 3, distance_au: 1.00, diameter_km: 12742, orbital_period_days: 365.25, has_rings: false, known_moons_total: 1})
CREATE (mars:Planet {name: 'Mars', planet_type: 'Terrestrial', order_from_sun: 4, distance_au: 1.52, diameter_km: 6779, orbital_period_days: 687.0, has_rings: false, known_moons_total: 2})
CREATE (jupiter:Planet {name: 'Jupiter', planet_type: 'Gas Giant', order_from_sun: 5, distance_au: 5.20, diameter_km: 139820, orbital_period_days: 4332.6, has_rings: true, known_moons_total: 115})
CREATE (saturn:Planet {name: 'Saturn', planet_type: 'Gas Giant', order_from_sun: 6, distance_au: 9.58, diameter_km: 116460, orbital_period_days: 10759.2, has_rings: true, known_moons_total: 293})
CREATE (uranus:Planet {name: 'Uranus', planet_type: 'Ice Giant', order_from_sun: 7, distance_au: 19.20, diameter_km: 50724, orbital_period_days: 30688.5, has_rings: true, known_moons_total: 29})
CREATE (neptune:Planet {name: 'Neptune', planet_type: 'Ice Giant', order_from_sun: 8, distance_au: 30.05, diameter_km: 49244, orbital_period_days: 60182.0, has_rings: true, known_moons_total: 16})

CREATE (ceres:DwarfPlanet {name: 'Ceres', distance_au: 2.77, diameter_km: 939, orbital_period_days: 1680.0, discovery_year: 1801})
CREATE (pluto:DwarfPlanet {name: 'Pluto', distance_au: 39.48, diameter_km: 2377, orbital_period_days: 90560.0, discovery_year: 1930})

CREATE (moon:Moon {name: 'Moon', diameter_km: 3474, orbital_period_days: 27.3, discovery_year: 0, notable_feature: 'Only natural satellite of Earth and only celestial body visited by humans'})
CREATE (phobos:Moon {name: 'Phobos', diameter_km: 22.5, orbital_period_days: 0.32, discovery_year: 1877, notable_feature: 'Larger and closer of Mars two moons'})
CREATE (deimos:Moon {name: 'Deimos', diameter_km: 12.4, orbital_period_days: 1.26, discovery_year: 1877, notable_feature: 'Smaller and outer moon of Mars'})
CREATE (io:Moon {name: 'Io', diameter_km: 3643, orbital_period_days: 1.77, discovery_year: 1610, notable_feature: 'Most volcanically active body in the Solar System'})
CREATE (europa:Moon {name: 'Europa', diameter_km: 3122, orbital_period_days: 3.55, discovery_year: 1610, notable_feature: 'Icy crust covering a subsurface liquid water ocean'})
CREATE (ganymede:Moon {name: 'Ganymede', diameter_km: 5268, orbital_period_days: 7.15, discovery_year: 1610, notable_feature: 'Largest moon in the Solar System, larger than Mercury'})
CREATE (callisto:Moon {name: 'Callisto', diameter_km: 4821, orbital_period_days: 16.69, discovery_year: 1610, notable_feature: 'Heavily cratered outermost Galilean moon'})
CREATE (titan:Moon {name: 'Titan', diameter_km: 5150, orbital_period_days: 15.95, discovery_year: 1655, notable_feature: 'Dense nitrogen atmosphere and liquid hydrocarbon lakes'})
CREATE (enceladus:Moon {name: 'Enceladus', diameter_km: 504, orbital_period_days: 1.37, discovery_year: 1789, notable_feature: 'Cryovolcanic plumes erupting from a subsurface ocean'})
CREATE (rhea:Moon {name: 'Rhea', diameter_km: 1528, orbital_period_days: 4.52, discovery_year: 1672, notable_feature: 'Second-largest moon of Saturn'})
CREATE (triton:Moon {name: 'Triton', diameter_km: 2707, orbital_period_days: 5.88, discovery_year: 1846, notable_feature: 'Largest moon of Neptune with a retrograde orbit'})

CREATE (inner_ss:Region {name: 'Inner Solar System', range_au: '0.3 - 2.0 AU', description: 'Region containing the four rocky terrestrial planets'})
CREATE (asteroid_belt:Region {name: 'Asteroid Belt', range_au: '2.2 - 3.2 AU', description: 'Torus-shaped region of rocky minor bodies between Mars and Jupiter'})
CREATE (outer_ss:Region {name: 'Outer Solar System', range_au: '5.0 - 30.1 AU', description: 'Region containing the four giant planets (gas giants and ice giants)'})
CREATE (kuiper_belt:Region {name: 'Kuiper Belt', range_au: '30.0 - 50.0 AU', description: 'Circumstellar disc of icy bodies beyond Neptune orbit'})

CREATE (apollo11:SpaceMission {name: 'Apollo 11', agency: 'NASA', launch_year: 1969, mission_type: 'Crewed Landing'})
CREATE (voyager1:SpaceMission {name: 'Voyager 1', agency: 'NASA', launch_year: 1977, mission_type: 'Flyby / Interstellar'})
CREATE (voyager2:SpaceMission {name: 'Voyager 2', agency: 'NASA', launch_year: 1977, mission_type: 'Grand Tour Flyby'})
CREATE (cassini:SpaceMission {name: 'Cassini-Huygens', agency: 'NASA/ESA/ASI', launch_year: 1997, mission_type: 'Orbiter / Lander'})
CREATE (newhorizons:SpaceMission {name: 'New Horizons', agency: 'NASA', launch_year: 2006, mission_type: 'Flyby'})
CREATE (juno:SpaceMission {name: 'Juno', agency: 'NASA', launch_year: 2011, mission_type: 'Orbiter'})

CREATE (mercury)-[:ORBITS]->(sun)
CREATE (venus)-[:ORBITS]->(sun)
CREATE (earth)-[:ORBITS]->(sun)
CREATE (mars)-[:ORBITS]->(sun)
CREATE (jupiter)-[:ORBITS]->(sun)
CREATE (saturn)-[:ORBITS]->(sun)
CREATE (uranus)-[:ORBITS]->(sun)
CREATE (neptune)-[:ORBITS]->(sun)
CREATE (ceres)-[:ORBITS]->(sun)
CREATE (pluto)-[:ORBITS]->(sun)

CREATE (moon)-[:ORBITS]->(earth)
CREATE (phobos)-[:ORBITS]->(mars)
CREATE (deimos)-[:ORBITS]->(mars)
CREATE (io)-[:ORBITS]->(jupiter)
CREATE (europa)-[:ORBITS]->(jupiter)
CREATE (ganymede)-[:ORBITS]->(jupiter)
CREATE (callisto)-[:ORBITS]->(jupiter)
CREATE (titan)-[:ORBITS]->(saturn)
CREATE (enceladus)-[:ORBITS]->(saturn)
CREATE (rhea)-[:ORBITS]->(saturn)
CREATE (triton)-[:ORBITS]->(neptune)

CREATE (mercury)-[:LOCATED_IN]->(inner_ss)
CREATE (venus)-[:LOCATED_IN]->(inner_ss)
CREATE (earth)-[:LOCATED_IN]->(inner_ss)
CREATE (mars)-[:LOCATED_IN]->(inner_ss)
CREATE (ceres)-[:LOCATED_IN]->(asteroid_belt)
CREATE (jupiter)-[:LOCATED_IN]->(outer_ss)
CREATE (saturn)-[:LOCATED_IN]->(outer_ss)
CREATE (uranus)-[:LOCATED_IN]->(outer_ss)
CREATE (neptune)-[:LOCATED_IN]->(outer_ss)
CREATE (pluto)-[:LOCATED_IN]->(kuiper_belt)

CREATE (apollo11)-[:EXPLORED {year: 1969}]->(moon)
CREATE (voyager1)-[:EXPLORED {year: 1979}]->(jupiter)
CREATE (voyager1)-[:EXPLORED {year: 1980}]->(saturn)
CREATE (voyager1)-[:EXPLORED {year: 1980}]->(titan)
CREATE (voyager2)-[:EXPLORED {year: 1979}]->(jupiter)
CREATE (voyager2)-[:EXPLORED {year: 1981}]->(saturn)
CREATE (voyager2)-[:EXPLORED {year: 1986}]->(uranus)
CREATE (voyager2)-[:EXPLORED {year: 1989}]->(neptune)
CREATE (voyager2)-[:EXPLORED {year: 1989}]->(triton)
CREATE (cassini)-[:EXPLORED {year: 2004}]->(saturn)
CREATE (cassini)-[:EXPLORED {year: 2005}]->(titan)
CREATE (cassini)-[:EXPLORED {year: 2005}]->(enceladus)
CREATE (juno)-[:EXPLORED {year: 2016}]->(jupiter)
CREATE (newhorizons)-[:EXPLORED {year: 2015}]->(pluto)

CREATE (inner_ss)-[:NEXT_REGION]->(asteroid_belt)
CREATE (asteroid_belt)-[:NEXT_REGION]->(outer_ss)
CREATE (outer_ss)-[:NEXT_REGION]->(kuiper_belt);

// ----------------------------------------------------------------------------
// PART B: RDFS ONTOLOGY LAYER (mirrors rdflib-neo4j SHORTEN import)
// ----------------------------------------------------------------------------
CREATE (c_cb:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#CelestialBody', rdfs__label: 'CelestialBody', rdfs__comment: 'Any natural astronomical object in the Solar System'})
CREATE (c_reg:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Region', rdfs__label: 'Region', rdfs__comment: 'A spatial zone of the Solar System defined by heliocentric distance'})
CREATE (c_mis:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#SpaceMission', rdfs__label: 'SpaceMission', rdfs__comment: 'A crewed or robotic spacecraft mission exploring the Solar System'})
CREATE (c_star:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Star', rdfs__label: 'Star', rdfs__comment: 'A luminous sphere of plasma held together by gravity'})
CREATE (c_plan:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Planet', rdfs__label: 'Planet', rdfs__comment: 'A major planet orbiting the Sun'})
CREATE (c_dp:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#DwarfPlanet', rdfs__label: 'DwarfPlanet', rdfs__comment: 'A planetary-mass body that has not cleared its orbital neighborhood'})
CREATE (c_moon:Resource:rdfs__Class {uri: 'http://inf528.gsu.edu.tr/solar-system#Moon', rdfs__label: 'Moon', rdfs__comment: 'A natural satellite orbiting a planet'})

CREATE (c_star)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_plan)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_dp)-[:rdfs__subClassOf]->(c_cb)
CREATE (c_moon)-[:rdfs__subClassOf]->(c_cb)

CREATE (p_orbits:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS', rdfs__label: 'ORBITS'})
CREATE (p_loc:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#LOCATED_IN', rdfs__label: 'LOCATED_IN'})
CREATE (p_exp:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#EXPLORED', rdfs__label: 'EXPLORED'})
CREATE (p_next:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#NEXT_REGION', rdfs__label: 'NEXT_REGION'})
CREATE (p_osi:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#ORBITS_SUN_INDIRECTLY', rdfs__label: 'ORBITS_SUN_INDIRECTLY'})
CREATE (p_ili:Resource:rdf__Property {uri: 'http://inf528.gsu.edu.tr/solar-system#INDIRECTLY_LOCATED_IN', rdfs__label: 'INDIRECTLY_LOCATED_IN'})

CREATE (p_orbits)-[:rdfs__domain]->(c_cb)
CREATE (p_orbits)-[:rdfs__range]->(c_cb)
CREATE (p_loc)-[:rdfs__domain]->(c_cb)
CREATE (p_loc)-[:rdfs__range]->(c_reg)
CREATE (p_exp)-[:rdfs__domain]->(c_mis)
CREATE (p_exp)-[:rdfs__range]->(c_cb)
CREATE (p_next)-[:rdfs__domain]->(c_reg)
CREATE (p_next)-[:rdfs__range]->(c_reg)
CREATE (p_osi)-[:rdfs__domain]->(c_moon)
CREATE (p_osi)-[:rdfs__range]->(c_star)
CREATE (p_ili)-[:rdfs__domain]->(c_moon)
CREATE (p_ili)-[:rdfs__range]->(c_reg);

// ----------------------------------------------------------------------------
// PART C: INSTANCE_OF LINKS (32 domain nodes -> ontology classes)
// ----------------------------------------------------------------------------
MATCH (n)
WHERE NOT n:Resource
UNWIND labels(n) AS lbl
MATCH (cls:rdfs__Class {rdfs__label: lbl})
MERGE (n)-[:INSTANCE_OF]->(cls);

// ----------------------------------------------------------------------------
// PART D: CYPHER INFERENCE RULES (22 inferred relationships, inferred: true)
// ----------------------------------------------------------------------------
MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:ORBITS]->(s:Star)
MERGE (m)-[r:ORBITS_SUN_INDIRECTLY]->(s)
SET r.inferred = true,
    r.rule = 'transitive_heliocentric_orbit',
    r.via_planet = p.name;

MATCH (m:Moon)-[:ORBITS]->(p:Planet)-[:LOCATED_IN]->(reg:Region)
MERGE (m)-[r:INDIRECTLY_LOCATED_IN]->(reg)
SET r.inferred = true,
    r.rule = 'inherited_region_membership',
    r.via_planet = p.name;
