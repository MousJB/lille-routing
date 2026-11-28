"""Tournées construites sans optimisation."""
from __future__ import annotations

from .data import Scenario
from .metrics import distance_matrix


def arrival_order_routes(scenario: Scenario) -> list[list[int]]:
    """Méthode naïve : on charge dans l'ordre des commandes, camion plein, camion suivant.

    Peut produire plus de tournées que de camions : un camion fait alors un second tour.
    """
    routes: list[list[int]] = [[]]
    load = 0
    for index, customer in enumerate(scenario.customers, start=1):
        if load + customer.demand > scenario.capacity:
            routes.append([])
            load = 0
        routes[-1].append(index)
        load += customer.demand
    return routes


def nearest_neighbour_routes(scenario: Scenario) -> list[list[int]]:
    """Référence plus exigeante : « le chauffeur va au client livrable le plus proche »."""
    matrix = distance_matrix(scenario)
    remaining = set(range(1, len(scenario.customers) + 1))
    routes = []
    while remaining:
        route, here, load = [], 0, 0
        while True:
            fits = [
                i for i in remaining
                if load + scenario.customers[i - 1].demand <= scenario.capacity
            ]
            if not fits:
                break
            here = min(fits, key=lambda i: matrix[here][i])
            route.append(here)
            load += scenario.customers[here - 1].demand
            remaining.remove(here)
        routes.append(route)
    return routes
