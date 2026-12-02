# buscar_ruta en __init__.py utiliza esta función
def validar_opciones(opciones: dict | None) -> dict:
    # Si no se reciben opciones usamos los valores por defecto
    if opciones is None:
        opciones = {}

    if not isinstance(opciones, dict):
        raise ValueError("Las opciones deben estar en un diccionario")

    criterio = opciones.get("criterio", "tiempo")
    accesible = opciones.get("accesible", False)
    hora = opciones.get("hora")
    dia = opciones.get("dia", "laborable")

    if criterio not in ("tiempo", "transbordos"):
        raise ValueError("El criterio debe ser 'tiempo' o 'transbordos'")

    if not isinstance(accesible, bool):
        raise ValueError("La opción 'accesible' debe ser True o False")

    if dia not in ("laborable", "sabado", "festivo"):
        raise ValueError("El día debe ser 'laborable', 'sabado' o 'festivo'")

    if hora is not None:
        formato_correcto = (
            isinstance(hora, str)
            and len(hora) == 5
            and hora[2] == ":"
            and hora[:2].isdigit()
            and hora[3:].isdigit()
        )

        if not formato_correcto:
            raise ValueError("La hora debe tener el formato HH:MM")

        horas = int(hora[:2])
        minutos = int(hora[3:])
        if horas > 23 or minutos > 59:
            raise ValueError("La hora debe estar entre 00:00 y 23:59")

    return {
        "criterio": criterio,
        "accesible": accesible,
        "hora": hora,
        "dia": dia,
    }
