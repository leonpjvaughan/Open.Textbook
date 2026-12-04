# AGENTS.md — Leaving Certificate Applied Mathematics

Read the root and `books/AGENTS.md` first. **Leaving Certificate Applied Mathematics** (2019
specification), `O`/`H`: a written examination worth **80%** and a **modelling project worth
20%** on an annual SEC brief.

- **Strand 1, *Mathematical modelling*, is not content**: it is the process the other strands
  are applied through, delivered by the chapter formula and Chapter 1.
- **Strand 2 (networks, spanning trees, shortest paths, adjacency matrices, dynamic
  programming) has no counterpart in any other book.** Do not adapt a chapter from elsewhere.
- **The specification numbers only its strands**: `refs:` is `S2`, never `S2.3`.
- **Chapter 9 teaches the modelling project.** A figure that models a real situation is closer
  to the examined task than one that draws a graph.
- **`sympy` and `units`**: `dimensions` for a quantity with a unit, `sigfigs` where rounding
  is claimed. A missing unit is the likeliest and costliest error here.
- **Mechanics notation is the SEC's**: $g = 9.8\ \text{m s}^{-2}$, $i$ and $j$ for unit
  vectors.
- **A procedure is drawn as a stepper** (Kruskal beside Prim, Dijkstra settlement by
  settlement).
- **The author chooses the chapter problem** where `curriculum.yaml` has no `anchor`.
