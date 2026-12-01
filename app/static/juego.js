(() => {
  const contenedor = document.getElementById("app-juego");
  if (!contenedor) return;

  const actividadId = Number(contenedor.dataset.actividadId);
  const progresoEl = document.getElementById("progreso-pregunta");
  const enunciadoEl = document.getElementById("enunciado-pregunta");
  const opcionesEl = document.getElementById("lista-opciones");
  const retroEl = document.getElementById("retroalimentacion");
  const siguienteBtn = document.getElementById("boton-siguiente");
  const zonaPregunta = document.getElementById("zona-pregunta");
  const zonaResumen = document.getElementById("zona-resumen");
  const resultadoEl = document.getElementById("texto-resultado");
  const mecanicaEl = document.getElementById("texto-mecanica");

  let preguntas = [];
  let indice = 0;
  let aciertos = 0;
  const inicioMs = Date.now();

  function mostrarPregunta() {
    const p = preguntas[indice];
    progresoEl.textContent = `Pregunta ${indice + 1} de ${preguntas.length}`;
    enunciadoEl.textContent = p.enunciado;
    retroEl.textContent = "";
    siguienteBtn.hidden = true;
    opcionesEl.innerHTML = "";

    p.opciones.forEach((opcion) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "boton";
      btn.textContent = opcion;
      btn.addEventListener("click", () => responder(p.id, opcion));
      opcionesEl.appendChild(btn);
    });
  }

  async function responder(preguntaId, opcion) {
    const botones = opcionesEl.querySelectorAll("button");
    botones.forEach((b) => {
      b.disabled = true;
    });

    const resp = await fetch(`/api/actividades/${actividadId}/respuestas`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta_id: preguntaId, respuesta: opcion }),
    });
    const datos = await resp.json();

    if (datos.correcta) {
      aciertos += 1;
      retroEl.style.color = "var(--turquesa)";
      retroEl.textContent = "¡Muy bien!";
    } else {
      retroEl.style.color = "var(--coral)";
      retroEl.textContent = `Respuesta correcta: ${datos.respuesta_correcta}`;
    }
    siguienteBtn.hidden = false;
  }

  async function finalizar() {
    const duracion = Math.max(1, Math.round((Date.now() - inicioMs) / 1000));
    const resp = await fetch("/api/intentos", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        actividad_id: actividadId,
        aciertos,
        total: preguntas.length,
        duracion_segundos: duracion,
      }),
    });
    const intento = await resp.json();
    const progResp = await fetch("/api/progreso");
    const prog = await progResp.json();

    zonaPregunta.hidden = true;
    zonaResumen.hidden = false;
    resultadoEl.textContent = `Obtuviste ${intento.aciertos} de ${intento.total} aciertos (${intento.porcentaje} %).`;
    if (mecanicaEl) {
      if (intento.porcentaje >= 80) {
        mecanicaEl.textContent = `¡Genial! Niveles abiertos: ${(prog.niveles_abiertos || []).join(", ")}.`;
      } else {
        mecanicaEl.textContent = "Necesitas al menos 80 % para abrir el siguiente nivel.";
      }
    }
  }

  siguienteBtn.addEventListener("click", () => {
    indice += 1;
    if (indice < preguntas.length) {
      mostrarPregunta();
    } else {
      finalizar();
    }
  });

  fetch(`/api/actividades/${actividadId}/jugar`)
    .then((r) => r.json())
    .then((actividad) => {
      preguntas = actividad.preguntas || [];
      if (preguntas.length > 0) {
        mostrarPregunta();
      } else {
        progresoEl.textContent = "Esta actividad no tiene preguntas.";
      }
    });
})();
