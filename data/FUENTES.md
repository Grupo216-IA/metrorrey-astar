# Fuentes de datos

| Id | Fuente | URL | Consultada | Datos que aporta | Usada en |
|----|--------|-----|------------|------------------|----------|
| F5 | Wikipedia, "List of Metrorrey stations" | https://en.wikipedia.org/wiki/List_of_Metrorrey_stations | 2026-11-26 | Coordenadas (lat, lon) y tipo de estación (subterránea o no) de las líneas 1, 2 y 3 | `estaciones.json` → `fuente_coord` (campos `lat` y `lon`) y `fuente_subterranea` (campo `subterranea`), todas las estaciones |
| F6 | Metrorrey, "Mapa de Red" (plano oficial, simbología de la red) | https://www.metrorrey.mx/_files/ugd/f8686c_3a1ac255874446c792bd7bc5a7ac9437.pdf | 2026-11-26 | Accesibilidad: estaciones con elevador y escaleras eléctricas, y estaciones solo con escaleras eléctricas | `estaciones.json` → `fuente_accesibilidad` (campos `ascensor` y `escaleras_mecanicas`), todas las estaciones; `tramos.json` → `transbordos[].fuente_accesible` |
| F7 | Horarios del Metro de Monterrey, líneas 1, 2 y 3 (PDF, lunes a domingo) | https://metromonterrey.com/horario-metro-monterrey/ | 2026-11-26 | Tiempo de recorrido de cada línea, frecuencia por franja horaria, primera y última salida | `lineas.json` → `fuente_tiempo`, `fuente_frecuencia`, `fuente_horario` |
| F8 | Wikipedia, "Metrorrey Line 1" | https://en.wikipedia.org/wiki/Metrorrey_Line_1 | 2026-11-26 | Longitud de la Línea 1 (18,828 km) | `lineas.json` → `fuente_longitud` (L1) |
| F9 | Wikipedia, "Metrorrey Line 2" | https://en.wikipedia.org/wiki/Metrorrey_Line_2 | 2026-11-26 | Longitud de la Línea 2 (13,036 km) | `lineas.json` → `fuente_longitud` (L2) |
| F10 | Railway Gazette, "Monterrey metro Line 3 opened" | https://www.railwaygazette.com/operations-and-services/monterrey-metro-line-3-opened/58668.article | 2026-11-26 | Longitud de la Línea 3 (7,5 km) | `lineas.json` → `fuente_longitud` (L3) |
| F11 | Wikipedia, "Metrorrey" | https://en.wikipedia.org/wiki/Metrorrey | 2026-11-26 | Velocidad máxima de los trenes (80 km/h) | `parametros.json` → `fuente_velocidad` |
| EST | Estimación propia | — | — | Tiempo andando en los transbordos (no hay dato publicado) | `tramos.json` → `transbordos[].fuente_tiempo` |

