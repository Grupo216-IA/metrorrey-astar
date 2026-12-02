# Carga de los datos de la red (los cuatro JSON de data/).
# Se leen una sola vez, la primera vez que alguien pide algo.
# Si los datos están mal (estación que no existe, línea cortada, transbordo mal) -> ValueError
# Si se pide una estación, línea o transbordo que no existe -> KeyError

import copy
import json
from pathlib import Path

# data/ está en la raíz del proyecto, al lado de backend/
CARPETA_DATOS = Path(__file__).resolve().parent.parent / "data"

FICHEROS = ["estaciones.json", "tramos.json", "lineas.json", "parametros.json"]


class Datos:
    # Aquí se guarda todo lo leído de los JSON una vez comprobado
    def __init__(self, estaciones, orden, tramos, lineas, transbordos, parametros):
        self.estaciones = estaciones      # id -> estación (con la lista de sus líneas añadida)
        self.orden = orden                # línea -> ids de sus estaciones en orden
        self.tramos = tramos              # lista de tramos tal cual viene en tramos.json
        self.lineas = lineas              # id de línea -> datos de lineas.json
        self.transbordos = transbordos    # id de estación -> su transbordo
        self.parametros = parametros


def leer(carpeta=None):
    # Si no nos pasan carpeta usamos data/ (los tests le pasan otra)
    if carpeta is None:
        carpeta = CARPETA_DATOS
    carpeta = Path(carpeta)

    # Leemos los 4 ficheros y los guardamos con su nombre como clave
    json_leidos = {}
    for nombre in FICHEROS:
        with open(carpeta / nombre, encoding="utf-8") as f:  # utf-8 por las tildes
            json_leidos[nombre] = json.load(f)

    # Estaciones por id para poder buscarlas directamente
    estaciones = {}
    for estacion in json_leidos["estaciones.json"]["estaciones"]:
        estaciones[estacion["id"]] = estacion

    # Comprobamos que las estaciones de cada tramo existen y separamos los tramos por línea
    tramos = json_leidos["tramos.json"]["tramos"]
    tramos_por_linea = {}
    for tramo in tramos:
        if tramo["origen"] not in estaciones:
            raise ValueError(f"tramos.json: la estación {tramo['origen']} no existe")
        if tramo["destino"] not in estaciones:
            raise ValueError(f"tramos.json: la estación {tramo['destino']} no existe")
        tramos_por_linea.setdefault(tramo["linea"], []).append(tramo)

    # Cada línea tiene que ir seguida: donde acaba un tramo empieza el siguiente.
    # De paso guardamos las estaciones de cada línea en orden
    orden = {}
    for linea, tramos_linea in tramos_por_linea.items():
        ids = [tramos_linea[0]["origen"]]
        for tramo in tramos_linea:
            if tramo["origen"] != ids[-1]:
                raise ValueError(f"tramos.json: la {linea} se corta después de {ids[-1]}")
            ids.append(tramo["destino"])
        orden[linea] = ids

    # Líneas que pasan por cada estación. Se ordenan porque luego se comparan con las del transbordo
    for id_estacion, estacion in estaciones.items():
        lineas_estacion = []
        for linea in orden:
            if id_estacion in orden[linea]:
                lineas_estacion.append(linea)
        estacion["lineas"] = sorted(lineas_estacion)

    # Un transbordo tiene que tener justo las líneas que pasan por su estación
    transbordos = {}
    for transbordo in json_leidos["tramos.json"]["transbordos"]:
        id_estacion = transbordo["estacion"]
        if sorted(transbordo["lineas"]) != estaciones[id_estacion]["lineas"]:
            raise ValueError(f"tramos.json: el transbordo de {id_estacion} no tiene las líneas de la estación")
        transbordos[id_estacion] = transbordo

    # Líneas por id (de aquí salen las frecuencias para la espera)
    lineas = {}
    for linea in json_leidos["lineas.json"]["lineas"]:
        lineas[linea["id"]] = linea

    return Datos(estaciones, orden, tramos, lineas, transbordos, json_leidos["parametros.json"])


# Datos que se están usando (se cargan solo una vez)
_actuales = None


def cargar(carpeta=None):
    # Si leer() falla salta el error antes de asignar, así que se quedan los datos que había
    global _actuales
    _actuales = leer(carpeta)
    return _actuales


def datos_actuales():
    # Si todavía no se ha cargado nada cargamos data/
    if _actuales is None:
        cargar()
    return _actuales

