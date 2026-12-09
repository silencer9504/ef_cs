const formulario = document.querySelector("#formulario-tarea");
const lista = document.querySelector("#lista-tareas");
const vacio = document.querySelector("#vacio");
const mensaje = document.querySelector("#mensaje");
const campoNombre = document.querySelector("#nombre");
const campoDescripcion = document.querySelector("#descripcion");

function mostrarMensaje(texto, esError = false) {
  mensaje.textContent = texto;
  mensaje.classList.toggle("error", esError);
}

async function solicitar(ruta, opciones = {}) {
  const respuesta = await fetch(ruta, opciones);
  const contenido = await respuesta.json();
  if (!respuesta.ok) {
    throw new Error(contenido.error || "No se pudo realizar la operación.");
  }
  return contenido;
}

function mostrarTareas(tareas) {
  lista.replaceChildren();
  vacio.hidden = tareas.length > 0;
  for (const tarea of tareas) {
    const elemento = document.createElement("li");
    elemento.className = "tarea";
    const titulo = document.createElement("h3");
    titulo.textContent = tarea.nombre;
    const descripcion = document.createElement("p");
    descripcion.textContent = tarea.descripcion;
    elemento.append(titulo, descripcion);
    lista.append(elemento);
  }
}

async function cargarTareas() {
  mostrarTareas(await solicitar("/tareas"));
}

for (const campo of [campoNombre, campoDescripcion]) {
  campo.addEventListener("input", () => campo.setCustomValidity(""));
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  for (const campo of [campoNombre, campoDescripcion]) {
    campo.setCustomValidity(campo.value.trim() ? "" : "Completa este campo.");
  }
  if (!formulario.reportValidity()) return;
  const boton = formulario.querySelector("button");
  boton.disabled = true;
  try {
    await solicitar("/tareas", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        nombre: campoNombre.value,
        descripcion: campoDescripcion.value,
      }),
    });
    formulario.reset();
    await cargarTareas();
    mostrarMensaje("Tarea registrada.");
    campoNombre.focus();
  } catch (error) {
    mostrarMensaje(error.message, true);
  } finally {
    boton.disabled = false;
  }
});

cargarTareas().catch(() => mostrarMensaje("No se pudieron cargar las tareas.", true));
