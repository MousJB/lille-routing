"""Distances à vol d'oiseau et vérification des tournées.

Une tournée est la liste des indices clients visités ; départ et retour au dépôt (0).
"""
from __future__ import annotations

from .data import Scenario, haversine_km


def distance_matrix(scenario: Scenario) -> list[list[float]]:
    points = scenario.points
    return [[haversine_km(a, b) for b in points] for a in points]


def route_km(matrix, route: list[int]) -> float:
    if not route:
        return 0.0
    path = [0, *route, 0]
    return sum(matrix[a][b] for a, b in zip(path, path[1:]))


def total_km(matrix, routes: list[list[int]]) -> float:
    return sum(route_km(matrix, r) for r in routes)


def route_load(scenario: Scenario, route: list[int]) -> int:
    return sum(scenario.customers[i - 1].demand for i in route)


def check_routes(scenario: Scenario, routes: list[list[int]]) -> None:
    for route in routes:
        if route_load(scenario, route) > scenario.capacity:
            raise ValueError(f"capacité dépassée : {route}")
    visited = sorted(i for r in routes for i in r)
    if visited != list(range(1, len(scenario.customers) + 1)):
        raise ValueError("chaque client doit être livré exactement une fois")
