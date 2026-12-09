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
    elemento.className = tarea.completada ? "tarea completada" : "tarea";
    const estado = document.createElement("span");
    estado.className = "estado";
    estado.textContent = tarea.completada ? "Completada" : "Pendiente";
    const titulo = document.createElement("h3");
    titulo.textContent = tarea.nombre;
    const descripcion = document.createElement("p");
    descripcion.textContent = tarea.descripcion;
    const acciones = document.createElement("div");
    acciones.className = "acciones";
    const cambiarEstado = document.createElement("button");
    cambiarEstado.type = "button";
    cambiarEstado.textContent = tarea.completada
      ? "Marcar pendiente"
      : "Marcar completada";
    cambiarEstado.setAttribute("aria-label", `${cambiarEstado.textContent}: ${tarea.nombre}`);
    cambiarEstado.addEventListener("click", () => gestionarTarea(tarea, "PATCH", acciones));
    const eliminar = document.createElement("button");
    eliminar.type = "button";
    eliminar.className = "eliminar";
    eliminar.textContent = "Eliminar";
    eliminar.setAttribute("aria-label", `Eliminar: ${tarea.nombre}`);
    eliminar.addEventListener("click", () => gestionarTarea(tarea, "DELETE", acciones));
    acciones.append(cambiarEstado, eliminar);
    elemento.append(estado, titulo, descripcion, acciones);
    lista.append(elemento);
  }
}

async function cargarTareas() {
  mostrarTareas(await solicitar("/tareas"));
}

async function gestionarTarea(tarea, metodo, acciones) {
  const botones = acciones.querySelectorAll("button");
  botones.forEach((boton) => { boton.disabled = true; });
  try {
    const opciones = { method: metodo };
    if (metodo === "PATCH") {
      opciones.headers = { "Content-Type": "application/json" };
      opciones.body = JSON.stringify({ completada: !tarea.completada });
    }
    await solicitar(`/tareas/${encodeURIComponent(tarea.id)}`, opciones);
    await cargarTareas();
    mostrarMensaje(metodo === "DELETE" ? "Tarea eliminada." : "Estado actualizado.");
  } catch (error) {
    mostrarMensaje(error.message, true);
  } finally {
    botones.forEach((boton) => { boton.disabled = false; });
  }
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
