# script.service.pvr-provider (PVR IPTV)

Servicio en segundo plano para **XBMC / Kodi** que actúa como _backend_ HTTP local para **PVR IPTV Simple Client**, sirviendo listas M3U de televisión y radio junto con una guía EPG en formato XMLTV. Requiere python 2.7.

## Instalación en Kodi

1. Comprime en un archivo `.zip` la carpeta **`script.service.pvr-provider`** (con `addon.xml` en el primer nivel).
2. En **Kodi**, accede a **Sistema -> Ajustes -> Add-ons -> Instalar desde un archivo .zip**.
3. Configura **PVR IPTV Simple Client** apuntando a:
   - **Ubicación de lista M3U:** `http://127.0.0` (o `/stations.m3u` para radio).
   - **Ubicación de EPG XMLTV:** `http://127.0.0`.

## Endpoints HTTP disponibles

Al iniciar sesión en Kodi, el servicio levanta un servidor HTTP local en `http://127.0.0` (configurable en los ajustes del addon):

| Endpoint         | Contenido                                                              |
| :--------------- | :--------------------------------------------------------------------- |
| `http://127.0.0` | Listado M3U de canales de televisión ordenado por LCN.                 |
| `http://127.0.0` | Listado M3U de emisoras de radio (`radio="true"`).                     |
| `http://127.0.0` | Guía EPG en formato XMLTV cacheada en `special://profile/addon_data/`. |

## Utilidad de auditoría (`utility.py`)

Incluye un script de consola para verificar la integridad de `resources/lib/sources/channels.json` antes de empaquetar el addon:

```bash
python utility.py
```

Detecta canales sin identificador `onid` (generando un UUID v1 sugerido), canales sin número de dial (`lcn = 0`) y números de LCN duplicados entre señales SD y HD.

## Estructura del addon

```text
script.service.pvr-provider/
├── addon.xml                         # Manifiesto del servicio (xbmc.python 2.14.0)
├── service.py                        # Servidor HTTP local (BaseHTTPServer) en hilo demonio
├── utility.py                        # Utilidad CLI (Python 2.7) para auditar channels.json y stations.json
└── resources/
    ├── settings.xml                  # Configuración de puerto HTTP y días de caché EPG
    └── lib/
        ├── modules/
        │   ├── channels.py           # Construye /channels.m3u ordenado por LCN y mapa EPG
        │   ├── stations.py           # Construye /stations.m3u de radios (radio="true")
        │   ├── epg.py                # Controlador multihilo, caché en disco y generador XMLTV
        │   ├── mediadata.py          # Grabber JSON diario para MediaData.tv
        │   └── workers.py            # Envoltorio de hilos concurrentes (threading.Thread)
        └── sources/
            ├── channels.json         # Catálogo maestro de televisión (onid, LCN, streams, epg)
            └── stations.json         # Catálogo maestro de emisoras de radio
```

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
