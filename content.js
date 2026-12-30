// Obtener el dominio (host) de la página actual
function obtenerHost() {
  try {
    return window.location.hostname;
  } catch (e) {
    return "";
  }
}

// Aplicar clases de tema al body
function aplicarTema(tema) {
  document.body.className = document.body.className.replace(/tema-\S+/g, "");
  document.body.classList.add(`tema-${tema}`, "tema-activo");
}

// Al cargar la página, leer el tema guardado para este dominio y aplicarlo
chrome.storage.sync.get(["temasPorDominio", "temaSeleccionado"], (resultado) => {
  const host = obtenerHost();
  const temasPorDominio = resultado.temasPorDominio || {};
  const tema = temasPorDominio[host] || resultado.temaSeleccionado || "claro";
  aplicarTema(tema);
});

// Escucha mensajes del background (cambio de pestaña/dominio) y del popup (cambio de tema)
chrome.runtime.onMessage.addListener((mensaje, remitente, enviarRespuesta) => {
  if (mensaje.accion === "aplicarTemaDominio") {
    aplicarTema(mensaje.tema);
    enviarRespuesta({ ok: true });
  }

  if (mensaje.accion === "cambiarTema") {
    // Guardar el tema para el dominio actual y aplicarlo
    const host = obtenerHost();
    chrome.runtime.sendMessage({
      accion: "guardarTemaDominio",
      host: host,
      tema: mensaje.tema
    }, () => {
      aplicarTema(mensaje.tema);
      enviarRespuesta({ ok: true });
    });
    return true; // respuesta asíncrona
  }

  return false;
});

// Detectar cambios de URL dentro de la misma pestaña (SPA / history.pushState)
const originalPushState = history.pushState;
const originalReplaceState = history.replaceState;

function notificarCambioUrl() {
  setTimeout(() => {
    chrome.storage.sync.get(["temasPorDominio", "temaSeleccionado"], (resultado) => {
      const host = obtenerHost();
      const temasPorDominio = resultado.temasPorDominio || {};
      const tema = temasPorDominio[host] || resultado.temaSeleccionado || "claro";
      aplicarTema(tema);
    });
  }, 0);
}

history.pushState = function (...args) {
  originalPushState.apply(this, args);
  notificarCambioUrl();
};

history.replaceState = function (...args) {
  originalReplaceState.apply(this, args);
  notificarCambioUrl();
};

window.addEventListener("popstate", notificarCambioUrl);
