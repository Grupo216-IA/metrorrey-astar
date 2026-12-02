# Este archivo se encarga de crear el servidor web 
# hace de puente entre el navegador y el backend

from flask import Flask, jsonify, request
# flask nos permite trabajar con Python y trabajar en web
# con jsonify convertimos un diccionario o lista de python a JSON
# request da acceso a lo q envía el navegador para los parámetros de la URL
from backend import listar_estaciones, buscar_ruta, EstacionDesconocidaError

app = Flask(__name__)

@app.route("/") # Resgistramos la URL /
def index():
    return app.send_static_file("index.html") 
    # Devolvemos el archivo index.html 

@app.route("/api/estaciones") # Registramos la URL (para el GET)
def api_estaciones():
    return jsonify(listar_estaciones()) 
    # Devolvemos una lista json de las estaciones

@app.route("/api/ruta") # Registramos la URL 
def api_ruta():
    origen = request.args.get("origen")
    if origen is None:    
        return jsonify({"error": "Falta el origen"}), 400
    destino = request.args.get("destino")
    if destino is None:    
        return jsonify({"error": "Falta el destino"}), 400
    opciones = {}
    criterio = request.args.get("criterio")
    if criterio is not None:
        opciones["criterio"] = criterio
    hora = request.args.get("hora")
    if hora is not None: 
        opciones["hora"] = hora
    accesible = request.args.get("accesible")
    if accesible is not None:
        accesibleMinuscula = accesible.lower() # Pasamos el texto a minúsculas para la comparacion
        if accesibleMinuscula == "true":
            opciones["accesible"] = True
        elif accesibleMinuscula == "false":
            opciones["accesible"] = False
        else:
            return jsonify({"error":f"El parámetro 'accesible' debe ser 'true' o 'false' (recibido: {accesible!r})"}), 400
    try:
        ruta = buscar_ruta(origen, destino, opciones)
    except EstacionDesconocidaError as e:
        return jsonify({"error": str(e)}), 404
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(ruta)

if __name__ == "__main__":
    app.run(debug=False) # Importante poner a false antes de la entrega final