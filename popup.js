const TEMAS = [
  { id: "claro", nombre: "Claro" },
  { id: "oscuro", nombre: "Oscuro" },
  { id: "sepia", nombre: "Sepia" },
  { id: "alto-contraste", nombre: "Alto contraste" }
];

const contenedor = document.getElementById("lista-temas");

// Carga el tema guardado
chrome.storage.sync.get("temaSeleccionado", (resultado) => {
  const temaActual = resultado.temaSeleccionado || "claro";
  render(temaActual);
});

function render(temaActual) {
  contenedor.innerHTML = "";

  TEMAS.forEach((tema) => {
    const div = document.createElement("div");
    div.className = `tema ${tema.id} ${tema.id === temaActual ? "seleccionado" : ""}`;
    div.innerHTML = `
      <input type="radio" name="tema" value="${tema.id}" ${tema.id === temaActual ? "checked" : ""}>
      <div class="muestra"></div>
      <label>${tema.nombre}</label>
    `;

    div.addEventListener("click", () => {
      seleccionarTema(tema.id);
    });

    contenedor.appendChild(div);
  });
}

function seleccionarTema(id) {
  const host = window.location.hostname;

  // Guarda la preferencia global y también por dominio actual
  chrome.storage.sync.set({ temaSeleccionado: id }, () => {
    chrome.storage.sync.get("temasPorDominio", (resultado) => {
      const temasPorDominio = resultado.temasPorDominio || {};
      temasPorDominio[host] = id;
      chrome.storage.sync.set({ temasPorDominio: temasPorDominio }, () => {
        render(id);

        // Aplica el tema en todas las pestañas del mismo dominio
        chrome.tabs.query({}, (pestañas) => {
          pestañas.forEach((pestaña) => {
            if (!pestaña.url) return;
            try {
              const pestañaHost = new URL(pestaña.url).hostname;
              if (pestañaHost === host) {
                chrome.tabs.sendMessage(pestaña.id, {
                  accion: "cambiarTema",
                  tema: id
                }, (respuesta) => {
                  if (chrome.runtime.lastError) {
                    // Páginas de Chrome o sin content script: ignorar
                  }
                });
              }
            } catch (e) {
              // Ignorar URLs inválidas
            }
          });
        });
      });
    });
  });
}

// ---------- Persistencia: exportar / importar / restablecer ----------

const mensaje = document.getElementById("mensaje");

function mostrarMensaje(texto, tipo = "info") {
  mensaje.textContent = texto;
  mensaje.className = `mensaje-${tipo}`;
  setTimeout(() => { mensaje.textContent = ""; mensaje.className = ""; }, 4000);
}

// Exportar toda la configuración a un archivo JSON
document.getElementById("btn-exportar").addEventListener("click", () => {
  chrome.storage.sync.get(null, (resultado) => {
    if (chrome.runtime.lastError) {
      mostrarMensaje("Error al leer la configuración", "error");
      return;
    }

    const exportar = {
      version: 1,
      fechaExportacion: new Date().toISOString(),
      temaSeleccionado: resultado.temaSeleccionado || "claro",
      temasPorDominio: resultado.temasPorDominio || {},
    };

    const blob = new Blob([JSON.stringify(exportar, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);

    chrome.downloads.download({
      url: url,
      filename: `mi-tema-configuracion-${new Date().toISOString().slice(0, 10)}.json`,
      saveAs: true,
    }, () => {
      URL.revokeObjectURL(url);
      if (chrome.runtime.lastError) {
        mostrarMensaje("Error al descargar el archivo", "error");
      } else {
        mostrarMensaje("Configuración exportada correctamente", "exito");
      }
    });
  });
});

// Importar configuración desde un archivo JSON
document.getElementById("btn-importar").addEventListener("click", () => {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = ".json";
  input.onchange = (e) => {
    const archivo = e.target.files[0];
    if (!archivo) return;

    const lector = new FileReader();
    lector.onload = (evento) => {
      try {
        const datos = JSON.parse(evento.target.result);

        if (!datos || typeof datos !== "object") {
          mostrarMensaje("Archivo de configuración inválido", "error");
          return;
        }

        const guardar = {};

        if (datos.temaSeleccionado) {
          guardar.temaSeleccionado = datos.temaSeleccionado;
        }

        if (datos.temasPorDominio && typeof datos.temasPorDominio === "object") {
          guardar.temasPorDominio = datos.temasPorDominio;
        }

        chrome.storage.sync.set(guardar, () => {
          if (chrome.runtime.lastError) {
            mostrarMensaje("Error al importar la configuración", "error");
          } else {
            mostrarMensaje("Configuración importada correctamente", "exito");
            // Recargar la vista del popup
            const temaActual = guardar.temaSeleccionado || "claro";
            render(temaActual);
          }
        });
      } catch (err) {
        mostrarMensaje("No se pudo leer el archivo JSON", "error");
      }
    };
    lector.readAsText(archivo);
  };
  input.click();
});

// Restablecer configuración a valores predeterminados
document.getElementById("btn-restablecer").addEventListener("click", () => {
  if (!confirm("¿Restablecer todos los temas a los valores predeterminados? Se perderán las preferencias guardadas.")) {
    return;
  }

  chrome.storage.sync.clear(() => {
    if (chrome.runtime.lastError) {
      mostrarMensaje("Error al restablecer la configuración", "error");
      return;
    }

    chrome.storage.sync.set({ temaSeleccionado: "claro" }, () => {
      mostrarMensaje("Configuración restablecida a predeterminados", "exito");
      render("claro");
    });
  });
});
