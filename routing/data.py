"""Dépôt et clients dans la Métropole Européenne de Lille.

Positions : centres de vraies communes (geo.api.gouv.fr, Licence Ouverte).
Demandes : tirées aléatoirement (graine fixée).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from math import asin, ceil, cos, radians, sin, sqrt
from pathlib import Path

import pandas as pd

DEPOT_NAME = "Dépôt (CRT de Lesquin)"
DEPOT_POSITION = (50.5836, 3.0986)  # zone logistique au sud de Lille, position approchée


@dataclass(frozen=True)
class Customer:
    name: str
    lat: float
    lon: float
    demand: int  # palettes

    @property
    def position(self) -> tuple[float, float]:
        return self.lat, self.lon


@dataclass(frozen=True)
class Scenario:
    customers: tuple[Customer, ...]  # dans l'ordre d'arrivée des commandes
    vehicles: int
    capacity: int
    depot: tuple[float, float] = DEPOT_POSITION

    @property
    def points(self) -> list[tuple[float, float]]:
        """Indice 0 = dépôt, indices 1..n = clients."""
        return [self.depot] + [c.position for c in self.customers]


def haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (*a, *b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))


def load_communes(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"code": str})


def build_scenario(
    communes: pd.DataFrame,
    seed: int = 0,
    n_customers: int = 20,
    vehicles: int = 3,
    fill: float = 0.85,
) -> Scenario:
    """Tire `n_customers` communes (plus probables si plus peuplées) et leurs demandes.

    La capacité est réglée pour que la demande totale remplisse la flotte à environ `fill`.
    """
    rng = random.Random(seed)
    # tirage pondéré sans remise (clés d'Efraimidis-Spirakis)
    keyed = sorted(
        communes.itertuples(index=False),
        key=lambda row: rng.random() ** (1.0 / row.population),
        reverse=True,
    )[:n_customers]
    rng.shuffle(keyed)
    demands = [rng.randint(1, 9) for _ in keyed]
    capacity = max(max(demands), ceil(sum(demands) / (fill * vehicles)))
    customers = tuple(
        Customer(row.nom, float(row.lat), float(row.lon), d) for row, d in zip(keyed, demands)
    )
    return Scenario(customers, vehicles, capacity)
