"""Application Streamlit : tournées optimisées autour de Lille."""
from pathlib import Path

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from routing.baseline import arrival_order_routes, nearest_neighbour_routes
from routing.data import build_scenario, load_communes
from routing.metrics import check_routes, distance_matrix, route_km, route_load, total_km
from routing.solver import solve
from routing.viz import route_label, routes_map

DATA = Path(__file__).parent / "data" / "communes_mel.csv"
REFERENCES = {
    "Ordre d'arrivée des commandes": arrival_order_routes,
    "Client le plus proche d'abord": nearest_neighbour_routes,
}

st.set_page_config(page_title="Lille Delivery Routing", layout="wide")
st.title("Tournées de livraison dans la métropole lilloise")
st.caption("VRP avec capacité (OR-Tools). Distances à vol d'oiseau.")

with st.sidebar:
    st.header("Journée de livraison")
    seed = st.number_input("Graine des commandes", 0, 999, 0)
    customers = st.slider("Clients", 8, 40, 20)
    vehicles = st.slider("Camions", 2, 6, 3)
    fill = st.slider("Remplissage de la flotte", 0.5, 0.95, 0.85, 0.05)
    reference = st.selectbox("Référence", list(REFERENCES))
    limit = st.slider("Temps de calcul (s)", 1, 30, 5)


@st.cache_data(show_spinner="Optimisation des tournées…")
def run(seed, customers, vehicles, fill, limit):
    scenario = build_scenario(load_communes(DATA), seed, customers, vehicles, fill)
    return scenario, solve(scenario, limit)


try:
    scenario, best = run(int(seed), customers, vehicles, fill, limit)
except RuntimeError as error:
    st.error(f"{error}. Baissez le remplissage de la flotte.")
    st.stop()

naive = REFERENCES[reference](scenario)
check_routes(scenario, best)
check_routes(scenario, naive)
matrix = distance_matrix(scenario)
before, after = total_km(matrix, naive), total_km(matrix, best)

columns = st.columns(4)
columns[0].metric("Distance optimisée", f"{after:.1f} km")
columns[1].metric("Distance de référence", f"{before:.1f} km")
columns[2].metric(
    "Kilomètres économisés",
    f"{before - after:.1f} km",
    f"{100 * (before - after) / before:.0f} %",
)
columns[3].metric(
    "Tournées",
    f"{len(best)}",
    f"{len(best) - len(naive)} vs référence" if len(best) != len(naive) else None,
    delta_color="inverse",
)

left, right = st.columns(2)
with left:
    st.subheader(f"Référence : {reference.lower()}")
    st_folium(
        routes_map(scenario, naive), height=520, use_container_width=True,
        returned_objects=[], key="naive",
    )
with right:
    st.subheader("Tournées optimisées")
    st_folium(
        routes_map(scenario, best), height=520, use_container_width=True,
        returned_objects=[], key="best",
    )

st.subheader("Feuilles de route")
st.dataframe(
    pd.DataFrame(
        {
            "Tournée": route_label(scenario, index),
            "Arrêts": " → ".join(scenario.customers[i - 1].name for i in route),
            "Palettes": f"{route_load(scenario, route)} / {scenario.capacity}",
            "Distance (km)": round(route_km(matrix, route), 1),
        }
        for index, route in enumerate(best)
    ),
    hide_index=True,
    width="stretch",
)
