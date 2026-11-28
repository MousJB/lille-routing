"""Mesure le gain sur 30 journées de livraison différentes.

Usage : python scripts/benchmark.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from routing.baseline import arrival_order_routes, nearest_neighbour_routes  # noqa: E402
from routing.data import build_scenario, load_communes  # noqa: E402
from routing.exact import solve_exact  # noqa: E402
from routing.metrics import check_routes, distance_matrix, total_km  # noqa: E402
from routing.solver import solve  # noqa: E402


def main() -> None:
    communes = load_communes(ROOT / "data" / "communes_mel.csv")
    rows = []
    for seed in range(30):
        scenario = build_scenario(communes, seed)
        matrix = distance_matrix(scenario)
        routes = {
            "naive": arrival_order_routes(scenario),
            "proche": nearest_neighbour_routes(scenario),
            "optimise": solve(scenario, time_limit=5),
        }
        for r in routes.values():
            check_routes(scenario, r)
        row = {"seed": seed}
        for name, r in routes.items():
            row[f"{name}_km"] = round(total_km(matrix, r), 2)
            row[f"{name}_tours"] = len(r)
        best, bound, proven = solve_exact(scenario, routes["optimise"], time_limit=30)
        row.update(exact_km=round(best, 2), borne_km=round(bound, 2), prouve=proven)
        row["ecart_optimum_pct"] = round(100 * (row["optimise_km"] - best) / best, 2)
        for name in ("naive", "proche"):
            row[f"gain_vs_{name}"] = round(
                100 * (row[f"{name}_km"] - row["optimise_km"]) / row[f"{name}_km"], 1
            )
        rows.append(row)
        print(row, flush=True)

    frame = pd.DataFrame(rows)
    frame.to_csv(ROOT / "docs" / "benchmark.csv", index=False)
    print(frame.drop(columns="seed").median(numeric_only=True).to_string())
    for column in ("gain_vs_naive", "gain_vs_proche"):
        print(column, "min", frame[column].min(), "max", frame[column].max())
    print("optimum prouvé :", int(frame["prouve"].sum()), "/", len(frame))
    at_optimum = frame["prouve"] & (frame["ecart_optimum_pct"].abs() < 0.05)
    print("heuristique à l'optimum prouvé :", int(at_optimum.sum()))
    print("écart max à la meilleure solution exacte (%) :", frame["ecart_optimum_pct"].max())


if __name__ == "__main__":
    main()
