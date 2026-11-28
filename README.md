
# Madrid Route Planner

A Python-based route planning application that uses graph algorithms to calculate and compare routes across Madrid's road network using OpenStreetMap data.

Developed as an academic project for the Discrete Mathematics course at Universidad Pontificia Comillas (ICAI).

## Features

- Calculates routes based on shortest distance, estimated travel time and intersection penalties.
- Processes Madrid street addresses and converts them into geographical coordinates.
- Generates navigation instructions and visualizes routes on a map.
- Represents the road network as a directed weighted graph.

## Algorithms

- **Dijkstra:** Custom implementation using a priority queue to calculate shortest paths with different edge weights.
- **Prim:** Implementation of the minimum spanning tree algorithm.
- **Kruskal:** Implementation of the minimum spanning tree algorithm using sorted edges.

Dijkstra is used for route planning, while Prim and Kruskal are implemented and tested separately.

## Technologies

- **Language:** Python
- **Libraries:** NetworkX, OSMnx, pandas, Matplotlib
- **Concepts:** Graph theory, shortest paths, optimization

## Project Files

| File | Description |
|------|-------------|
| `grafo_pesado.py` | Dijkstra, Prim and Kruskal implementations |
| `gps.py` | Route calculation and navigation |
| `callejero.py` | Street directory and road network processing |
| `test_grafo.py` | Algorithm tests |
| `pantilla_Parte3.ipynb` | Academic notebook |

## Running the Project

Install the dependencies:

```bash
pip install -r requirements_gps.txt
pip install pandas
```

The application requires `direcciones.csv` and `madrid.graphml`. The road network can be downloaded through OSMnx if necessary.

Run:

```bash
python gps.py
```

## Authors

- Irene Iglesias Aramburu
- Macarena Gelado Martín
