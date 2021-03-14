# python.XBMC-Kodi (Rama `leia` — Kodi 13–18 / Python 2.7)

> **Nota de versión:** Estás viendo la rama **`leia`**, que conserva la edición histórica en **Python 2.7** para dispositivos anclados en **Kodi 13 Gotham hasta Kodi 18 Leia** (`xbmc.python 2.14.0`).  
> Si utilizas **Kodi 19 Matrix, 20 Nexus o 21 Omega+** (Python 3), cambia a la rama **[`main`](../../tree/main)**.

Colección de servicios y utilidades desarrolladas originalmente entre 2014 y 2019 para **XBMC / Kodi**, para funcionar en instalaciones clásicas con Python 2.7.

## Estructura de la rama

```text
python.XBMC-Kodi/ (branch: leia)
├── script.service.cleaner/         # Limpiador automático de caché, paquetes y logs
├── script.service.pvr-provider/    # Backend HTTP local M3U + XMLTV (arquitectura MediaData.tv)
├── CODE_OF_CONDUCT.md
├── LICENSE
└── README.md
```

## Addons incluidos

### 1. `script.service.cleaner` (Cache Cleaner)

Servicio ligero que se ejecuta al iniciar sesión en Kodi para eliminar archivos residuales en `cache` y `temp`, paquetes `.zip` antiguos en `addons/packages` y registros de fallos (`kodi_crashlog` / `xbmc_crashlog`), manteniendo intacta la base de datos de carátulas (`Thumbnails`).

### 2. `script.service.pvr-provider` (PVR Provider)

Servidor HTTP local en segundo plano (`BaseHTTPServer` en hilo demonio) diseñado para alimentar **PVR IPTV Simple Client** a partir de catálogos estructurados en JSON (`channels.json` y `stations.json`):

- **`/channels.m3u`:** Listado de televisión ordenado por LCN y agrupado por categorías.
- **`/stations.m3u`:** Listado de emisoras de radio (`radio="true"`).
- **`/guide.xml`:** Guía EPG en formato XMLTV con caché local en disco y descarga multihilo (implementada originalmente para la API de `MediaData.tv`).
- **`utility.py`:** Herramienta CLI en Python 2.7 para auditar UUIDs faltantes, canales/emisoras sin dial asignado y LCN duplicados.

## Instalación en Kodi 13–18 Leia

1. Descarga esta rama desde **Code -> Download ZIP** (o comprime en un `.zip` individual la carpeta `script.service.cleaner` o `script.service.pvr-provider`, asegurándote de que `addon.xml` quede en el primer nivel del `.zip`).
2. En **Kodi**, ve a **Sistema -> Ajustes -> Add-ons -> Instalar desde un archivo .zip** y selecciona el paquete correspondiente.

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
