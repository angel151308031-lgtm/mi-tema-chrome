# Mi Tema Personalizado (`v1.1`)

Extensión de Chrome (Manifest V3) para inyectar temas de color personalizados en cualquier página web.

## Temas disponibles

| Tema | Fondo | Texto | Superficie | Acento |
| --- | :---: | :---: | :---: | :---: |
| Claro (`claro`) | `#ffffff` | `#000000` | `#f5f5f5` | `#007bff` |
| Oscuro (`oscuro`) | `#121212` | `#e0e0e0` | `#1e1e1e` | `#bb86fc` |
| Sepia (`sepia`) | `#f4ecd8` | `#5c4033` | `#e6d8c3` | `#8d6e63` |
| Alto contraste (`alto-contraste`) | `#000000` | `#ffff00` | `#000000` | `#00ff00` |

## Características

- **Persistencia sincronizada (`chrome.storage.sync`)**: guarda tanto la preferencia global como el tema por dominio.
- **Soporte para navegación SPA**: detecta cambios de URL mediante `webNavigation`, `history.pushState`, `history.replaceState` y `popstate` para mantener el tema aplicado.
- **Respaldo de configuración**: permite exportar e importar preferencias en formato JSON y restablecer los valores predeterminados.
- **Íconos Yin-Yang claro/oscuro**: disponibles en `16`, `32`, `48` y `128` px y regenerables con `generar-iconos.py` (`Pillow` + `NumPy`).

## Instalación en Chrome

1. Clona o descarga este repositorio.
2. Abre `chrome://extensions` en Google Chrome.
3. Activa el **Modo de desarrollador** (esquina superior derecha).
4. Haz clic en **Cargar descomprimida** y selecciona la carpeta del proyecto.

## Regenerar íconos

```bash
python generar-iconos.py
```

Requiere `Pillow` y `NumPy`.

## Estructura del proyecto

- `manifest.json`: configuración Manifest V3, permisos (`activeTab`, `storage`, `webNavigation`, `downloads`) e íconos (`16`, `32`, `48`, `128`).
- `background.js`: service worker que gestiona los temas por dominio y notifica a las pestañas al navegar.
- `content.js`: aplica el tema en la página y escucha cambios de navegación en SPAs.
- `themes.css`: definición de variables y estilos para los 4 temas.
- `popup.html` / `popup.js`: selector de temas y acciones de exportar, importar y restablecer.
- `generar-iconos.py`: script SDF + supersampling para generar los íconos en `icons/`.
- `icons/`: íconos PNG en `16`, `32`, `48` y `128` px.
