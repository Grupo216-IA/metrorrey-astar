import unittest
from unittest.mock import patch

from backend import EstacionDesconocidaError, buscar_ruta, listar_estaciones


class TestApi(unittest.TestCase):

    # Prueba: listar estaciones con los campos públicos
    def test_listar_estaciones(self):
        estaciones = listar_estaciones()

        self.assertIsInstance(estaciones, list)
        self.assertTrue(estaciones)

        estacion = estaciones[0]
        self.assertIn("id", estacion)
        self.assertIn("nombre", estacion)
        self.assertIn("lineas", estacion)
        self.assertIn("lat", estacion)
        self.assertIn("lon", estacion)
        self.assertIn("subterranea", estacion)

    # Prueba: ruta sencilla entre dos estaciones vecinas
    def test_ruta_misma_linea(self):
        ruta = buscar_ruta("talleres", "san_bernabe", {"hora": "14:25"})

        self.assertEqual(ruta["origen"], "talleres")
        self.assertEqual(ruta["destino"], "san_bernabe")
        self.assertEqual([parada["id"] for parada in ruta["camino"]],
                         ["talleres", "san_bernabe"])
        self.assertAlmostEqual(ruta["coste_total"], 8.96)
        self.assertEqual(ruta["unidades"], "min")

    # Prueba: si no se indica la hora
    def test_sin_hora_usa_hora_actual(self):
        with patch("backend.datetime") as reloj:
            reloj.now.return_value.strftime.return_value = "14:25"
            ruta_sin_hora = buscar_ruta("talleres", "san_bernabe")

        ruta_con_hora = buscar_ruta("talleres", "san_bernabe", {"hora": "14:25"})
        self.assertEqual(ruta_sin_hora["coste_total"], ruta_con_hora["coste_total"])

    # Prueba: el transbordo aparece en el camino y en la lista de transbordos
    def test_ruta_con_transbordo(self):
        ruta = buscar_ruta("central", "alameda", {"hora": "14:25"})
        camino = ruta["camino"]

        self.assertEqual(camino[1]["id"], "cuauhtemoc")
        self.assertEqual(camino[2]["id"], "cuauhtemoc")
        self.assertNotEqual(camino[1]["linea"], camino[2]["linea"])
        self.assertEqual(ruta["transbordos"], [{
            "estacion": "cuauhtemoc",
            "de": "L1",
            "a": "L2",
        }])
        self.assertAlmostEqual(ruta["coste_total"], 19.81)

    # Prueba: A* tiene en cuenta las esperas hasta el tren al elegir la ruta
    def test_ruta_optima_con_esperas(self):
        ruta = buscar_ruta("universidad", "los_angeles", {"hora": "14:25"})

        self.assertEqual(ruta["transbordos"], [{
            "estacion": "general_i_zaragoza",
            "de": "L2",
            "a": "L3",
        }])

    # Prueba: la espera depende de la frecuencia de la franja
    def test_espera_en_transbordo(self):
        ruta_05 = buscar_ruta("central", "alameda", {"hora": "05:00"})
        ruta_14 = buscar_ruta("central", "alameda", {"hora": "14:25"})

        self.assertAlmostEqual(ruta_05["coste_total"], 17.31)
        self.assertAlmostEqual(ruta_14["coste_total"], 19.81)

    # Prueba: origen igual al destino devuelve una sola estación y coste cero
    def test_origen_igual_destino(self):
        ruta = buscar_ruta("talleres", "talleres")

        self.assertEqual(ruta["coste_total"], 0)
        self.assertEqual(len(ruta["camino"]), 1)
        self.assertEqual(ruta["num_paradas"], 0)

    # Prueba: se rechaza un origen que no existe
    def test_origen_desconocido(self):
        with self.assertRaises(EstacionDesconocidaError):
            buscar_ruta("no_existe", "talleres")

    # Prueba: se rechaza un destino que no existe
    def test_destino_desconocido(self):
        with self.assertRaises(EstacionDesconocidaError):
            buscar_ruta("talleres", "no_existe")

    # Prueba: se rechaza un criterio que no está permitido
    def test_criterio_invalido(self):
        with self.assertRaises(ValueError):
            buscar_ruta("talleres", "san_bernabe", {"criterio": "rapido"})

    # Prueba: se rechaza una hora que supera el límite del formato de 24 horas
    def test_hora_fuera_de_limite(self):
        with self.assertRaises(ValueError):
            buscar_ruta("talleres", "san_bernabe", {"hora": "24:00"})

    # Prueba: una ruta accesible no puede empezar en una estación sin ascensor
    def test_origen_sin_ascensor(self):
        with self.assertRaises(ValueError):
            buscar_ruta("talleres", "san_bernabe", {"accesible": True})

    # Prueba: se puede calcular una ruta accesible entre estaciones con ascensor
    def test_ruta_accesible(self):
        ruta = buscar_ruta(
            "felix_u_gomez", "col_obrera", {"accesible": True, "hora": "14:25"}
        )

        self.assertEqual(ruta["origen"], "felix_u_gomez")
        self.assertEqual(ruta["destino"], "col_obrera")

    # Prueba: la penalización de transbordos no se cuenta como tiempo real
    def test_criterio_transbordos(self):
        ruta_tiempo = buscar_ruta("central", "alameda", {"hora": "14:25"})
        ruta_transbordos = buscar_ruta(
            "central", "alameda", {"criterio": "transbordos", "hora": "14:25"}
        )

        self.assertEqual(len(ruta_transbordos["transbordos"]), 1)
        self.assertAlmostEqual(
            ruta_transbordos["coste_total"], ruta_tiempo["coste_total"]
        )


if __name__ == "__main__":
    unittest.main()