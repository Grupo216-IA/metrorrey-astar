
import heapq

def genera_ciclo(padres, estado, vecino):

    while True:

        nodo = (estado[0], estado[1])

        if nodo == vecino:
            return True

        if estado not in padres:
            return False

        estado = padres[estado]


def reconstruir_camino(padres, mejor_g, nodo_final):
    """
    Reconstruye el camino desde el origen hasta el destino
    y devuelve los nodos con sus costes acumulados.

    Devuelve:
        Camino ordenado con los costes acumulados.
    """

    # Recorrer los padres desde el destino hasta el origen.
    lista_nodos = [nodo_final]
    while nodo_final in padres:
        nodo_final = padres[nodo_final]
        lista_nodos.append(nodo_final)

    lista_nodos.reverse()

    # Incorporar los costes acumulados de cada nodo.
    nodos_costes = []
    for nodo in lista_nodos:
            id_estacion_linea = (nodo[0], nodo[1])
            nodos_coste = nodo[2]
            nodos_costes.append((id_estacion_linea, nodos_coste))

    return nodos_costes


def astar(grafo, origen, destino, h, coste):
    
    # Inicialización de estructuras

    abiertos = []
    cerrados = set()
    mejor_g = {}
    padres = {}
    traza = []
    nodo_final = None
    tiempo_maximo = 1440

    # Inicializar los nodos correspondientes a todas
    # las líneas disponibles en el origen.
    for nodo in grafo:
        if nodo[0] == origen:
            estado = (nodo[0], nodo[1], 0.0)
            mejor_g[estado] = 0
            h_nodo = h(nodo, destino)
            f_nodo = mejor_g[estado] + h_nodo
            heapq.heappush(abiertos, (f_nodo, mejor_g[estado], estado))

    # Bucle principal de búsqueda

    while abiertos:

        # Extraer el nodo con menor f.
        f_nodo, g_nodo, estado = heapq.heappop(abiertos)

        nodo = (estado[0], estado[1])
        tiempo_real = estado[2]

        # Descartar entradas obsoletas.
        if g_nodo > mejor_g[estado]:
            continue

        if estado in cerrados:
            continue

        cerrados.add(estado)

        # Traza de ejecución

        # Registrar el estado de la búsqueda antes de explorar los vecinos.
        traza.append({
            "paso": len(traza) + 1,
            "nodo": {"id": nodo[0], "linea": nodo[1]},
            "g": g_nodo,
            "tiempo_real": tiempo_real,
            "h": h(nodo, destino),
            "f": f_nodo,
            "abiertos": len(abiertos),
            "cerrados": len(cerrados)
        })

        if nodo[0] == destino:
            nodo_final = estado
            break

        # Exploración de vecinos

        for vecino, coste_base in grafo[nodo]:

            if genera_ciclo(padres, estado, vecino):
                continue

            incremento = coste(nodo, vecino, coste_base, g_nodo, tiempo_real)

            if incremento is None:
                continue

            coste_arista, tiempo_arista = incremento

            g = g_nodo + coste_arista
            tiempo = tiempo_real + tiempo_arista

            if tiempo > tiempo_maximo:
                continue

            estado_vecino = (vecino[0], vecino[1], tiempo)

            if g < mejor_g.get(estado_vecino, float("inf")):

                mejor_g[estado_vecino] = g
                padres[estado_vecino] = estado

                h_vecino = h(vecino, destino)
                f_vecino = mejor_g[estado_vecino] + h_vecino

                heapq.heappush(abiertos, (f_vecino, mejor_g[estado_vecino], estado_vecino))

    # Gestionar la ausencia de ruta

    if nodo_final is None:
        raise ValueError("No existe una ruta entre las estaciones")

    # Devolución del resultado
    
    return {
        "camino": reconstruir_camino(padres, mejor_g, nodo_final),
        "coste_total": nodo_final[2],
        "coste_busqueda": mejor_g[nodo_final],
        "nodos_expandidos": len(cerrados),
        "traza": traza
    }
