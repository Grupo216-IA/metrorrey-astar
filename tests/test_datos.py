import unittest
from backend.datos import leer, datos_actuales

datos = datos_actuales()


class TestDatos(unittest.TestCase):

    # PRUEBA 1: Número de estaciones
    def test_numero_estaciones(self):
        self.assertEqual(len(datos.estaciones), 38)

    # PRUEBA 2: Líneas de una estación
    def test_lineas_estacion(self):
        self.assertEqual(datos.estaciones["cuauhtemoc"]["lineas"], ["L1", "L2"])

    # PRUEBA 3: Líneas de la red
    def test_lineas(self):
        self.assertEqual(sorted(datos.orden), ["L1", "L2", "L3"])

    # PRUEBA 4: Orden de la línea 1
    def test_orden_linea(self):
        linea1 = datos.orden["L1"]
        self.assertEqual(len(linea1), 19)
        self.assertEqual(linea1[0], "talleres")

    # PRUEBA 5: Transbordos
    def test_transbordos(self):
        self.assertIn("cuauhtemoc", datos.transbordos)
        self.assertNotIn("regina", datos.transbordos)

    # PRUEBA 6: Parámetros
    def test_parametros(self):
        self.assertIn("velocidad_max_kmh", datos.parametros)

    # PRUEBA 7: Sin carpeta se lee data/
    def test_leer_sin_carpeta(self):
        self.assertEqual(len(leer().estaciones), 38)

    # PRUEBA 8: Los datos se cargan una sola vez
    def test_datos_unicos(self):
        self.assertIs(datos_actuales(), datos_actuales())


if __name__ == "__main__":
    unittest.main()