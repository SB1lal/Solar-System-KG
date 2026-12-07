"""
INF 528 - Assignment #4 - Task 2: RDFS Ontology Construction
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Builds the Solar System RDFS ontology programmatically with Python's rdflib
and serializes it to Turtle format (ontology/solar_system.ttl).
"""

from pathlib import Path
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS


def build_solar_system_ontology(output_path: Path) -> Graph:
    g = Graph()

    SS = Namespace("http://inf528.gsu.edu.tr/solar-system#")
    g.bind("ss", SS)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)

    # ------------------------------------------------------------------
    # 1. Top-level RDFS Classes (3 core classes)
    # ------------------------------------------------------------------
    top_classes = [
        (SS.CelestialBody, "CelestialBody", "Any natural astronomical object in the Solar System"),
        (SS.Region, "Region", "A spatial zone of the Solar System defined by heliocentric distance"),
        (SS.SpaceMission, "SpaceMission", "A crewed or robotic spacecraft mission exploring the Solar System"),
    ]
    for uri, label, comment in top_classes:
        g.add((uri, RDF.type, RDFS.Class))
        g.add((uri, RDFS.label, Literal(label)))
        g.add((uri, RDFS.comment, Literal(comment)))

    # ------------------------------------------------------------------
    # 2. Subclasses of CelestialBody (rdfs:subClassOf)
    #    Class names match Neo4j node labels 1-to-1.
    # ------------------------------------------------------------------
    subclasses = [
        (SS.Star, "Star", SS.CelestialBody, "A luminous sphere of plasma held together by gravity"),
        (SS.Planet, "Planet", SS.CelestialBody, "A major planet orbiting the Sun"),
        (SS.DwarfPlanet, "DwarfPlanet", SS.CelestialBody, "A planetary-mass body that has not cleared its orbital neighborhood"),
        (SS.Moon, "Moon", SS.CelestialBody, "A natural satellite orbiting a planet"),
    ]
    for uri, label, parent, comment in subclasses:
        g.add((uri, RDF.type, RDFS.Class))
        g.add((uri, RDFS.subClassOf, parent))
        g.add((uri, RDFS.label, Literal(label)))
        g.add((uri, RDFS.comment, Literal(comment)))

    # ------------------------------------------------------------------
    # 3. Relationship Types (rdf:Property) with rdfs:domain & rdfs:range
    #    Property names match Neo4j relationship types 1-to-1.
    # ------------------------------------------------------------------
    properties = [
        (
            SS.ORBITS,
            "ORBITS",
            SS.CelestialBody,
            SS.CelestialBody,
            "Direct gravitational orbital relationship between two celestial bodies",
        ),
        (
            SS.LOCATED_IN,
            "LOCATED_IN",
            SS.CelestialBody,
            SS.Region,
            "Direct spatial containment of a celestial body within a Solar System region",
        ),
        (
            SS.EXPLORED,
            "EXPLORED",
            SS.SpaceMission,
            SS.CelestialBody,
            "Exploration of a celestial body by a space mission",
        ),
        (
            SS.NEXT_REGION,
            "NEXT_REGION",
            SS.Region,
            SS.Region,
            "Outward radial ordering from one Solar System region to the adjacent outer region",
        ),
        (
            SS.ORBITS_SUN_INDIRECTLY,
            "ORBITS_SUN_INDIRECTLY",
            SS.Moon,
            SS.Star,
            "Inferred transitive heliocentric orbit derived from Moon ORBITS Planet and Planet ORBITS Star",
        ),
        (
            SS.INDIRECTLY_LOCATED_IN,
            "INDIRECTLY_LOCATED_IN",
            SS.Moon,
            SS.Region,
            "Inferred spatial region membership derived from Moon ORBITS Planet and Planet LOCATED_IN Region",
        ),
    ]

    for uri, label, domain, range_, comment in properties:
        g.add((uri, RDF.type, RDF.Property))
        g.add((uri, RDFS.label, Literal(label)))
        g.add((uri, RDFS.domain, domain))
        g.add((uri, RDFS.range, range_))
        g.add((uri, RDFS.comment, Literal(comment)))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(output_path), format="turtle")
    return g


if __name__ == "__main__":
    ttl_path = Path(__file__).resolve().parent / "solar_system.ttl"
    graph = build_solar_system_ontology(ttl_path)
    print(f"Serialized RDFS ontology to: {ttl_path}")
    print(f"Total RDF triples: {len(graph)}")
    print("\n--- Turtle Preview ---")
    print(graph.serialize(format="turtle"))
