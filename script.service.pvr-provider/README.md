# script.service.pvr-provider (PVR Provider)

Servicio en segundo plano para **Kodi (Python 3 / Kodi 19–21+)** que actúa como _backend_ HTTP local para **PVR IPTV Simple Client**, generando de forma automática y ordenada por dial (LCN):

- Listado M3U de canales de televisión (`/channels.m3u`).
- Listado M3U de emisoras de radio (`/stations.m3u` con etiqueta `radio="true"`).
- Guía de programación XMLTV unificada (`/guide.xml`) combinando fuentes externas independientes para televisión (**Open-EPG**) y radio (**TDTChannels**), remapeando sus identificadores externos al `onid` interno de cada canal.

## Arquitectura del addon

```text
script.service.pvr-provider/
├── addon.xml                         # Manifiesto del servicio (xbmc.python 3.0.1)
├── service.py                        # Servidor HTTP local multihilo no bloqueante
├── utility.py                        # Utilidad CLI para auditar UUIDs y LCN duplicados
└── resources/
    ├── settings.xml                  # Configuración de puerto HTTP y URLs XMLTV (TV / Radio)
    ├── modules/
    │   ├── channels.py               # Construye /channels.m3u y el mapa EPG desde channels.json
    │   ├── channels_epg.py           # Descarga, filtra y cachea la guía XMLTV de TV
    │   ├── stations.py               # Construye /stations.m3u y el mapa EPG desde stations.json
    │   └── stations_epg.py           # Descarga, filtra y cachea la guía XMLTV de Radio
    └── sources/
        ├── channels.json             # Catálogo maestro de televisión (onid, LCN, streams, epg)
        └── stations.json             # Catálogo maestro de radio (onid, LCN, stream, epg)
```

## Endpoints HTTP disponibles

Por defecto el servicio escucha en `http://127.0.0` (configurable en los ajustes del addon):

| Endpoint         | Contenido                                                            |
| :--------------- | :------------------------------------------------------------------- |
| `http://127.0.0` | Lista M3U de canales de televisión ordenada por LCN.                 |
| `http://127.0.0` | Lista M3U de emisoras de radio (`radio="true"`).                     |
| `http://127.0.0` | Guía XMLTV unificada (TV + Radio) lista para PVR IPTV Simple Client. |
| `http://127.0.0` | Guía XMLTV filtrada únicamente para televisión.                      |
| `http://127.0.0` | Guía XMLTV filtrada únicamente para radio.                           |

## Configuración en Kodi

1. Instala el addon comprimido en `.zip` desde **Ajustes -> Add-ons -> Instalar desde un archivo .zip**.
2. Entra en **PVR IPTV Simple Client -> Configurar**:
   - **General -> Ubicación:** `Ruta remota (dirección de Internet)` -> `http://127.0.0` (o `/stations.m3u` en una segunda instancia para radio).
   - **EPG -> Ubicación:** `Ruta remota (dirección de Internet)` -> `http://127.0.0`.

## Utilidad de auditoría (`utility.py`)

Incluye un script de consola independiente para verificar la integridad de `channels.json` antes de desplegar cambios:

```bash
python3 utility.py
```

Detecta canales sin `onid` (generando un UUID v4 sugerido), canales sin número de dial (`lcn = 0`) y números de LCN duplicados entre streams SD y HD.

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
