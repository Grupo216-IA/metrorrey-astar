// Espacio de nombres SGV
const NOMBRES_SVG = "http://www.w3.org/2000/svg";
const COLORES_LINEAS = {
    L1: "var(--color-l1)",  // Color de l1 definido en estilos.css
    L2: "var(--color-l2)",  // Color de l2 definido en estilos.css
    L3: "var(--color-l3)"   // Color de l3 definido en estilos.css
};

let plano = null; // Variable global para almacenar el plano cargado desde el archivo JSON
let svg = null; // Variable global para almacenar el elemento SVG principal.

// Función para cargar el plano desde el archivo JSON
async function cargarPlano() {
    const respuesta = await fetch("/static/data/plano.json"); // Esperamos el resultado de la solicitud fetch.

    if (!respuesta.ok) {
        throw new Error("Error al cargar el archivo plano.json");
    }

    const datosPlano = await respuesta.json(); // Si la solicitud es exitosa convertimos la respuesta a un objeto JavaScript.

    return datosPlano;
}

// Funcion auxiliar para crear un elemento SVG con atributos especificados
function crearElementoSVG(tipo, atributos = {}) {
    const elemento = document.createElementNS(NOMBRES_SVG, tipo);   // Creamos un elemento SVG del tipo especificado
    
    for (const [clave, valor] of Object.entries(atributos)) {
        elemento.setAttribute(clave, valor);    // Establecemos los atributos del elemento SVG
    }

    return elemento;
}

// Función principal para iniciar el mapa.
export async function iniciarMapa(contenedor, estaciones) {
    plano = await cargarPlano(); // Cargamos el plano. Con await esperamos a que se cargue para continuar.

    svg = crearElementoSVG("svg", {
        viewBox: plano.coordenadas_mapa.join(" "), //atributo viewBox del SVG
        id: "plano-metro" });

    contenedor.appendChild(svg); // Agregamos el SVG al contenedor

    dibujarLineas(); // Dibujamos las líneas del metro en el SVG
    dibujarEstaciones(); // Dibujamos las estaciones de metro en el SVG
    dibujarNombres(estaciones); // Dibujamos los nombres de las estaciones en el SVG
    ajustarVistaMapa(); // Ajustamos la vista del mapa al tamaño de las estaciones

    dibujarLeyenda(contenedor); // Dibujamos la leyenda del mapa en el contenedor
}

//Función para dibujar las líneas del metro en el SVG
function dibujarLineas() {
    for (const [linea, estaciones] of Object.entries(plano.lineas)) {   // Iteramos sobre cada línea del metro y sus estaciones
        for (let i = 0; i < estaciones.length - 1; i++) {               // Recorremos las estaciones de la línea, excepto la última ya que no tiene estación siguiente
            const estacionA = plano.estaciones[estaciones[i]];      // Obtenemos las coordenadas de la primera estación (la de origen)
            const estacionB = plano.estaciones[estaciones[i + 1]];  // Obtenemos las coordenadas de la segunda estación (la de destino)

            const segmento = crearElementoSVG("line", { // Creamos un elemento SVG de tipo línea
                x1: estacionA.x,
                y1: estacionA.y,
                x2: estacionB.x,
                y2: estacionB.y,
                stroke: COLORES_LINEAS[linea],
                "stroke-width": 8,
                "stroke-linecap": "round",
                "data-linea": linea,  // Agregamos un atributo personalizado para identificar la línea a la que pertenece el segmento
                "data-estacionA": estaciones[i],  //atributo personalizado para la estación de origen
                "data-estacionB": estaciones[i + 1]  // atributo personalizado para estación de destino
            });

            svg.appendChild(segmento);  //agregamos el segmento de línea al SVG
        }
    }
}

// Función para dibujar las estaciones de metro en el SVG
function dibujarEstaciones() {
    for (const [id, coordenadas] of Object.entries(plano.estaciones)) { // Iteramos sobre cada estación y sus coordenadas

        if (esTransbordo(id)) { // Si la estación es un transbordo, dibujamos un círculo más grande para resaltarla
            const transbordo = crearElementoSVG("circle", {
                cx: coordenadas.x,
                cy: coordenadas.y,
                r: 12,
                fill: "var(--color-primario)",
                stroke: "white",
                "stroke-width": 3,
                "data-estacion" : id
            });

            svg.appendChild(transbordo);    // Agregamos el círculo de transbordo al SVG
        } 
        
        else {  // en caso de que la estación no sea un transbordo:
        const estacion = crearElementoSVG("circle", {   // Creamos un elemento SVG de tipo círculo para representar cada estación
            cx: coordenadas.x,
            cy: coordenadas.y,
            r: 7,
            fill: "white",
            stroke: "var(--color-primario)", 
            "stroke-width": 2,
            "data-estacion" : id
        });

        svg.appendChild(estacion);  //Agregamos la estación al SVG
        }
    }
}

// Función auxiliar para determinar si una estación es un transbordo
function esTransbordo(estacionId) {
    let contador = 0;
    for (const linea of Object.values(plano.lineas)) {  // Iteramos sobre cada línea del metro
        if (linea.includes(estacionId)) {   // Si la linea contiene la estacion, incrementamos el contador
            contador++;
        }
    }
    return contador > 1;    // Si el contador es mayor a 1, significa que la estación es un transbordo y la funcion devuelve true.
}
          
// Función para dibujar los nombres de las estaciones en el SVG
function dibujarNombres(estaciones) {
    for (const estacion of estaciones) {    // Iteramos sobre cada estación

        const coordenadas = plano.estaciones[estacion.id];  // Obtenemos las coordenadas

        const dx = coordenadas.dx ?? 15;  // Si no hay un desplazamiento definido, usamos un valor por defecto de 15
        const dy = coordenadas.dy ?? -10; // Si no hay un desplazamiento definido, usamos un valor por defecto de -10

        const nombre = crearElementoSVG("text", {
            x: coordenadas.x + dx,
            y: coordenadas.y + dy,
            "font-size": 14,
            fill: "var(--color-texto)",
            "data-nombre": estacion.id
        });

        nombre.textContent = estacion.nombre;   // Escribimos el contenido del elemento de texto con el nombre de la estación

        svg.appendChild(nombre);    // Agregamos el nombre de la estación al SVG
    }
}

// Función auxiliar para calcular los límites del mapa a partir de las coordenadas de las estaciones
function calcularLimitesMapa() {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;

    for (const coordenadas of Object.values(plano.estaciones)) {   // Iteramos sobre cada estación y sus coordenadas
        minX = Math.min(minX, coordenadas.x);   // Actualizamos el valor mínimo de X
        minY = Math.min(minY, coordenadas.y);   // Actualizamos el valor mínimo de Y
        maxX = Math.max(maxX, coordenadas.x);   // Actualizamos el valor máximo de X
        maxY = Math.max(maxY, coordenadas.y);   // Actualizamos el valor máximo de Y
    }

    return {
        minX: minX,
        minY: minY,
        maxX: maxX,
        maxY: maxY
    };
}

// Función para ajustar la vista del mapa al tamaño de las estaciones
function ajustarVistaMapa() {
    const limites = calcularLimitesMapa();   // Primero calculamos los límites del mapa
    const margen = 50; // Establecemos un margen para que el mapa no quede muy pegado a los bordes del contenedor

    const x = limites.minX - margen;   
    const y = limites.minY - margen;
    const ancho = (limites.maxX - limites.minX) + 2 * margen;   
    const alto = (limites.maxY - limites.minY) + 2 * margen;    

    const region = [x, y, ancho, alto].join(" ");   

    svg.setAttribute("viewBox", region);   // Establecemos el atributo viewBox del SVG con las coordenadas calculadas
}

// Función auxiliar para atenuar el mapa. 
function atenuarMapa() {
    const elementos = svg.querySelectorAll("line, circle, text"); // seleccionamos todos los elementos.

    for (const elemento of elementos) {
        elemento.setAttribute("opacity", "0.25"); // establecemos la opacidad a 0.25 para atenuar el mapa.
    }
}

// Función auxiliar para obtener un segmento de línea específico en el mapa
function buscarSegmento(estacionA, estacionB, linea) {
    const segmentos = svg.querySelectorAll("line"); // Seleccionamos todos los elementos de línea en el SVG

    for (const segmento of segmentos) {
        const lineaSegmento = segmento.getAttribute("data-linea"); 
        const estacionAsegmento = segmento.getAttribute("data-estacionA"); 
        const estacionBsegmento = segmento.getAttribute("data-estacionB"); 

        const directo = estacionAsegmento === estacionA && estacionBsegmento === estacionB; 
        const inverso = estacionAsegmento === estacionB && estacionBsegmento === estacionA; 

        if(lineaSegmento === linea && (directo || inverso)) { // Comprobamos si el segmento pertenece a la línea y conecta las estaciones especificadas
            return segmento;
        }
    }
    return null; 
}

// Función para mostrar la ruta en el mapa resaltandola y atenuando el resto del mapa
export function mostrarRuta(ruta) {
    eliminarMarcadores();
    atenuarMapa();

    for (const estacion of ruta.camino) {   // Iteramos sobre cada estación en el camino de la ruta
        const circulo = svg.querySelector(`[data-estacion="${estacion.id}"]`);  // Buscamos el círculo correspondiente a la estación 
        const nombre = svg.querySelector(`[data-nombre="${estacion.id}"]`); // Buscamos el nombre correspondiente a la estación 

        if (circulo !== null) { // Si encontramos el círculo, lo resaltamos estableciendo su opacidad a 1
            circulo.setAttribute("opacity", "1");
        }

        if (nombre !== null) {  //Si encontramos el nombre lo resaltamos estableciendo su opacidad a 1.
            nombre.setAttribute("opacity", "1");
        }
    }

    for (let i = 0; i < ruta.camino.length - 1; i++) {  //iteramos sobre cada par de estaciones consecutivas en el camino de la ruta
        const estacionA = ruta.camino[i];
        const estacionB = ruta.camino[i + 1];

        if (estacionA.id !== estacionB.id && estacionA.linea === estacionB.linea) { // Comprobamos que las estaciones sean diferentes y pertenezcan a la misma línea
            const segmento = buscarSegmento(estacionA.id, estacionB.id, estacionA.linea);

            if (segmento !== null) {    // Si encontramos el segmento correspondiente, lo resaltamos estableciendo su opacidad a 1
                segmento.setAttribute("opacity", "1");
            }
        }

        // Detectamos los transbordos realizados
        if (estacionA.id === estacionB.id && estacionA.linea !== estacionB.linea) { //si las estaciones son la misma y pertenecen a distintas lineas se trata de un transbordo.
            dibujarMarcador(estacionA.id, "#013a74", "T");
        }
    }

    // Dibujamos los marcadores de origen y destino
    dibujarMarcador(ruta.origen, "#16803c", "O");
    dibujarMarcador(ruta.destino, "#dc2626", "D");
}

// Función para eliminar el resaltado de una ruta (restablecer el mapa)
export function limpiarRuta() {
    if (svg === null) { // Si el SVG no está inicializado, no hacemos nada
        return;
    }

    eliminarMarcadores(); // Eliminamos los marcadores de la ruta
    
    const elementos = svg.querySelectorAll("line, circle, text");   // Seleccionamos todos los elementos del SVG

    for (const elemento of elementos) { //restablecemos la opacidad de todos los elementos a 1
        elemento.setAttribute("opacity", 1);
    }
}

// Función auxiliar para dibujar un marcador sobre una estación
function dibujarMarcador(id, color, letra) {
    const coordenadas = plano.estaciones[id];

    const grupo = crearElementoSVG("g", {   // Creamos un grupo SVG para contener el marcador
        "data-marcador": id,
        "pointer-events": "none"
    });

    const circulo = crearElementoSVG("circle", {    // Creamos un circulo SVG para representar el marcador
        cx: coordenadas.x,
        cy: coordenadas.y,
        r: 13,
        fill: color,
        stroke: "white",
        "stroke-width": 3
    });

    const texto = crearElementoSVG("text", {    // Creamos un elemento de texto SVG para mostrar la letra del marcador
        x: coordenadas.x,
        y: coordenadas.y,
        fill: "white",
        "font-size": 12,
        "font-weight": "bold",
        "text-anchor": "middle",
        "dominant-baseline": "central"
    });

    texto.textContent = letra;  // establecemos el contenido del texto con la letra del marcador.

    grupo.appendChild(circulo); // Agregamos el círculo y el texto al grupo
    grupo.appendChild(texto);

    svg.appendChild(grupo); // Agregamos el grupo al SVG.
}

// Función auxiliar para eliminar los marcadores de la ruta
function eliminarMarcadores() {
    const marcadores = svg.querySelectorAll("[data-marcador]"); //Seleccionamos todos los elementos que tienen el atributo "data-marcador"

    for (const marcador of marcadores) {
        marcador.remove();  // Eliminamos el marcador del SVG
    }
}

// Función para crear la leyenda del mapa
function dibujarLeyenda(contenedor) {
    const leyenda = document.createElement("div");  //creamos elemento HTTML para la leyenda
    leyenda.className = "leyenda-mapa";

    leyenda.innerHTML = `
        <h3>Leyenda</h3>

        <div class="elemento-leyenda">
            <span class="linea-leyenda linea-1"></span>
            <span>Línea 1</span>
        </div>

        <div class="elemento-leyenda">
            <span class="linea-leyenda linea-2"></span>
            <span>Línea 2</span>
        </div>

        <div class="elemento-leyenda">
            <span class="linea-leyenda linea-3"></span>
            <span>Línea 3</span>
        </div>

        <hr>

        <div class="elemento-leyenda">
            <span class="simbolo-leyenda estacion-normal"></span>
            <span>Estación</span>
        </div>

        <div class="elemento-leyenda">
            <span class="simbolo-leyenda estacion-transbordo"></span>
            <span>Estación de transbordo</span>
        </div>

        <div class="elemento-leyenda">
            <span class="simbolo-leyenda marcador-origen">O</span>
            <span>Origen</span>
        </div>

        <div class="elemento-leyenda">
            <span class="simbolo-leyenda marcador-destino">D</span>
            <span>Destino</span>
        </div>

        <div class="elemento-leyenda">
            <span class="simbolo-leyenda marcador-transbordo">T</span>
            <span>Transbordo realizado</span>
        </div>
    `;

    contenedor.appendChild(leyenda);    // Agregamos la leyenda al contenedor
}