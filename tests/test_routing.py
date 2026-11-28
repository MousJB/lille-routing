from itertools import permutations
from pathlib import Path

import pytest

from routing.baseline import arrival_order_routes, nearest_neighbour_routes
from routing.data import build_scenario, haversine_km, load_communes
from routing.exact import solve_exact
from routing.metrics import check_routes, distance_matrix, total_km
from routing.solver import solve

DATA = Path(__file__).resolve().parents[1] / "data" / "communes_mel.csv"


def test_haversine_lille_roubaix():
    assert haversine_km((50.6292, 3.0573), (50.6916, 3.1736)) == pytest.approx(10.7, abs=0.4)


def test_scenario_has_20_real_communes_and_needs_all_three_trucks():
    scenario = build_scenario(load_communes(DATA), seed=0)
    assert len(scenario.customers) == 20
    assert len({c.name for c in scenario.customers}) == 20
    demand = sum(c.demand for c in scenario.customers)
    assert 2 * scenario.capacity < demand <= scenario.vehicles * scenario.capacity
    assert scenario == build_scenario(load_communes(DATA), seed=0)


def test_solver_matches_exhaustive_search_on_a_small_case():
    scenario = build_scenario(load_communes(DATA), seed=3, n_customers=6, vehicles=2)
    matrix = distance_matrix(scenario)
    demand = [0] + [c.demand for c in scenario.customers]

    def best_split(order):
        for cut in range(len(order) + 1):
            routes = [list(order[:cut]), list(order[cut:])]
            if all(sum(demand[i] for i in r) <= scenario.capacity for r in routes):
                yield total_km(matrix, routes)

    exact = min(km for p in permutations(range(1, 7)) for km in best_split(p))
    routes = solve(scenario, time_limit=3)
    check_routes(scenario, routes)
    assert total_km(matrix, routes) == pytest.approx(exact, abs=0.01)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_solver_is_feasible_and_not_longer_than_naive_routes(seed):
    scenario = build_scenario(load_communes(DATA), seed=seed)
    matrix = distance_matrix(scenario)
    routes = solve(scenario, time_limit=5)
    check_routes(scenario, routes)
    assert len(routes) <= scenario.vehicles
    for naive in (arrival_order_routes(scenario), nearest_neighbour_routes(scenario)):
        check_routes(scenario, naive)
        assert total_km(matrix, routes) <= total_km(matrix, naive) + 1e-6


def test_exact_model_agrees_with_heuristic_on_a_small_case():
    scenario = build_scenario(load_communes(DATA), seed=3, n_customers=6, vehicles=2)
    km, _, proven = solve_exact(scenario)
    assert proven
    heuristic = total_km(distance_matrix(scenario), solve(scenario, 3))
    assert km == pytest.approx(heuristic, abs=0.01)


def test_check_routes_rejects_overload_and_forgotten_customer():
    scenario = build_scenario(load_communes(DATA), seed=0)
    with pytest.raises(ValueError, match="capacité"):
        check_routes(scenario, [list(range(1, 21))])
    with pytest.raises(ValueError, match="client"):
        check_routes(scenario, [[1, 2, 3]])
