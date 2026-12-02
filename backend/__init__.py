from datetime import datetime

from .astar import astar
from .heuristica import h, estaciones_id
from .grafo import cargar_grafo, TRANSBORDO
from .opciones import validar_opciones

class EstacionDesconocidaError(ValueError):
    pass


# Dependiendo la hora hay una frecuencia del tren, añadimos la mitad del tiempo del tren 
# como tiempo que espera el pasajero en subirse (ejm Tren cada 15 min, espera 7:30 min)
def _espera_media_hasta_el_tren(linea: str, hora_salida: str, tiempo_llegada: float, lineas: dict) -> float | None:
    """Devuelve la espera media de una línea según la hora de salida"""
    hora = hora_salida.split(":")
    # Sumamos lo que llevamos de viaje  con la hora de salida qeu se eligió para ver cuándo llega
    minuto_llegada = int(hora[0]) * 60 + int(hora[1]) + tiempo_llegada

    # Miramos cada cuánto pasa el tren a esa hora
    for franja in lineas[linea]["frecuencia_min"]:
        desde = franja["desde"].split(":")
        hasta = franja["hasta"].split(":")
        minuto_desde = int(desde[0]) * 60 + int(desde[1])
        minuto_hasta = int(hasta[0]) * 60 + int(hasta[1])
        if minuto_desde <= minuto_llegada < minuto_hasta:
            return float(franja["minutos"]) / 2 

    # Si no hay trenes a esa hora descartamos esta opciónn
    return None


def listar_estaciones() -> list[dict]:
    resultado = []
    for id_estacion, estacion in estaciones_id.items():
        resultado.append({
            "id": id_estacion,
            "nombre": estacion["nombre"],
            "lat": estacion["lat"],
            "lon": estacion["lon"],
            "subterranea": estacion["subterranea"],
            "lineas": sorted(estacion["lineas"])
        })

    return resultado

def buscar_ruta(origen: str, destino: str, opciones: dict | None = None) -> dict:
    # validamos si las estaciones elegidas no estan en estaciones_id
    if origen not in estaciones_id:
        raise EstacionDesconocidaError(f"Estación desconocida: {origen}")

    if destino not in estaciones_id:
        raise EstacionDesconocidaError(f"Estación desconocida: {destino}")

    opciones = validar_opciones(opciones)
    # Si no indicamos la hora ponemos de default la del ordenador
    hora_salida = opciones["hora"]
    if hora_salida is None:
        hora_salida = datetime.now().strftime("%H:%M") #funcion para la hora

    # grafo usa Arista con tres campos, A* recibe cada vecino y su coste
    red = cargar_grafo()

    if opciones["accesible"]:
        for id_estacion in (origen, destino):
            if not red.datos.estaciones[id_estacion]["ascensor"]:
                raise ValueError(f"La estación {id_estacion!r} no tiene ascensor")

    grafo_para_astar = {}
    for nodo in red.nodos():
        grafo_para_astar[nodo] = []
        for arista in red.vecinos(nodo):
            if opciones["accesible"] and arista.tipo == TRANSBORDO:
                estacion = red.datos.estaciones[nodo[0]]
                transbordo = red.datos.transbordos[nodo[0]]
                if not estacion["ascensor"] or not transbordo["accesible"]:
                    continue
            grafo_para_astar[nodo].append((arista.destino, arista.coste_base))

    penalizacion = red.datos.parametros["penalizacion_criterio_transbordos_min"]

    sin_servicio = False
    def coste_arista(nodo, vecino, coste_base, coste_acumulado, tiempo_real):
        nonlocal sin_servicio
        es_transbordo = nodo[0] == vecino[0] and nodo[1] != vecino[1]
        espera = 0.0

        if es_transbordo:
            if nodo[0] == origen and tiempo_real == 0:
                return None
            espera = _espera_media_hasta_el_tren(
                vecino[1], hora_salida, tiempo_real + coste_base, red.datos.lineas
            )
            if espera is None:
                sin_servicio = True
                return None
        elif nodo[0] == origen and tiempo_real == 0:
            espera = _espera_media_hasta_el_tren(
                vecino[1], hora_salida, tiempo_real, red.datos.lineas
            )
            if espera is None:
                sin_servicio = True
                return None
            
        # El coste de busquda es con los 115 min de cada trasbordo para evitar la opción
        coste_real = coste_base + espera
        coste_busqueda = coste_real
        if opciones["criterio"] == "transbordos" and es_transbordo:
            coste_busqueda += penalizacion
        return coste_busqueda, coste_real

    try:
        resultado = astar(grafo_para_astar, origen, destino, h, coste_arista)
    except ValueError as error:
        if sin_servicio:
            raise ValueError("No hay servicio de noche (el metro funciona de 5:00 a 23:55)") from error
        if opciones["accesible"]:
            raise ValueError("No existe una ruta accesible entre las estaciones") from error
        raise

    # convertimos el camino de A* al formato necesario (como lo pone en el ReadMe)
    camino = []
    for nodo, coste_acumulado in resultado["camino"]:
        estacion = estaciones_id[nodo[0]]
        camino.append({
            "id": nodo[0],
            "nombre": estacion["nombre"],
            "linea": nodo[1],
            "g": coste_acumulado,
        })

    transbordos = []
    nodos_camino = resultado["camino"]
    for i in range(len(nodos_camino) - 1):
        nodo_actual = nodos_camino[i][0]
        nodo_siguiente = nodos_camino[i + 1][0]
        if nodo_actual[0] == nodo_siguiente[0] and nodo_actual[1] != nodo_siguiente[1]:
            transbordos.append({
                "estacion": nodo_actual[0],
                "de": nodo_actual[1],
                "a": nodo_siguiente[1],
            })
    estaciones_recorridas = {nodo[0][0] for nodo in nodos_camino}

    return {
        # Si está mal lo que llega revisar en buscar_ruta()
        "origen": origen,
        "destino": destino,
        # se preparan con resultado de A*
        "camino": camino,
        "transbordos": transbordos,
        "num_paradas": len(estaciones_recorridas) - 1,
        # astar(grafo, origen, destino, h, coste)
        "coste_total": resultado["coste_total"],
        "nodos_expandidos": resultado["nodos_expandidos"],
        "traza": resultado["traza"],
        "unidades": "min",
    }

