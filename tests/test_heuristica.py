
import unittest
from backend.heuristica import h, distancia, estaciones_id
from backend.grafo import cargar_grafo

grafo = cargar_grafo()


class TestHeuristica(unittest.TestCase):

    # PRUEBA 1: Ruta óptima con heurística
    def test_distancia_referencia(self):
        res = distancia(25.686111, -100.316944, 25.683889, -100.296667)
        self.assertAlmostEqual(res, 2.04688, 2)

    # PRUEBA 2: Distancia simétrica
    def test_distancia_simetrica(self):
        distancia1 = distancia(25.686111, -100.316944, 25.683889, -100.296667)
        distancia2 = distancia(25.683889, -100.296667, 25.686111, -100.316944)
        self.assertAlmostEqual(distancia1, distancia2, 2)


    # PRUEBA 3: Distancia 0
    def test_distancia_0(self):
        res = distancia(25.686111, -100.316944, 25.686111, -100.316944)
        self.assertEqual(res, 0)
    

    # PRUEBA 4: Test con referencias
    def test_h(self):
        res = h(("cuauhtemoc", "L1"),"felix_u_gomez")
        self.assertAlmostEqual(res, 1.54, 2)

    
    # PRUEBA 5: En Destino
    def test_h_0(self):
        res = h(("cuauhtemoc", "L1"),"cuauhtemoc")
        self.assertEqual(res, 0)
        res = h(("cuauhtemoc", "L2"),"cuauhtemoc")
        self.assertEqual(res, 0)

     # PRUEBA 6: Transbordos
    def test_h_transbordo(self):
        res = h(("felix_u_gomez", "L3"),"los_angeles")
        self.assertAlmostEqual(res, 2.309, 2)
        res = h(("felix_u_gomez", "L1"),"los_angeles")
        self.assertAlmostEqual(res, 4.309, 2)
     
    # PRUEBA 7: Consistencia
    def test_consistencia(self):
        for destino in estaciones_id:
            for nodo in grafo.nodos():
                for arista in grafo.vecinos(nodo):
                    res = h(nodo, destino)
                    res_vecino = h(arista[0], destino)
                    res_coste = arista.coste_base
                    self.assertLessEqual(res, res_vecino + res_coste+1e-9)

                
            
   

if __name__ == "__main__":
    unittest.main()
