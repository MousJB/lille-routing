# Lille Delivery Routing : tournées de livraison dans la métropole lilloise

**Français** | [English](README.en.md) | [日本語](README.ja.md)

**Distance parcourue réduite de 53 % (médiane) face à des tournées faites dans l'ordre des
commandes**, et de 22 % face à la règle « client le plus proche d'abord », sur 30 journées de
livraison (1 dépôt, 20 clients, 3 camions).

![Application](docs/capture.png)

## Le problème

Trois camions partent d'un dépôt à Lesquin et livrent 20 clients de la métropole, chacun avec un
nombre de palettes. Chaque client est livré une fois, aucun camion ne dépasse sa capacité.
Quelles tournées minimisent les kilomètres ?

## Le modèle en 5 lignes

```
min  Σᵢⱼ dᵢⱼ·xᵢⱼ                              distance totale
s.c. Σᵢ xᵢⱼ = Σᵢ xⱼᵢ = 1        ∀ client j    chaque client visité une fois
     Σⱼ x₀ⱼ ≤ K                               au plus K camions
     xᵢⱼ = 1 ⇒ uⱼ ≥ uᵢ + qⱼ ,  qⱼ ≤ uⱼ ≤ Q     capacité, et pas de boucle hors dépôt
     xᵢⱼ ∈ {0,1}
```

Deux résolutions : **OR-Tools routing** (rapide, utilisée par l'application) et un **modèle exact
CP-SAT** qui sert à contrôler la qualité de la première.

## Résultats sur 30 journées

| Méthode | Distance moyenne |
|---|---|
| Ordre d'arrivée des commandes | 279,9 km |
| Client le plus proche d'abord | 170,2 km |
| **OR-Tools** | **131,2 km** |

| Réduction obtenue | Médiane | Min | Max |
|---|---|---|---|
| vs ordre d'arrivée | 52,8 % | 42,6 % | 61,8 % |
| vs client le plus proche | 22,4 % | 14,1 % | 31,2 % |

**Qualité de la solution :** le modèle exact prouve l'optimum sur les 30 journées. L'heuristique
(5 s de calcul) l'atteint 28 fois sur 30, et reste à 1,4 % au pire.

Journée affichée par défaut : **131,4 km au lieu de 298,3 km**.

## Lancer le projet

```bash
python -m venv .venv
.venv\Scripts\activate       # Linux/macOS : source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
pytest                       # tests
python scripts/benchmark.py  # reproduit les tableaux (environ 5 à 15 min)
```

Notebook commenté : [notebooks/analyse.ipynb](notebooks/analyse.ipynb).
Les fonds de carte (OpenStreetMap) demandent une connexion internet.

## Données

- Positions : centres des communes de la Métropole Européenne de Lille, via
  [geo.api.gouv.fr](https://geo.api.gouv.fr) (Licence Ouverte). `scripts/download_data.py` les rafraîchit.
- Clients : 20 communes tirées au sort, les plus peuplées ayant plus de chances.
- Demandes : de 1 à 9 palettes, tirées au sort (graine fixée).
- Capacité : réglée pour remplir la flotte à environ 85 %.
- Dépôt : position approchée de la zone logistique (CRT) de Lesquin.

## Transposition industrielle

| Secteur | Même modèle pour |
|---|---|
| Automobile | tournées internes d'approvisionnement des postes (« petit train ») |
| Agroalimentaire | livraison des magasins ou collecte chez les producteurs |
| Ferroviaire | tournées d'équipes de maintenance entre sites (avec horaires à ajouter) |

## Limites

- Distances à vol d'oiseau : les kilomètres routiers réels sont plus longs.
- Pas de fenêtres horaires, de trafic, ni de durée maximale de conduite.
- Le modèle exact ne passerait pas à l'échelle de centaines de clients ; l'heuristique, oui.

## Structure

```
routing/     données, références naïves, solveurs, vérification, carte
app.py       application Streamlit
scripts/     données et banc d'essai
notebooks/   analyse pas à pas
tests/       tests (dont comparaison à une recherche exhaustive)
docs/        capture et résultats détaillés (CSV)
```
