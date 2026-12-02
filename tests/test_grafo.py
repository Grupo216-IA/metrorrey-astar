import unittest
from backend.grafo import cargar_grafo

grafo = cargar_grafo()


class TestGrafo(unittest.TestCase):

    # PRUEBA 1: Número de nodos
    def test_numero_nodos(self):
        self.assertEqual(len(grafo.nodos()), 41)

    # PRUEBA 2: Estación con dos líneas tiene dos nodos
    def test_nodos_estacion(self):
        nodos = grafo.nodos_de("cuauhtemoc")
        self.assertIn(("cuauhtemoc", "L1"), nodos)
        self.assertIn(("cuauhtemoc", "L2"), nodos)

    # PRUEBA 3: Estaciones vecinas
    def test_estaciones_vecinas(self):
        destinos = []
        for arista in grafo.vecinos(("talleres", "L1")):
            destinos.append(arista.destino)
        self.assertIn(("san_bernabe", "L1"), destinos)

    # PRUEBA 4: Transbordo entre las dos líneas de la estación
    def test_transbordo(self):
        destinos = []
        for arista in grafo.vecinos(("cuauhtemoc", "L1")):
            destinos.append(arista.destino)
        self.assertIn(("cuauhtemoc", "L2"), destinos)

    # PRUEBA 5: Nodo que no existe
    def test_nodo_inexistente(self):
        with self.assertRaises(KeyError):
            grafo.vecinos(("no_existe", "L1"))

    # PRUEBA 6: El grafo se construye una sola vez
    def test_grafo_unico(self):
        self.assertIs(cargar_grafo(), cargar_grafo())


if __name__ == "__main__":
    unittest.main()