"""Carte Folium des tournées."""
from __future__ import annotations

import folium

from .data import DEPOT_NAME, Scenario
from .metrics import distance_matrix, route_km, route_load

COLORS = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17")


def route_label(scenario: Scenario, index: int) -> str:
    """Au-delà du nombre de camions, les camions repartent pour un second tour."""
    truck = index % scenario.vehicles + 1
    turn = index // scenario.vehicles + 1
    return f"Camion {truck}" + (f", tour {turn}" if turn > 1 else "")


def routes_map(scenario: Scenario, routes: list[list[int]]) -> folium.Map:
    matrix = distance_matrix(scenario)
    points = scenario.points
    chart = folium.Map(location=scenario.depot, zoom_start=11, tiles="OpenStreetMap")

    for index, route in enumerate(routes):
        color = COLORS[index % len(COLORS)]
        label = (
            f"{route_label(scenario, index)} : {route_km(matrix, route):.1f} km, "
            f"{route_load(scenario, route)}/{scenario.capacity} palettes"
        )
        folium.PolyLine(
            [points[i] for i in [0, *route, 0]], color=color, weight=3, tooltip=label
        ).add_to(chart)
        for rank, node in enumerate(route, start=1):
            customer = scenario.customers[node - 1]
            badge = (
                f'<div style="background:{color};color:#191919;border:2px solid #fff;'
                "border-radius:50%;width:22px;height:22px;line-height:18px;"
                f'text-align:center;font:700 11px sans-serif">{rank}</div>'
            )
            folium.Marker(
                customer.position,
                icon=folium.DivIcon(html=badge, icon_size=(22, 22), icon_anchor=(11, 11)),
                tooltip=(
                    f"{route_label(scenario, index)}, arrêt {rank} : {customer.name} "
                    f"({customer.demand} palettes)"
                ),
            ).add_to(chart)

    folium.Marker(
        scenario.depot, tooltip=DEPOT_NAME, icon=folium.Icon(color="black", icon="home")
    ).add_to(chart)
    lats, lons = [p[0] for p in points], [p[1] for p in points]
    chart.fit_bounds([[min(lats), min(lons)], [max(lats), max(lons)]])
    return chart
