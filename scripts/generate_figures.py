"""
INF 528 - Assignment #4 - High-Legibility Publication Figures for PDF Report
Topic: The Solar System (Le Systeme Solaire)
Author: Seyit Bilal Celik (17411007)

Generates:
  1. report/fig1_lpg_vs_kg.png       - Vertically stacked large-format LPG (Task 1) vs. KG (Task 2)
  2. report/fig2_graphrag_flow.png   - Large-format GraphRAG (Text2Cypher) Pipeline Diagram
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import networkx as nx

ROOT_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT_DIR / "report"


def draw_fig1_lpg_vs_kg() -> tuple[Path, Path, Path]:
    """Create large, high-legibility Panel A (LPG), Panel B (KG), plus combined stacked figure."""
    palette = {
        "Star": "#F59E0B",
        "Planet": "#2563EB",
        "DwarfPlanet": "#7C3AED",
        "Moon": "#10B981",
        "Region": "#64748B",
        "SpaceMission": "#EC4899",
        "OntologyClass": "#0F172A",
    }

    pos_lpg = {
        "Sun": (0.0, 0.0),
        "Mercury": (-2.4, 1.35),
        "Venus": (-1.5, 2.0),
        "Earth": (-3.0, 0.15),
        "Mars": (-2.2, -1.35),
        "Ceres": (0.15, -2.30),
        "Pluto": (4.4, -1.95),
        "Jupiter": (2.2, 1.35),
        "Saturn": (3.2, -0.05),
        "Uranus": (2.7, -1.55),
        "Neptune": (1.3, -2.05),
        "Moon": (-4.5, 0.45),
        "Phobos": (-3.8, -1.05),
        "Deimos": (-3.5, -2.05),
        "Io": (1.1, 2.55),
        "Europa": (2.2, 2.75),
        "Ganymede": (3.35, 2.55),
        "Callisto": (4.25, 1.95),
        "Titan": (4.7, 0.75),
        "Enceladus": (4.85, -0.20),
        "Rhea": (4.5, -1.05),
        "Triton": (1.5, -3.20),
        "Inner Solar System": (-4.1, 2.35),
        "Asteroid Belt": (-0.65, -3.25),
        "Outer Solar System": (-0.1, 2.95),
        "Kuiper Belt": (4.85, -3.05),
        "Apollo 11": (-5.55, -0.25),
        "Juno": (0.75, 1.85),
        "Voyager 1": (4.35, 1.35),
        "Voyager 2": (3.25, -2.85),
        "Cassini-Huygens": (5.85, 0.25),
        "New Horizons": (5.65, -1.55),
    }

    node_types = {
        "Sun": "Star",
        "Mercury": "Planet", "Venus": "Planet", "Earth": "Planet", "Mars": "Planet",
        "Jupiter": "Planet", "Saturn": "Planet", "Uranus": "Planet", "Neptune": "Planet",
        "Ceres": "DwarfPlanet", "Pluto": "DwarfPlanet",
        "Moon": "Moon", "Phobos": "Moon", "Deimos": "Moon",
        "Io": "Moon", "Europa": "Moon", "Ganymede": "Moon", "Callisto": "Moon",
        "Titan": "Moon", "Enceladus": "Moon", "Rhea": "Moon", "Triton": "Moon",
        "Inner Solar System": "Region", "Asteroid Belt": "Region",
        "Outer Solar System": "Region", "Kuiper Belt": "Region",
        "Apollo 11": "SpaceMission", "Juno": "SpaceMission", "Voyager 1": "SpaceMission",
        "Voyager 2": "SpaceMission", "Cassini-Huygens": "SpaceMission", "New Horizons": "SpaceMission",
    }

    orbits_edges = [
        ("Mercury", "Sun"), ("Venus", "Sun"), ("Earth", "Sun"), ("Mars", "Sun"),
        ("Jupiter", "Sun"), ("Saturn", "Sun"), ("Uranus", "Sun"), ("Neptune", "Sun"),
        ("Ceres", "Sun"), ("Pluto", "Sun"),
        ("Moon", "Earth"), ("Phobos", "Mars"), ("Deimos", "Mars"),
        ("Io", "Jupiter"), ("Europa", "Jupiter"), ("Ganymede", "Jupiter"), ("Callisto", "Jupiter"),
        ("Titan", "Saturn"), ("Enceladus", "Saturn"), ("Rhea", "Saturn"), ("Triton", "Neptune"),
    ]
    located_edges = [
        ("Mercury", "Inner Solar System"), ("Venus", "Inner Solar System"),
        ("Earth", "Inner Solar System"), ("Mars", "Inner Solar System"),
        ("Ceres", "Asteroid Belt"),
        ("Jupiter", "Outer Solar System"), ("Saturn", "Outer Solar System"),
        ("Uranus", "Outer Solar System"), ("Neptune", "Outer Solar System"),
        ("Pluto", "Kuiper Belt"),
    ]
    explored_edges = [
        ("Apollo 11", "Moon"), ("Juno", "Jupiter"),
        ("Voyager 1", "Jupiter"), ("Voyager 1", "Saturn"), ("Voyager 1", "Titan"),
        ("Voyager 2", "Jupiter"), ("Voyager 2", "Saturn"), ("Voyager 2", "Uranus"),
        ("Voyager 2", "Neptune"), ("Voyager 2", "Triton"),
        ("Cassini-Huygens", "Saturn"), ("Cassini-Huygens", "Titan"), ("Cassini-Huygens", "Enceladus"),
        ("New Horizons", "Pluto"),
    ]
    next_region_edges = [
        ("Inner Solar System", "Asteroid Belt"),
        ("Asteroid Belt", "Outer Solar System"),
        ("Outer Solar System", "Kuiper Belt"),
    ]
    inferred_sun_edges = [
        (m, "Sun") for m in ["Moon", "Phobos", "Deimos", "Io", "Europa", "Ganymede", "Callisto", "Titan", "Enceladus", "Rhea", "Triton"]
    ]

    # Helper to draw Panel A on any axes
    G1 = nx.DiGraph()
    G1.add_nodes_from(pos_lpg.keys())
    G1.add_edges_from(orbits_edges + located_edges + explored_edges + next_region_edges)
    sizes_1 = [540 if node_types[n] == "Star" else (290 if node_types[n] == "Planet" else 185) for n in G1.nodes()]
    colors_1 = [palette[node_types[n]] for n in G1.nodes()]

    label_offsets = {
        "Sun": (0.0, -0.40),
        "Jupiter": (0.0, -0.36),
        "Saturn": (0.0, -0.36),
        "Cassini-Huygens": (0.0, 0.30),
        "Voyager 1": (0.0, 0.28),
        "New Horizons": (0.0, -0.32),
        "Outer Solar System": (0.0, 0.28),
        "Inner Solar System": (0.0, 0.28),
        "Europa": (0.0, 0.26),
        "Io": (0.0, 0.26),
        "Ganymede": (0.0, 0.26),
        "Callisto": (0.0, 0.26),
    }

    def render_panel_a(ax):
        nx.draw_networkx_edges(G1, pos_lpg, edgelist=orbits_edges, ax=ax, edge_color="#1D4ED8", width=1.6, alpha=0.8, arrows=True, arrowsize=11)
        nx.draw_networkx_edges(G1, pos_lpg, edgelist=located_edges, ax=ax, edge_color="#94A3B8", width=1.1, alpha=0.6, arrows=True, arrowsize=9)
        nx.draw_networkx_edges(G1, pos_lpg, edgelist=explored_edges, ax=ax, edge_color="#DB2777", width=1.3, alpha=0.72, arrows=True, arrowsize=9)
        nx.draw_networkx_edges(G1, pos_lpg, edgelist=next_region_edges, ax=ax, edge_color="#475569", width=1.2, alpha=0.55, style="dotted", arrows=True, arrowsize=9)
        nx.draw_networkx_nodes(G1, pos_lpg, ax=ax, node_size=sizes_1, node_color=colors_1, edgecolors="white", linewidths=1.3)
        for n, (x, y) in pos_lpg.items():
            dx, dy = label_offsets.get(n, (0.0, -0.32))
            va = "bottom" if dy > 0 else "top"
            ax.text(
                x + dx, y + dy, n,
                fontsize=8.4 if node_types[n] in ("Star", "Planet") else 7.8,
                ha="center", va=va, color="#0F172A",
                fontweight="bold" if node_types[n] in ("Star", "Planet") else "normal",
                bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none", alpha=0.75),
            )
        ax.set_title(
            "A. Pure Labeled Property Graph (Task 1 — LPG)\n32 Domain Nodes · 48 Explicit Relationships · 0 Inferred Relationships",
            fontsize=11.4, fontweight="bold", color="#0F172A", pad=8,
        )
        ax.text(
            0.015, 0.04,
            "Limitation in Stage 1 (LPG):\nCannot directly answer 'Which moons\nindirectly orbit the Sun?'\n(No RDFS ontology or inference rules)",
            transform=ax.transAxes, fontsize=8.0, color="#991B1B",
            bbox=dict(boxstyle="round,pad=0.40", facecolor="#FEF2F2", edgecolor="#FCA5A5", linewidth=1.0),
        )
        ax.set_xlim(-6.3, 6.75)
        ax.set_ylim(-3.90, 3.65)
        ax.axis("off")
        ax.add_patch(FancyBboxPatch((-6.2, -3.82), 12.85, 7.38, boxstyle="round,pad=0.06", facecolor="none", edgecolor="#E2E8F0", linewidth=1.0))

    def render_panel_b(ax):
        ax.set_xlim(-6.3, 6.75)
        ax.set_ylim(-3.95, 5.75)
        ax.add_patch(FancyBboxPatch((-6.2, -3.88), 12.85, 9.52, boxstyle="round,pad=0.06", facecolor="none", edgecolor="#E2E8F0", linewidth=1.0))

        ont_box = FancyBboxPatch((-5.95, 3.22), 12.35, 2.28, boxstyle="round,pad=0.10", facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.1, linestyle="--")
        ax.add_patch(ont_box)
        ax.text(-5.78, 5.26, "RDFS Ontology Layer (55 triples loaded via rdflib-neo4j)", fontsize=9.0, fontweight="bold", color="#334155")

        ont_pos = {
            "CelestialBody": (-1.55, 4.72),
            "Star": (-4.35, 3.68),
            "Planet": (-2.55, 3.68),
            "DwarfPlanet": (-0.60, 3.68),
            "Moon": (1.25, 3.68),
            "Region": (3.35, 4.22),
            "SpaceMission": (5.25, 4.22),
        }
        G_ont = nx.DiGraph()
        G_ont.add_nodes_from(ont_pos.keys())
        sub_edges = [("Star", "CelestialBody"), ("Planet", "CelestialBody"), ("DwarfPlanet", "CelestialBody"), ("Moon", "CelestialBody")]
        G_ont.add_edges_from(sub_edges)

        nx.draw_networkx_edges(G_ont, ont_pos, edgelist=sub_edges, ax=ax, edge_color="#0F172A", width=1.5, arrows=True, arrowsize=11)
        for cname, (cx, cy) in ont_pos.items():
            w = 1.85 if len(cname) > 9 else 1.32
            box = FancyBboxPatch((cx - w / 2, cy - 0.25), w, 0.50, boxstyle="round,pad=0.06", facecolor="#0F172A", edgecolor="#334155", linewidth=0.9)
            ax.add_patch(box)
            ax.text(cx, cy, cname, fontsize=8.3, color="white", ha="center", va="center", fontweight="bold")

        ax.text(
            -1.55, 4.22, "rdfs:subClassOf", fontsize=7.8, style="italic", color="#334155", ha="center",
            bbox=dict(boxstyle="round,pad=0.14", facecolor="#F8FAFC", edgecolor="none", alpha=0.95),
        )

        pos_kg = {n: (x, y * 0.84 - 0.42) for n, (x, y) in pos_lpg.items()}
        sample_inst = [
            ("Sun", "Star"), ("Jupiter", "Planet"), ("Pluto", "DwarfPlanet"),
            ("Europa", "Moon"), ("Outer Solar System", "Region"), ("Cassini-Huygens", "SpaceMission"),
        ]
        for dn, cn in sample_inst:
            x1, y1 = pos_kg[dn]
            x2, y2 = ont_pos[cn]
            ax.add_patch(FancyArrowPatch((x1, y1 + 0.16), (x2, y2 - 0.27), arrowstyle="-|>", mutation_scale=9, color="#94A3B8", linestyle=":", linewidth=1.0, alpha=0.8))

        nx.draw_networkx_edges(G1, pos_kg, edgelist=orbits_edges, ax=ax, edge_color="#93C5FD", width=1.1, alpha=0.65, arrows=True, arrowsize=8)
        nx.draw_networkx_edges(G1, pos_kg, edgelist=located_edges + explored_edges + next_region_edges, ax=ax, edge_color="#CBD5E1", width=0.8, alpha=0.45, arrows=True, arrowsize=7)

        G_inf = nx.DiGraph()
        G_inf.add_nodes_from(pos_kg.keys())
        G_inf.add_edges_from(inferred_sun_edges)
        nx.draw_networkx_edges(
            G_inf, pos_kg, edgelist=inferred_sun_edges, ax=ax,
            edge_color="#DC2626", width=1.8, style="dashed", alpha=0.9,
            arrows=True, arrowsize=11, connectionstyle="arc3,rad=0.12",
        )
        nx.draw_networkx_nodes(G1, pos_kg, ax=ax, node_size=[s * 0.92 for s in sizes_1], node_color=colors_1, edgecolors="white", linewidths=1.2)
        for n, (x, y) in pos_kg.items():
            if node_types[n] in ("Star", "Planet", "Moon", "DwarfPlanet"):
                dx, dy = label_offsets.get(n, (0.0, -0.30))
                va = "bottom" if dy > 0 else "top"
                ax.text(
                    x + dx, y + dy * 0.9, n,
                    fontsize=8.1 if node_types[n] in ("Star", "Planet") else 7.5,
                    ha="center", va=va, color="#0F172A",
                    fontweight="bold" if node_types[n] in ("Star", "Planet") else "normal",
                    bbox=dict(boxstyle="round,pad=0.07", facecolor="white", edgecolor="none", alpha=0.75),
                )

        ax.set_title(
            "B. Knowledge Graph (Task 2 — LPG + RDFS Ontology + Cypher Inference)\n45 Total Nodes · 118 Total Relationships · +22 Inferred Edges (0 Domain/Range Violations)",
            fontsize=11.4, fontweight="bold", color="#0F172A", pad=8,
        )
        ax.text(
            0.015, 0.035,
            "Materialized Inference Rules (inferred: true):\n• 11 ORBITS_SUN_INDIRECTLY (Moon → Sun, red dashed)\n• 11 INDIRECTLY_LOCATED_IN (Moon → Region)\n• 32 INSTANCE_OF links (dotted gray) to RDFS classes",
            transform=ax.transAxes, fontsize=8.2, color="#065F46",
            bbox=dict(boxstyle="round,pad=0.42", facecolor="#ECFDF5", edgecolor="#6EE7B7", linewidth=1.0),
        )
        ax.axis("off")

    legend_handles_a = [
        mpatches.Patch(color=palette["Star"], label="Star"),
        mpatches.Patch(color=palette["Planet"], label="Planet"),
        mpatches.Patch(color=palette["DwarfPlanet"], label="DwarfPlanet"),
        mpatches.Patch(color=palette["Moon"], label="Moon"),
        mpatches.Patch(color=palette["Region"], label="Region"),
        mpatches.Patch(color=palette["SpaceMission"], label="SpaceMission"),
        plt.Line2D([0], [0], color="#1D4ED8", lw=1.8, label="Explicit ORBITS"),
        plt.Line2D([0], [0], color="#DB2777", lw=1.6, label="EXPLORED"),
    ]
    legend_handles_b = [
        mpatches.Patch(color=palette["Star"], label="Star"),
        mpatches.Patch(color=palette["Planet"], label="Planet"),
        mpatches.Patch(color=palette["DwarfPlanet"], label="DwarfPlanet"),
        mpatches.Patch(color=palette["Moon"], label="Moon"),
        mpatches.Patch(color=palette["Region"], label="Region"),
        mpatches.Patch(color=palette["SpaceMission"], label="SpaceMission"),
        mpatches.Patch(color=palette["OntologyClass"], label="RDFS Class"),
        plt.Line2D([0], [0], color="#1D4ED8", lw=1.8, label="Explicit ORBITS"),
        plt.Line2D([0], [0], color="#DC2626", lw=2.0, ls="--", label="Inferred (inferred: true)"),
        plt.Line2D([0], [0], color="#94A3B8", lw=1.4, ls=":", label="INSTANCE_OF"),
    ]

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    # Save Panel A standalone (large landscape A4-width figure)
    fig_a, ax_a = plt.subplots(figsize=(10.8, 5.7), dpi=300)
    fig_a.patch.set_facecolor("white")
    render_panel_a(ax_a)
    fig_a.legend(handles=legend_handles_a, loc="lower center", ncol=4, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.4, bbox_to_anchor=(0.5, 0.008))
    plt.tight_layout(rect=[0, 0.095, 1, 1])
    out_a = REPORT_DIR / "fig1a_lpg.png"
    fig_a.savefig(out_a, dpi=300)
    plt.close(fig_a)

    # Save Panel B standalone (large landscape A4-width figure)
    fig_b, ax_b = plt.subplots(figsize=(10.8, 6.7), dpi=300)
    fig_b.patch.set_facecolor("white")
    render_panel_b(ax_b)
    fig_b.legend(handles=legend_handles_b, loc="lower center", ncol=5, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.3, bbox_to_anchor=(0.5, 0.008))
    plt.tight_layout(rect=[0, 0.085, 1, 1])
    out_b = REPORT_DIR / "fig1b_kg.png"
    fig_b.savefig(out_b, dpi=300)
    plt.close(fig_b)

    # Also save combined stacked figure for presentation / standalone viewing
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.8, 11.6), dpi=300, gridspec_kw={"height_ratios": [1.0, 1.22]})
    fig.patch.set_facecolor("white")
    render_panel_a(ax1)
    render_panel_b(ax2)
    fig.legend(handles=legend_handles_b, loc="lower center", ncol=5, frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1", fontsize=8.6, bbox_to_anchor=(0.5, 0.005))
    plt.tight_layout(rect=[0, 0.055, 1, 1], h_pad=1.6)
    out = REPORT_DIR / "fig1_lpg_vs_kg.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out_a, out_b, out


def draw_fig2_graphrag_flow() -> Path:
    """Create a large, crisp architectural diagram of the Text2Cypher GraphRAG Chatbot pipeline."""
    fig, ax = plt.subplots(figsize=(11.2, 3.8), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 3.8)
    ax.axis("off")

    boxes = [
        (0.15, 1.05, 1.85, 1.65, "#EFF6FF", "#2563EB", "1. User Query", "Natural language\nacross all 5\nquestion types"),
        (2.35, 1.05, 2.05, 1.65, "#F5F3FF", "#7C3AED", "2. LLM Text2Cypher", "Gemini 3.5 Flash-Lite\n+ Graph Schema\n+ Provenance Rules"),
        (4.75, 1.05, 1.85, 1.65, "#FEF3C7", "#D97706", "3. Safety & Repair", "Read-only guard\n+ Neo4j syntax\nauto-retry loop"),
        (6.95, 1.05, 1.85, 1.65, "#ECFDF5", "#059669", "4. Neo4j KG", "Explicit LPG edges\n+ RDFS Ontology\n+ inferred: true"),
        (9.15, 1.05, 1.90, 1.65, "#FDF2F8", "#DB2777", "5. Grounded Answer", "Gemini 3.5 Flash-Lite\nFact-grounded reply\n+ Provenance tag"),
    ]

    for x, y, w, h, fc, ec, title, body in boxes:
        patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", facecolor=fc, edgecolor=ec, linewidth=1.6)
        ax.add_patch(patch)
        ax.text(x + w / 2, y + h - 0.32, title, fontsize=9.8, fontweight="bold", color="#0F172A", ha="center", va="center")
        ax.text(x + w / 2, y + 0.58, body, fontsize=8.4, color="#334155", ha="center", va="center", linespacing=1.35)

    arrow_xs = [(2.04, 2.31), (4.44, 4.71), (6.64, 6.91), (8.84, 9.11)]
    for x1, x2 in arrow_xs:
        arr = FancyArrowPatch((x1, 1.87), (x2, 1.87), arrowstyle="-|>", mutation_scale=15, color="#334155", linewidth=1.6)
        ax.add_patch(arr)

    # Error-feedback retry arrow cleanly BELOW boxes 3 -> 2
    retry_arr = FancyArrowPatch(
        (5.68, 0.98), (3.38, 0.98),
        arrowstyle="-|>", mutation_scale=13, color="#DC2626", linewidth=1.5, linestyle="--",
        connectionstyle="arc3,rad=-0.24",
    )
    ax.add_patch(retry_arr)
    ax.text(4.53, 0.25, "On Cypher syntax error: feed Neo4j error back to LLM for auto-repair", fontsize=8.4, color="#DC2626", ha="center", style="italic")

    # Deterministic Provenance Classifier callout cleanly above stages 4 -> 5
    ax.text(
        8.80, 3.16,
        "Deterministic Provenance Classifier\n(audits rel types & inferred: true flags before answer synthesis)",
        fontsize=8.2, color="#065F46", ha="center",
        bbox=dict(boxstyle="round,pad=0.30", facecolor="#F0FDF4", edgecolor="#86EFAC", linewidth=1.0),
    )

    ax.set_title(
        "Solar System GraphRAG (Text2Cypher) Chatbot Pipeline with Explicit / Inferred Provenance",
        fontsize=11.5, fontweight="bold", color="#0F172A", pad=6,
    )

    plt.tight_layout()
    out = REPORT_DIR / "fig2_graphrag_flow.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


if __name__ == "__main__":
    pa, pb, p1 = draw_fig1_lpg_vs_kg()
    p2 = draw_fig2_graphrag_flow()
    print(f"Generated high-legibility figures:\n  - {pa}\n  - {pb}\n  - {p1}\n  - {p2}")
