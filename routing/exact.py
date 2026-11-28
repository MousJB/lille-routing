"""Modèle exact (CP-SAT) : sert à contrôler la qualité de l'heuristique de tournées."""
from __future__ import annotations

from ortools.sat.python import cp_model

from .data import Scenario
from .metrics import distance_matrix


def solve_exact(
    scenario: Scenario, hint: list[list[int]] | None = None, time_limit: float = 30.0
) -> tuple[float, float, bool]:
    """Retourne (meilleure distance km, borne inférieure km, optimalité prouvée)."""
    matrix = [[round(d * 1000) for d in row] for row in distance_matrix(scenario)]
    n = len(matrix)
    demands = [0] + [c.demand for c in scenario.customers]

    model = cp_model.CpModel()
    arcs = {
        (i, j): model.new_bool_var(f"a_{i}_{j}")
        for i in range(n)
        for j in range(n)
        if i != j
    }
    model.add_multiple_circuit([(i, j, lit) for (i, j), lit in arcs.items()])
    model.add(sum(arcs[0, j] for j in range(1, n)) <= scenario.vehicles)

    # charge cumulée après chaque client (formulation de Miller-Tucker-Zemlin)
    load = [model.new_int_var(demands[i], scenario.capacity, f"l_{i}") for i in range(n)]
    for (i, j), literal in arcs.items():
        if i and j:
            model.add(load[j] >= load[i] + demands[j]).only_enforce_if(literal)
    model.minimize(sum(matrix[i][j] * literal for (i, j), literal in arcs.items()))

    if hint:
        used = {arc for r in hint if r for arc in zip([0, *r], [*r, 0])}
        for arc, literal in arcs.items():
            model.add_hint(literal, arc in used)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_workers = 8
    solver.parameters.random_seed = 42
    status = solver.solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        raise RuntimeError(f"aucune solution : {solver.status_name(status)}")
    return (
        solver.objective_value / 1000,
        solver.best_objective_bound / 1000,
        status == cp_model.OPTIMAL,
    )
