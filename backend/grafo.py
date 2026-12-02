# Grafo de la red para el A*.
# Cada nodo es una tupla (id_estacion, linea), por ejemplo ("cuauhtemoc", "L1"),
# así una estación con dos líneas tiene dos nodos.
# - Aristas de viaje: una por tramo en los dos sentidos, el coste es tiempo_min
# - Aristas de transbordo: entre los dos nodos de la estación, en los dos sentidos,
#   el coste es tiempo_andando_min

from collections import namedtuple

from .datos import leer, datos_actuales

VIAJE = "viaje"
TRANSBORDO = "transbordo"

# destino: nodo al que se llega, coste_base: minutos, tipo: VIAJE o TRANSBORDO
Arista = namedtuple("Arista", ["destino", "coste_base", "tipo"])


class Grafo:
    def __init__(self, datos):
        self.datos = datos
        self.adyacencia = {}       # nodo -> lista de aristas que salen de él
        self.nodos_estacion = {}   # id de estación -> sus nodos

        # Un nodo por cada línea que pasa por la estación
        for id_estacion, estacion in datos.estaciones.items():
            self.nodos_estacion[id_estacion] = []
            for linea in estacion["lineas"]:
                nodo = (id_estacion, linea)
                self.nodos_estacion[id_estacion].append(nodo)
                self.adyacencia[nodo] = []

        # Aristas de viaje, ida y vuelta
        for tramo in datos.tramos:
            nodo_a = (tramo["origen"], tramo["linea"])
            nodo_b = (tramo["destino"], tramo["linea"])
            tiempo = float(tramo["tiempo_min"])
            self.adyacencia[nodo_a].append(Arista(nodo_b, tiempo, VIAJE))
            self.adyacencia[nodo_b].append(Arista(nodo_a, tiempo, VIAJE))

        # Aristas de transbordo (lo que se tarda andando de una línea a la otra)
        for id_estacion, transbordo in datos.transbordos.items():
            nodo_a = (id_estacion, transbordo["lineas"][0])
            nodo_b = (id_estacion, transbordo["lineas"][1])
            tiempo = float(transbordo["tiempo_andando_min"])
            self.adyacencia[nodo_a].append(Arista(nodo_b, tiempo, TRANSBORDO))
            self.adyacencia[nodo_b].append(Arista(nodo_a, tiempo, TRANSBORDO))

    def nodos(self):
        return list(self.adyacencia)

    def nodos_de(self, id_estacion):
        # Si la estación no existe da KeyError
        return self.nodos_estacion[id_estacion]

    def vecinos(self, nodo):
        # Si el nodo no existe da KeyError
        return self.adyacencia[nodo]


# Grafo que se está usando (se construye solo una vez)
_actual = None


def cargar_grafo(carpeta=None):
    # Con carpeta (para los tests) se hace un grafo nuevo con esos datos.
    # Sin carpeta se usa el de data/, que solo se construye la primera vez
    global _actual
    if carpeta is not None:
        return Grafo(leer(carpeta))
    if _actual is None:
        _actual = Grafo(datos_actuales())
    return _actual