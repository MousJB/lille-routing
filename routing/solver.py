"""VRP avec capacité (OR-Tools routing)."""
from __future__ import annotations

from ortools.constraint_solver import pywrapcp, routing_enums_pb2

from .data import Scenario
from .metrics import distance_matrix


def solve(scenario: Scenario, time_limit: int = 10) -> list[list[int]]:
    """Minimise la distance totale. Un camion peut rester au dépôt."""
    matrix = [[round(d * 1000) for d in row] for row in distance_matrix(scenario)]  # mètres
    demands = [0] + [c.demand for c in scenario.customers]

    manager = pywrapcp.RoutingIndexManager(len(matrix), scenario.vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    def distance(i, j):
        return matrix[manager.IndexToNode(i)][manager.IndexToNode(j)]

    def demand(i):
        return demands[manager.IndexToNode(i)]

    routing.SetArcCostEvaluatorOfAllVehicles(routing.RegisterTransitCallback(distance))
    routing.AddDimensionWithVehicleCapacity(
        routing.RegisterUnaryTransitCallback(demand),
        0,
        [scenario.capacity] * scenario.vehicles,
        True,
        "charge",
    )

    parameters = pywrapcp.DefaultRoutingSearchParameters()
    parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
    )
    parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    parameters.time_limit.FromSeconds(int(time_limit))

    solution = routing.SolveWithParameters(parameters)
    if solution is None:
        raise RuntimeError("aucune solution : vérifiez la capacité de la flotte")

    routes = []
    for vehicle in range(scenario.vehicles):
        index, route = routing.Start(vehicle), []
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            if node:
                route.append(node)
            index = solution.Value(routing.NextVar(index))
        if route:
            routes.append(route)
    return routes
