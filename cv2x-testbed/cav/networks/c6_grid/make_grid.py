#!/usr/bin/env python3
"""Writes the C6 sources: a 5 x 5 grid of signalised junctions, 150 m apart, with a ring of entry
nodes, and 40 seeded origin-destination flows. Run once; the three XML files are committed.

    python3 make_grid.py
"""
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
N, D, SEED, FLOWS, VPH = 5, 150.0, 20261130, 40, 240

nodes, edges, entries, exits = ['<nodes>'], ['<edges>'], [], []
def nid(i, j): return f"g{i}{j}"
for i in range(N):
    for j in range(N):
        nodes.append(f'    <node id="{nid(i, j)}" x="{i * D:.0f}" y="{j * D:.0f}" type="traffic_light"/>')
def edge(a, b):
    edges.append(f'    <edge id="{a}_{b}" from="{a}" to="{b}" numLanes="1" speed="13.89"/>')
for i in range(N):
    for j in range(N):
        if i + 1 < N:
            edge(nid(i, j), nid(i + 1, j)); edge(nid(i + 1, j), nid(i, j))
        if j + 1 < N:
            edge(nid(i, j), nid(i, j + 1)); edge(nid(i, j + 1), nid(i, j))
for k in range(N):
    for name, (x, y), inner in ((f"w{k}", (-D, k * D), nid(0, k)), (f"e{k}", (N * D, k * D), nid(N - 1, k)),
                                (f"s{k}", (k * D, -D), nid(k, 0)), (f"n{k}", (k * D, N * D), nid(k, N - 1))):
        nodes.append(f'    <node id="{name}" x="{x:.0f}" y="{y:.0f}" type="priority"/>')
        edge(name, inner); edge(inner, name)
        entries.append(f"{name}_{inner}"); exits.append(f"{inner}_{name}")
rng = random.Random(SEED)
routes = ['<routes>', f'    <!-- C6: {FLOWS} origin-destination flows of {VPH} veh/h each, drawn with seed {SEED} by make_grid.py. -->',
          '    <vType id="car" accel="2.6" decel="4.5" emergencyDecel="8.0" sigma="0.5" length="5.0" minGap="2.5" maxSpeed="13.89"/>']
for f in range(FLOWS):
    o = rng.choice(entries)
    d = rng.choice([x for x in exits if x.split("_")[1] != o.split("_")[0]])
    routes.append(f'    <flow id="f{f:02d}" type="car" from="{o}" to="{d}" begin="0" end="90" vehsPerHour="{VPH}" departSpeed="max"/>')
(HERE / "nodes.nod.xml").write_text("\n".join(nodes + ['</nodes>']) + "\n")
(HERE / "edges.edg.xml").write_text("\n".join(edges + ['</edges>']) + "\n")
(HERE / "routes.rou.xml").write_text("\n".join(routes + ['</routes>']) + "\n")
print("wrote nodes, edges, routes:", len(nodes) - 1, "nodes,", len(edges) - 1, "edges,", FLOWS, "flows")
