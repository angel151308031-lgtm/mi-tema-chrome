// Service worker: gestiona temas por dominio y avisa a las pestañas cuando cambia de página
chrome.runtime.onInstalled.addListener(() => {
  console.log("Mi Tema Personalizado instalado");
  chrome.storage.sync.set({ temaSeleccionado: "claro" });
});

// Obtener el dominio (host) de una URL
function obtenerHost(url) {
  try {
    return new URL(url).hostname;
  } catch (e) {
    return "";
  }
}

// Cuando el navegador se compromete con una nueva URL (navegación, recarga, SPA)
chrome.webNavigation.onCommitted.addListener((detalles) => {
  if (detalles.frameId !== 0) return; // solo el frame principal

  const host = obtenerHost(detalles.url);
  if (!host) return;

  // Leer el tema guardado para este dominio
  chrome.storage.sync.get(["temasPorDominio", "temaSeleccionado"], (resultado) => {
    const temasPorDominio = resultado.temasPorDominio || {};
    const tema = temasPorDominio[host] || resultado.temaSeleccionado || "claro";

    // Avisar al content script de esa pestaña para que aplique el tema del dominio
    chrome.tabs.sendMessage(detalles.tabId, {
      accion: "aplicarTemaDominio",
      host: host,
      tema: tema
    }, () => {
      // Ignorar errores si la pestaña no tiene content script (ej. páginas de Chrome)
      if (chrome.runtime.lastError) {
        console.log("No se pudo notificar a la pestaña:", chrome.runtime.lastError.message);
      }
    });
  });
});

// Cuando el popup (o cualquier script) pide guardar el tema para un dominio
chrome.runtime.onMessage.addListener((mensaje, remitente, enviarRespuesta) => {
  if (mensaje.accion === "guardarTemaDominio") {
    const { host, tema } = mensaje;
    chrome.storage.sync.get("temasPorDominio", (resultado) => {
      const temasPorDominio = resultado.temasPorDominio || {};
      temasPorDominio[host] = tema;
      chrome.storage.sync.set({ temasPorDominio: temasPorDominio }, () => {
        enviarRespuesta({ ok: true });
      });
    });
    return true; // mantener canal abierto para respuesta asíncrona
  }

  if (mensaje.accion === "obtenerTemaDominio") {
    const { host } = mensaje;
    chrome.storage.sync.get(["temasPorDominio", "temaSeleccionado"], (resultado) => {
      const temasPorDominio = resultado.temasPorDominio || {};
      const tema = temasPorDominio[host] || resultado.temaSeleccionado || "claro";
      enviarRespuesta({ tema: tema });
    });
    return true;
  }

  return false;
});
