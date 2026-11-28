import osmnx as ox
import networkx as nx
import pandas as pd
import re
from callejero import * 
from grafo_pesado import *
from typing import Tuple
import matplotlib.pyplot as plt 

velocidades = {
        "living_street" : 20, 
        "residential": 30,
        "primary_link": 40,
        "unclassified": 40,
        "secondary_link": 40,
        "trunk_link": 40,
        "trunk": 50,
        "primary": 50,
        "secondary": 50,
        "tertiary": 50,
        "tertiary_link": 50,
        "busway": 50,
        "motorway_link": 70,
        "motorway": 100,
        "other": 50
    }


def peso_distancia(G, u, v):
    return G[u][v]["length"]

def peso_tiempo(G, u, v):
    longitud_calle = G[u][v]["length"]
    velocidad = G[u][v].get("maxspeed")

    if velocidad is not None:
        if isinstance(velocidad, list):
            velocidad = velocidad[0]
        # Primero limpio y compruebo si queda algo
        vel_str = re.sub(r"\D", "", str(velocidad))
        if vel_str == "":
            velocidad = None
        else:
            velocidad = float(vel_str)

    if velocidad is None:
        tipo_calle = G[u][v]["highway"]
        if isinstance(tipo_calle, list):
            tipo_calle = tipo_calle[0]
        if tipo_calle in velocidades:
            velocidad = float(velocidades[tipo_calle])
        else:
            velocidad = 50
    velocidad = float(velocidad)
    velocidad_m_s = velocidad * 1000 / 3600
    # tiempo = distancia / velocidad
    return longitud_calle / velocidad_m_s


def peso_semaforos(G,u,v):
    tiempo_base = peso_tiempo(G, u, v)
    num_cruces = G.out_degree(u) + G.in_degree(v)

    if num_cruces > 2:
        return tiempo_base + (0.8*30)
    
    return tiempo_base

def obtener_nombre_calle(G, u, v):
    arista = G[u][v]
    try:
        nombre = arista["name"]
    except KeyError:
        nombre = None

    if isinstance(nombre, list):
        nombre = nombre[0]

     
    if nombre is None:
        return "Desconocido"
    
    return nombre

def tipo_giro(G,u,v,w, tolerancia = 1e-9):
    """
    Función que detecta, si el giro de calle se está haciendo hacia la derecha o hacia la izquierda
    
    :param G: Description
    :param u: Description
    :param v: Description
    :param w: Description
    """

    x_u, x_v, x_w = G.nodes[u]["x"], G.nodes[v]["x"], G.nodes[w]["x"]
    y_u, y_v, y_w = G.nodes[u]["y"], G.nodes[v]["y"], G.nodes[w]["y"]

    ax, ay = x_v - x_u, y_v - y_u
    bx, by = x_w - x_v, y_w - y_v

    cruce = ax*by - ay*bx
    if cruce > tolerancia:
        return "izquierda"
    elif cruce < -tolerancia:
        return "derecha"
    else:
        return "recto"

    

def generar_instrucciones(G, camino):

    instrucciones = []

    calle_actual = obtener_nombre_calle(G, camino[0], camino[1])
    distancia_acumulada = 0 
    
    for i in range(len(camino) -1):
        u = camino[i]
        v = camino[i+1]

        nombre_calle = obtener_nombre_calle(G, u, v)
        distancia = G[u][v]["length"]

        if nombre_calle == calle_actual:
            distancia_acumulada += distancia

        else: 
            giro = tipo_giro(G, camino[i-1], u, v)
            indicacion = f'Sigue {distancia_acumulada} metros por {calle_actual}'
            instrucciones.append(indicacion)

            if giro == "recto":
                instrucciones.append(f'Continua recto hacia {calle_actual}')
            else:
                instrucciones.append(f'Gira a la {giro} por {nombre_calle}')
            calle_actual = nombre_calle
            distancia_acumulada = distancia

    instrucciones.append(f"Sigue {distancia_acumulada:.0f} metros por {calle_actual}.")
    instrucciones.append("Has llegado a tu destino.")

    return instrucciones

def pedir_direcciones():
    print("Si quiere terminar el programa pulse enter")
    origen_pedido = False
    destino_pedido = False
    while not origen_pedido:
        try:
            origen = input("Introduzca su ubicación de origen (Calle de Alberto Aguilera, 25): ").upper()
            if origen == "":
                return [(None, None),(None,None),True]
            if not origen_pedido:
                latitud_origen, longitud_origen = busca_direccion(origen, df_direcciones)
                origen_pedido = True
        except ValueError:
            print("Introduzca la dirección como lo indica el ejemplo")
        except AdressNotFoundError:
            print("La dirección no ha sido encontrada")

    while not destino_pedido:
        try:
            destino = input("Introduzca su ubicación de destino (Calle de Alberto Aguilera, 23): ").upper()
            if destino == "":
                return [(None, None),(None,None),True]
            if not destino_pedido:
                latitud_destino, longitud_destino = busca_direccion(destino, df_direcciones)
                destino_pedido = True
        except ValueError:
            print("Introduzca la dirección como lo indica el ejemplo")
        except AdressNotFoundError:
            print("La dirección no ha sido encontrada")

    return [(latitud_origen , longitud_origen),( latitud_destino, longitud_destino), False]

        
        
if __name__ == "__main__":

    df = carga_callejero()
    df_direcciones = carga_definitva(df)
    G_mad = carga_grafo()
    G = procesa_grafo(G_mad)
    terminado = False
    while not terminado:
        coordenadas_origen, coordenada_destino, terminado = pedir_direcciones()
        if not terminado:
            node_origen = ox.distance.nearest_nodes(G,coordenadas_origen[1], coordenadas_origen[0])
            node_destino = ox.distance.nearest_nodes(G, coordenada_destino[1], coordenada_destino[0])
            camino_elegido = False
            while not camino_elegido:
                tipo_camino = input("¿Que tipo de ruta quieres? (Menos distancia, Menos tiempo, Menos semáforos, Enter para salir): ")
                if tipo_camino == "menos distancia" or tipo_camino == "menos tiempo" or tipo_camino == "menos semáforos" or tipo_camino == "menos semaforos":
                    if tipo_camino.lower() == "menos distancia":
                        camino = camino_minimo(G,peso_distancia,node_origen, node_destino)

                    elif tipo_camino.lower() == "menos tiempo":
                        camino = camino_minimo(G, peso_tiempo, node_origen, node_destino)

                    elif tipo_camino.lower() == "menos semáforos" or tipo_camino.lower() == "menos semaforos":
                        camino = camino_minimo(G, peso_semaforos,node_origen, node_destino)
                    camino_elegido = True
                    instrucciones = generar_instrucciones(G, camino)
                    for instruccion in instrucciones:
                        print(instruccion)
                    fig, ax = ox.plot_graph(G_mad, node_size=0, edge_color="gray", show=False, edge_linewidth=0.5) #Dibuja las calles y nos devuelve ax para seguir pintando
                    ox.plot_graph_route(G_mad, camino, route_color='b', route_linewidth=3, node_size=0, ax = ax)

                elif tipo_camino == "":
                    terminado = True
                else:
                    print("Introduzca uno de los tres caminos pedidos")
                

            