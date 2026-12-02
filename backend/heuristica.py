#heuristica.py
"""Se calcula h(n), el tiempo mínimo estimado hasta el destino a partir del nodo n.
Se calcula la distancia en línea recta entre dos coordenadas con la fórmula de haversine (semiverseno).
La velocidad máxima de los trenes es de 80 km/h.
Se toma admisible pues los trenes no puede viajar a velocidades superiores a 80km/h y no pueden recorre distancias inferiores a las estimadas."""

import math
from backend.datos import datos_actuales
RADIO_TIERRA = 6371.0 # Radio medio de la Tierra en kilómetros

datos = datos_actuales()
estaciones_id = datos.estaciones
parametros = datos.parametros


def distancia(lat1, lon1, lat2, lon2):
    rad_lat1 = lat1 * math.pi / 180.0 # Paso de latitud a radianes
    rad_lon1 = lon1 * math.pi / 180.0 # Paso de longitud a radianes
    rad_lat2 = lat2 * math.pi / 180.0 # Paso de latitud a radianes
    rad_lon2 = lon2 * math.pi / 180.0 # Paso de longitud a radianes

    dLat = rad_lat2 - rad_lat1
    dLon = rad_lon2 - rad_lon1
    # Fórmula de haversine (semiverseno)
    a = (math.sin(dLat/2)**2) + math.cos(rad_lat1) * math.cos(rad_lat2)*(math.sin(dLon/2)**2)
    c = 2*math.atan2(math.sqrt(a), math.sqrt(1-a))
    d = RADIO_TIERRA * c # Distancia en kilómetros
    return d

# Transbordos (Tiempo mín de un transbordo)
transbordos = []
for transbordo in datos.transbordos.values():
    transbordos.append(transbordo["tiempo_andando_min"])
transbordo_minimo = min(transbordos)

# Calculo de h(n)

def h(nodo, destino):  # Nodo tienen la forma [id, linea](Linea para analizar si se requiere de transbordo). Destino tiene la forma [id]
    nodo_estacion = estaciones_id[nodo[0]] # Se obtiene la estación del nodo (se escribe como nodo_estacion para no sobreescribir la variable nodo)
    lat1 = nodo_estacion["lat"]
    lon1 = nodo_estacion["lon"] 
    destino_estacion = estaciones_id[destino]
    lat2 = destino_estacion["lat"]
    lon2 = destino_estacion["lon"]

    tiempo_minimo = ((distancia(lat1, lon1, lat2, lon2) / parametros["velocidad_max_kmh"]) * 60) # km/km/h = h, h * 60 = min
    if nodo[1] not in estaciones_id[destino]["lineas"]:
        tiempo_minimo += transbordo_minimo
    return tiempo_minimo

if __name__ == "__main__":
    objetivo = "exposicion"
    for estacion in sorted(estaciones_id):
        for linea in sorted(estaciones_id[estacion]["lineas"]):
            nodo = (estacion, linea)
            tiempo_minimo = h(nodo, objetivo)
            print(f"h({estacion:<25}, {linea}) = {tiempo_minimo} min")