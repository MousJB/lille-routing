# Lille Delivery Routing: delivery rounds in the Lille metropolitan area

[Français](README.md) | **English** | [日本語](README.ja.md)

**Distance driven cut by 53% (median) compared with rounds built in order of arrival of the
orders**, and by 22% compared with the "nearest customer first" rule, over 30 delivery days
(1 depot, 20 customers, 3 trucks).

![Application (user interface in French)](docs/capture.png)

## The problem

Three trucks leave a depot in Lesquin and deliver 20 customers in the metropolitan area, each
with a number of pallets. Every customer is served once and no truck exceeds its capacity.
Which rounds minimize the distance driven?

## The model in 5 lines

```
min  Σᵢⱼ dᵢⱼ·xᵢⱼ                              total distance
s.t. Σᵢ xᵢⱼ = Σᵢ xⱼᵢ = 1        ∀ customer j  each customer visited once
     Σⱼ x₀ⱼ ≤ K                               at most K trucks
     xᵢⱼ = 1 ⇒ uⱼ ≥ uᵢ + qⱼ ,  qⱼ ≤ uⱼ ≤ Q     capacity, and no loop away from the depot
     xᵢⱼ ∈ {0,1}
```

Two solvers: **OR-Tools routing** (fast, used by the application) and an **exact CP-SAT model**
used to check the quality of the first one.

## Results over 30 days

| Method | Mean distance |
|---|---|
| Order of arrival | 279.9 km |
| Nearest customer first | 170.2 km |
| **OR-Tools** | **131.2 km** |

| Reduction obtained | Median | Min | Max |
|---|---|---|---|
| vs order of arrival | 52.8% | 42.6% | 61.8% |
| vs nearest customer | 22.4% | 14.1% | 31.2% |

**Solution quality:** the exact model proves optimality on all 30 days. The heuristic
(5 s of computation) reaches it 28 times out of 30, and is within 1.4% at worst.

Day shown by default: **131.4 km instead of 298.3 km**.

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate       # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
pytest                       # tests
python scripts/benchmark.py  # reproduces the tables (about 5 to 15 min)
```

Annotated notebook (in French): [notebooks/analyse.ipynb](notebooks/analyse.ipynb).
The application's user interface is in French. Map backgrounds (OpenStreetMap) need an internet
connection.

## Data

- Positions: centres of the municipalities of the Métropole Européenne de Lille, from
  [geo.api.gouv.fr](https://geo.api.gouv.fr) (French Open Licence). `scripts/download_data.py` refreshes them.
- Customers: 20 municipalities drawn at random, the more populated ones being more likely.
- Demands: 1 to 9 pallets, drawn at random (fixed seed).
- Capacity: set so that the fleet is about 85% full.
- Depot: approximate position of the Lesquin logistics park (CRT).

## Industrial applications

| Sector | The same model for |
|---|---|
| Automotive | internal line-feeding rounds ("milk runs") |
| Food industry | store deliveries or collection from producers |
| Rail | maintenance crew rounds between sites (time windows to be added) |

## Limitations

- Straight-line distances: actual road distances are longer.
- No time windows, traffic or maximum driving time.
- The exact model would not scale to hundreds of customers; the heuristic would.

## Layout

```
routing/     data, naive baselines, solvers, checker, map
app.py       Streamlit application
scripts/     data and benchmark
notebooks/   step-by-step analysis
tests/       tests (including a comparison with exhaustive search)
docs/        screenshot and detailed results (CSV)
```
