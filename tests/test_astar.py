
import unittest
from backend.astar import astar


class TestAstar(unittest.TestCase):

    # PRUEBA 1: Ruta óptima con heurística
    def test_ruta_optima(self):
        grafo = {
            ("a", "L1"): [(("b", "L1"), 2), (("c", "L1"), 4)],
            ("b", "L1"): [(("d", "L1"), 3)],
            ("c", "L1"): [(("e", "L1"), 8)],
            ("d", "L1"): [(("e", "L1"), 2)],
            ("e", "L1"): []
        }

        heuristica = {"a": 6, "b": 4, "c": 8, "d": 2, "e": 0}

        resultado = astar(grafo, "a", "e",
                          lambda n, d: heuristica[n[0]],
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 7)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0),
            (("b", "L1"), 2),
            (("d", "L1"), 5),
            (("e", "L1"), 7)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 4)


    # PRUEBA 2: Actualización de costes
    def test_actualizar_coste(self):
        grafo = {
            ("a", "L1"): [(("b", "L1"), 10), (("c", "L1"), 2)],
            ("c", "L1"): [(("b", "L1"), 1)],
            ("b", "L1"): []
        }

        resultado = astar(grafo, "a", "b",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 3)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0),
            (("c", "L1"), 2),
            (("b", "L1"), 3)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 3)


    # PRUEBA 3: Comparación con h = 0 (Dijkstra)
    def test_dijkstra(self):
        grafo = {
            ("a", "L1"): [(("b", "L1"), 2), (("c", "L1"), 4)],
            ("b", "L1"): [(("d", "L1"), 3)],
            ("c", "L1"): [(("e", "L1"), 8)],
            ("d", "L1"): [(("e", "L1"), 2)],
            ("e", "L1"): []
        }

        heuristica = {"a": 6, "b": 4, "c": 8, "d": 2, "e": 0}

        resultado_astar = astar(grafo, "a", "e",
                                lambda n, d: heuristica[n[0]],
                                lambda a, b, c, g, t: (c, c))

        resultado_dijkstra = astar(grafo, "a", "e",
                                   lambda n, d: 0,
                                   lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado_astar["coste_total"], 7)
        self.assertEqual(resultado_astar["coste_total"],
                         resultado_dijkstra["coste_total"])

        self.assertEqual(resultado_astar["nodos_expandidos"], 4)
        self.assertEqual(resultado_dijkstra["nodos_expandidos"], 5)


    # PRUEBA 4: Un transbordo
    def test_un_transbordo(self):
        grafo = {
            ("a", "L1"): [(("x", "L1"), 2)],
            ("x", "L1"): [(("x", "L2"), 4)],
            ("x", "L2"): [(("y", "L2"), 3)],
            ("y", "L2"): []
        }

        resultado = astar(grafo, "a", "y",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 9)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0),
            (("x", "L1"), 2),
            (("x", "L2"), 6),
            (("y", "L2"), 9)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 4)


    # PRUEBA 5: Dos transbordos
    def test_dos_transbordos(self):
        grafo = {
            ("a", "L1"): [(("x", "L1"), 2)],
            ("x", "L1"): [(("x", "L2"), 4)],
            ("x", "L2"): [(("y", "L2"), 3)],
            ("y", "L2"): [(("y", "L3"), 2)],
            ("y", "L3"): [(("z", "L3"), 1)],
            ("z", "L3"): []
        }

        resultado = astar(grafo, "a", "z",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 12)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0),
            (("x", "L1"), 2),
            (("x", "L2"), 6),
            (("y", "L2"), 9),
            (("y", "L3"), 11),
            (("z", "L3"), 12)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 6)


    # PRUEBA 6: Origen con varias líneas
    def test_origen_varias_lineas(self):
        grafo = {
            ("a", "L1"): [(("a", "L2"), 4)],
            ("a", "L2"): [(("a", "L1"), 4), (("b", "L2"), 2)],
            ("b", "L2"): []
        }

        resultado = astar(grafo, "a", "b",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 2)
        self.assertEqual(resultado["camino"], [
            (("a", "L2"), 0),
            (("b", "L2"), 2)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 3)


    # PRUEBA 7: Origen igual a destino
    def test_mismo_origen_destino(self):
        grafo = {
            ("a", "L1"): [(("a", "L2"), 4)],
            ("a", "L2"): [(("a", "L1"), 4), (("b", "L2"), 2)],
            ("b", "L2"): []
        }

        resultado = astar(grafo, "a", "a",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c, c))

        self.assertEqual(resultado["coste_total"], 0)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 1)
        self.assertEqual(len(resultado["traza"]), 1)


    # PRUEBA 8: Destino inalcanzable
    def test_sin_ruta(self):
        grafo = {
            ("a", "L1"): [],
            ("b", "L1"): []
        }

        with self.assertRaises(ValueError):
            astar(grafo, "a", "b",
                  lambda n, d: 0,
                  lambda a, b, c, g, t: (c, c))


    # PRUEBA 9: Función de coste externa
    def test_coste_externo(self):
        grafo = {
            ("a", "L1"): [(("b", "L1"), 2)],
            ("b", "L1"): [(("c", "L1"), 3)],
            ("c", "L1"): []
        }

        resultado = astar(grafo, "a", "c",
                          lambda n, d: 0,
                          lambda a, b, c, g, t: (c * 2, c * 2))

        self.assertEqual(resultado["coste_total"], 10)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0),
            (("b", "L1"), 4),
            (("c", "L1"), 10)
        ])
        self.assertEqual(resultado["nodos_expandidos"], 3)


    # PRUEBA 10: Validación de la traza
    def test_traza(self):
        grafo = {
            ("a", "L1"): [(("b", "L1"), 2), (("c", "L1"), 4)],
            ("b", "L1"): [(("d", "L1"), 3)],
            ("c", "L1"): [(("e", "L1"), 8)],
            ("d", "L1"): [(("e", "L1"), 2)],
            ("e", "L1"): []
        }

        heuristica = {"a": 6, "b": 4, "c": 8, "d": 2, "e": 0}

        resultado = astar(grafo, "a", "e",
                          lambda n, d: heuristica[n[0]],
                          lambda a, b, c, g, t: (c, c))

        traza = resultado["traza"]

        self.assertEqual(len(traza), resultado["nodos_expandidos"])

        for paso in traza:
            self.assertEqual(paso["f"], paso["g"] + paso["h"])

        self.assertEqual([p["paso"] for p in traza], [1, 2, 3, 4])
        self.assertEqual([p["g"] for p in traza], [0, 2, 5, 7])
        self.assertEqual([p["h"] for p in traza], [6, 4, 2, 0])
        self.assertEqual([p["f"] for p in traza], [6, 6, 7, 7])
        self.assertEqual([p["abiertos"] for p in traza], [0, 1, 1, 1])
        self.assertEqual([p["cerrados"] for p in traza], [1, 2, 3, 4])

    # PRUEBA 11: Llegadas distintas al mismo nodo
    def test_llegadas_distintas_al_mismo_nodo(self):
        grafo = {
            ("a", "L1"): [(("x", "L1"), 2), (("b", "L1"), 3)],
            ("b", "L1"): [(("x", "L1"), 1)],
            ("x", "L1"): [(("z", "L1"), 0)],
            ("z", "L1"): []
        }

        def coste(nodo, vecino, coste_base, g, tiempo_real):
            espera = 10 if nodo == ("x", "L1") and tiempo_real < 3 else 0
            return coste_base + espera, coste_base + espera

        resultado = astar(grafo, "a", "z", lambda n, d: 0, coste)

        self.assertEqual(resultado["coste_total"], 4)
        self.assertEqual(resultado["camino"], [
            (("a", "L1"), 0.0),
            (("b", "L1"), 3.0),
            (("x", "L1"), 4.0),
            (("z", "L1"), 4.0)
        ])

    # PRUEBA 12: La penalización no suma tiempo real
    def test_penalizacion_no_cuenta_como_tiempo_real(self):
        grafo = {
            ("a", "L1"): [(("x", "L1"), 2)],
            ("x", "L1"): [(("x", "L2"), 3)],
            ("x", "L2"): [(("z", "L2"), 4)],
            ("z", "L2"): []
        }

        def coste(nodo, vecino, coste_base, g, tiempo_real):
            transbordo = nodo[0] == vecino[0] and nodo[1] != vecino[1]
            penalizacion = 115 if transbordo else 0
            return coste_base + penalizacion, coste_base

        resultado = astar(grafo, "a", "z", lambda n, d: 0, coste)

        self.assertEqual(resultado["coste_total"], 9)
        self.assertEqual(resultado["coste_busqueda"], 124)


if __name__ == "__main__":
    unittest.main()
