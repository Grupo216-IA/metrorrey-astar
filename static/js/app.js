import {
    iniciarMapa,
    mostrarRuta,
    limpiarRuta
} from "./mapa.js";

// Escribimos las referencias de los elementos que vamos a utilizar

const selectOrigen = document.getElementById("origen");
const selectDestino = document.getElementById("destino");
const btnIntercambiar = document.getElementById("btn-intercambiar");
const formFormulario = document.getElementById("formulario");
const selectCriterio = document.getElementById("criterio");
const timeHora = document.getElementById("hora");
const checkboxAccesible = document.getElementById("accesible");
const hiddenMensajeError = document.getElementById("mensaje-error");
const hiddenCargando = document.getElementById("cargando");
const hiddenResumen = document.getElementById("resumen");
const hiddenItinerario = document.getElementById("itinerario");

async function iniciar() {
    try {
        const estaciones = await pedirEstaciones();
        rellenarDesplegable(selectOrigen, estaciones);
        rellenarDesplegable(selectDestino, estaciones);

        const contenedor = document.getElementById("mapa");
        await iniciarMapa(contenedor, estaciones);
    } catch (error) {
        if (error instanceof TypeError) {
            mostrarError("No se pudo conectar con el servidor");
        } else {
            mostrarError(error.message);
        }
    }
}

async function pedirEstaciones() {
    const respHTTP = await fetch("/api/estaciones");
    const estaciones = await respHTTP.json();
    if(!respHTTP.ok) { //Comprobamos si la respuesta que llega no es un error
        throw new Error(estaciones.error);
    }
    return estaciones;
}

async function pedirRuta(url) {
    const respHTTP = await fetch(url);
    const ruta = await respHTTP.json();
    if(!respHTTP.ok) {
        throw new Error(ruta.error);
    }
    return ruta;
}

function rellenarDesplegable(desplegable, estaciones) {
    for (const estacion of estaciones) {
        const opcion = document.createElement("option");
        opcion.value = estacion.id;
        opcion.textContent = estacion.nombre;
        desplegable.appendChild(opcion);
    }
}

function intercambiarOrigenDestino() {
    const temp = selectOrigen.value;
    selectOrigen.value = selectDestino.value;
    selectDestino.value = temp;
}

function mostrarResumenRuta(ruta) {
    const tiempo = Math.round(ruta.coste_total);
    const unidadTiempo = ruta.unidades;
    const paradas = ruta.num_paradas;
    const transbordos = ruta.transbordos.length;
    const frase = `En total son ${paradas} ${paradas === 1 ? "parada" : "paradas"} en ${tiempo} ${unidadTiempo}.
La ruta incluye ${transbordos} ${transbordos === 1 ? "transbordo" : "transbordos"}`;
    hiddenResumen.textContent = frase;
    hiddenResumen.hidden = false;
}

function dividirEnTramos(camino) {
    const tramos = []; 
    let i = 0;
    while (i < camino.length){
        const inicio = camino[i];
        let j = i;
        while (camino[j+1] && camino[j+1].linea === inicio.linea){
            j++;
        }
        const tramo = {comienzo : inicio, final : camino[j], nParadas : j-i, tiempo : camino[j].g - inicio.g};
        tramos.push(tramo);
        i = j + 1;
    }
    return tramos;
}

function mostrarItinerario(tramos, unidades) {
    hiddenItinerario.replaceChildren();
    const lista = document.createElement("ol");
    for (let i = 0; i < tramos.length; i++){
        const elemento = document.createElement("li");
        elemento.dataset.linea = tramos[i].comienzo.linea;
        const tiempo = Math.round(tramos[i].tiempo);
        let frase = `${tramos[i].comienzo.linea}: ${tramos[i].comienzo.nombre} → ${tramos[i].final.nombre} (${tramos[i].nParadas} ${tramos[i].nParadas === 1 ? "parada" : "paradas"}, ${tiempo} ${unidades})`;
        elemento.textContent = frase;
        lista.appendChild(elemento);
        if (i !== tramos.length-1) {
            const tiempoTransbordo = Math.round(tramos[i+1].comienzo.g-tramos[i].final.g);
            frase = `Transbordo en ${tramos[i].final.nombre} de ${tramos[i].final.linea} a ${tramos[i+1].comienzo.linea} (${tiempoTransbordo} ${unidades})`;
            const transbordo = document.createElement("li");
            transbordo.classList.add("transbordo");
            transbordo.textContent = frase;
            lista.appendChild(transbordo);
        }
    }
    hiddenItinerario.appendChild(lista);
    hiddenItinerario.hidden = false;
}

function mostrarError(mensaje) {
    hiddenMensajeError.textContent = mensaje;
    hiddenMensajeError.hidden = false;
}

function limpiarResultados() {
    hiddenMensajeError.textContent = "";
    hiddenMensajeError.hidden = true;
    hiddenResumen.textContent = "";
    hiddenResumen.hidden = true;
    hiddenItinerario.replaceChildren();
    hiddenItinerario.hidden = true;

    limpiarRuta();
}

formFormulario.addEventListener("submit", async function(evento) {
    evento.preventDefault();
    limpiarResultados();
    if (!selectOrigen.value){
        mostrarError("Falta el origen, elige una estación de origen");
        return;
    }
    if (!selectDestino.value){
        mostrarError("Falta el destino, elige una estación de destino");
        return;
    }
    if (selectOrigen.value === selectDestino.value) {
        mostrarError("El origen y el destino son la misma estación");
        return;
    }
    const parametros = new URLSearchParams({
        origen: selectOrigen.value,
        destino: selectDestino.value,
        criterio: selectCriterio.value,
    });
    if (timeHora.value){
        parametros.set("hora", timeHora.value);
    }
    parametros.set("accesible", checkboxAccesible.checked);
    const url = "/api/ruta?" + parametros.toString();
    hiddenCargando.hidden = false;
    try {
        const ruta = await pedirRuta(url);
        mostrarResumenRuta(ruta);
        mostrarItinerario(dividirEnTramos(ruta.camino), ruta.unidades);   

        mostrarRuta(ruta);
    } catch (error) {
        if (error instanceof TypeError) {
            mostrarError("No se pudo conectar con el servidor");
        } else {
            mostrarError(error.message);
        }
    } finally {
        hiddenCargando.hidden = true;
    }
});

btnIntercambiar.addEventListener("click", intercambiarOrigenDestino);

iniciar();