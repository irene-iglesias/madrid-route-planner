"""
callejero.py

Matemática Discreta - IMAT
ICAI, Universidad Pontificia Comillas

Grupo: GPxxx
Integrantes:
    - XX
    - XX

Descripción:
Librería con herramientas y clases auxiliares necesarias para la representación de un callejero en un grafo.

Complétese esta descripción según las funcionalidades agregadas por el grupo.
"""

import osmnx as ox
import networkx as nx
import pandas as pd
import re

from typing import Tuple

STREET_FILE_NAME="direcciones.csv"

PLACE_NAME = "Madrid, Spain"
MAP_FILE_NAME="madrid.graphml"

MAX_SPEEDS={'living_street': '20',
 'residential': '30',
 'primary_link': '40',
 'unclassified': '40',
 'secondary_link': '40',
 'trunk_link': '40',
 'secondary': '50',
 'tertiary': '50',
 'primary': '50',
 'trunk': '50',
 'tertiary_link':'50',
 'busway': '50',
 'motorway_link': '70',
 'motorway': '100'}


class ServiceNotAvailableError(Exception):
    "Excepción que indica que la navegación no está disponible en este momento"
    pass


class AdressNotFoundError(Exception):
    "Excepción que indica que una dirección buscada no existe en la base de datos"
    pass


############## Parte 2 ##############


def carga_callejero() -> pd.DataFrame:
    """ Función que carga el callejero de Madrid, lo procesa y devuelve
    un DataFrame con los datos procesados
    
    Args: None
    Returns:
        DataFrame: dataframe con los datos del callejero procesados.
    Raises:
        FileNotFoundError si el fichero csv con las direcciones no existe
    """
    columnas = ["VIA_CLASE", "VIA_PAR", "VIA_NOMBRE", "NUMERO", "LATITUD", "LONGITUD"]
    try:
        df_callejero = pd.read_csv("direcciones.csv", usecols= columnas, encoding="latin1", sep = ";")
    except FileNotFoundError:
        raise FileNotFoundError("El fichero buscado existe")
    
    return df_callejero


def cadena_to_float(cadena):
    cadena, direccion = cadena.split(" ")
    pattern = r"^(\d+)°(\d+)'\s*(\d+(?:\.\d+)?)''$"
    match = re.match(pattern, cadena)
    grados = match.group(1)
    minutos = match.group(2)
    segundos = match.group(3)
    try:
        latitud_longitud = int(grados)
        latitud_longitud += int(minutos)/60
        latitud_longitud += float(segundos)/(60**2)

        if direccion == "N" or direccion == "E":
            return latitud_longitud
        elif direccion == "S" or direccion == "W":
            return -latitud_longitud

    except ValueError:
        raise ValueError("La latitud y la longitud deben ser valores númericos")





def posibles_nombres(prep: str, nombre_via: str):
    """
    Genera posibles valores para VIA_NOMBRE según cómo pueda
    estar guardado en el callejero.
    """
    candidatos = []

    candidatos.append(nombre_via.strip())

    if prep:
        prep = prep.strip()

        candidatos.append(f'{prep} {nombre_via}')

        partes = prep.split()
        if len(partes) == 2 and partes[0] in ("DE", "A"):
            articulo = partes[1]
            candidatos.append(f"{articulo} {nombre_via}".strip())

    # Lo devolvemos todo en mayúsculas para comparar en upper()
    return candidatos


def busca_direccion(direccion: str, callejero: pd.DataFrame) -> Tuple[float, float]:
    """ Función que busca una dirección, dada en el formato
        calle, numero
        en el DataFrame callejero de Madrid y devuelve el par (latitud, longitud) en grados de la
        hubicación geográfica de dicha dirección
        
        Args:
            direccion (str): Nombre completo de la calle con número, en formato "Calle, num"
            callejero (DataFrame): DataFrame con la información de las calles
        Returns:
            Tuple[float,float]: Par de float (latitud,longitud) de la dirección buscada, expresados en grados
        Raises:
            AdressNotFoundError: Si la dirección no existe en la base de datos
        Example:
            busca_direccion("Calle de Alberto Aguilera, 23", data)=(40.42998055555555,3.7112583333333333)
            busca_direccion("Calle de Alberto Aguilera, 25", data)=(40.43013055555555,3.7126916666666667)
    """
    pattern = r"^([A-ZÁÉÍÓÚ]+)(?:\s(DE LAS|DE LA|DE LOS|A LA|DEL|DE|AL))?\s([A-ZÁÉÍÓÚ]+(?:\s[A-ZÁÉÍÓÚ]+)*)$"
    if "," not in direccion:
        raise ValueError("La dirección debe tener el formato 'Calle, número'.")

    calle, numero = direccion.split(",", 1)
    calle = calle.strip().upper()
    numero = numero.strip()

    # Parsear "CALLE DE LA MASO", "AVENIDA ILUSTRACION", etc.
    match = re.match(pattern , calle)
    if not match:
        raise ValueError("Formato de nombre de calle no reconocido.")

    tipo_via = match.group(1)       # CALLE / AVENIDA / PASEO...
    prep = match.group(2)           # DE LA / DEL / ...
    nombre_via = match.group(3)     # MASO / ILUSTRACION / ...

    candidatos_nombre = posibles_nombres(prep, nombre_via)

    # Filtro: misma VIA_CLASE, VIA_NOMBRE dentro de los candidatos y número
    encontrado = False
    for candidato in candidatos_nombre:
        filtro = (
            (callejero["VIA_CLASE"].str.upper() == tipo_via.upper()) &
            (callejero["VIA_NOMBRE"].str.upper() == candidato) &
            (callejero["NUMERO"] == int(numero))
        )

        filas = callejero.loc[filtro]
        if not filas.empty:
            fila = filas.iloc[0]
            encontrado = True

    if not encontrado:
        # No hemos encontrado nada que cuadre
        raise AdressNotFoundError

    
    latitud = float(fila["LATITUD"])
    longitud = float(fila["LONGITUD"])
    return latitud, longitud


def carga_definitva(callejero:pd.DataFrame): 
    callejero["LATITUD"] = callejero["LATITUD"].apply(cadena_to_float)
    callejero["LONGITUD"] = callejero["LONGITUD"].apply(cadena_to_float)
    return callejero


############## Parte 4 ##############


def carga_grafo() -> nx.MultiDiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args: None
    Returns:
        nx.MultiDiGraph: Quiver de las calles de Madrid.
    Raises:
        ServiceNotAvailableError: Si no es posible recuperar el grafo de OpenStreetMap.
    """
    nombre_fichero = "madrid.graphml"

    try:
        G = ox.load_graphml(nombre_fichero)

    except FileNotFoundError:
        try:
            G = ox.graph_from_place("Madrid, Spain", network_type="drive")
            ox.save_graphml(G, nombre_fichero)

        except Exception as exc:
            raise ServiceNotAvailableError(
                "No ha sido posible recuperar el grafo desde OpenStreetMap."
            ) from exc

    return G


def procesa_grafo(multidigrafo:nx.MultiDiGraph) -> nx.DiGraph:
    """ Función que recupera el quiver de calles de Madrid de OpenStreetMap.
    Args:
        multidigrafo: multidigrafo de las calles de Madrid obtenido de OpenStreetMap.
    Returns:
        nx.DiGraph: Grafo dirigido y sin bucles asociado al multidigrafo dado.
    Raises: None
    """
    G = ox.convert.to_digraph(multidigrafo)
    bucles = list(nx.selfloop_edges(G))
    G.remove_edges_from(bucles)

    return G 

