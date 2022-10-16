#!/usr/bin/env python3
"""
PVR Provider - Channels & Stations JSON Audit Utility
----------------------------------------------------
Analiza resources/sources/channels.json y resources/sources/stations.json para detectar:
  - Canales/emisoras sin UUID (onid) y generar uno nuevo
  - Canales/emisoras sin número de dial (LCN = 0)
  - Números de LCN duplicados
  - Streams activos sin identificador EPG configurado

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import uuid
from pathlib import Path

from resources.modules.channels import load_clean_json

SOURCES_DIR = Path(__file__).resolve().parent / "resources" / "sources"
CHANNELS_PATH = SOURCES_DIR / "channels.json"
STATIONS_PATH = SOURCES_DIR / "stations.json"


# - --  ---   ------------------------------------------------------------
def audit_tv_channels(channels: dict, global_lcns: set[int]) -> None:
    missing_uuids: dict[str, str] = {}
    duplicate_lcns: list[tuple[str, str, int]] = []
    missing_lcns: dict[str, list[str]] = {"sd": [], "hd": []}
    missing_epg: list[str] = []

    for name, data in channels.items():
        if not str(data.get("onid", "")).strip():
            missing_uuids[name] = uuid.uuid4().hex

        sd = data.get("stream", {}).get("sd", {})
        hd = data.get("stream", {}).get("hd", {})

        sd_lcn = int(sd.get("lcn") or 0)
        hd_lcn = int(hd.get("lcn") or 0)

        if sd_lcn == 0:
            missing_lcns["sd"].append(name)
        elif sd_lcn in global_lcns:
            duplicate_lcns.append((name, "SD", sd_lcn))
        else:
            global_lcns.add(sd_lcn)

        if hd_lcn == 0:
            missing_lcns["hd"].append(name)
        elif hd_lcn in global_lcns:
            duplicate_lcns.append((name, "HD", hd_lcn))
        else:
            global_lcns.add(hd_lcn)

        # Comprobar si tiene stream activo pero carece de ID de EPG
        has_stream = bool(
            str(sd.get("address", "")).strip() or str(hd.get("address", "")).strip()
        )
        epg_info = data.get("epg", {})
        has_epg = epg_info.get("id") not in (None, False, "") or epg_info.get(
            "fallback"
        ) not in (None, False, "")
        if has_stream and not has_epg:
            missing_epg.append(name)

    print(" [1] TELEVISIÓN (channels.json)")
    print(" ---------------------------------")
    print(f"  - Total de canales      | {len(channels)}")
    print(f"  - Canales sin UUID      | {len(missing_uuids)}")
    for name, new_uuid in missing_uuids.items():
        print(f"                          | {name} -> {new_uuid}")

    print(
        f"  - Canales sin LCN       | {len(missing_lcns['sd'])} SD, {len(missing_lcns['hd'])} HD"
    )
    for name in missing_lcns["sd"]:
        print(f"                     [SD] | {name}")
    for name in missing_lcns["hd"]:
        print(f"                     [HD] | {name}")

    print(f"  - LCN duplicados        | {len(duplicate_lcns)}")
    for name, quality, lcn in duplicate_lcns:
        print(f"                   [{quality}] | LCN {lcn} ({name})")

    print(f"  - Con stream sin EPG    | {len(missing_epg)}")
    for name in missing_epg:
        print(f"                          | {name}")
    print()


# - --  ---   ------------------------------------------------------------
def audit_radio_stations(stations: dict, global_lcns: set[int]) -> None:
    missing_uuids: dict[str, str] = {}
    duplicate_lcns: list[tuple[str, int]] = []
    missing_lcns: list[str] = []
    missing_epg: list[str] = []

    for name, data in stations.items():
        if not str(data.get("onid", "")).strip():
            missing_uuids[name] = uuid.uuid4().hex

        lcn = int(data.get("lcn") or 0)
        if lcn == 0:
            missing_lcns.append(name)
        elif lcn in global_lcns:
            duplicate_lcns.append((name, lcn))
        else:
            global_lcns.add(lcn)

        has_stream = bool(str(data.get("stream", "")).strip())
        epg_info = data.get("epg", {})
        has_epg = isinstance(epg_info, dict) and (
            epg_info.get("id") not in (None, False, "")
            or epg_info.get("fallback") not in (None, False, "")
        )
        if has_stream and not has_epg:
            missing_epg.append(name)

    print(" [2] RADIO (stations.json)")
    print(" ---------------------------------")
    print(f"  - Total de emisoras     | {len(stations)}")
    print(f"  - Emisoras sin UUID     | {len(missing_uuids)}")
    for name, new_uuid in missing_uuids.items():
        print(f"                          | {name} -> {new_uuid}")

    print(f"  - Emisoras sin LCN      | {len(missing_lcns)}")
    for name in missing_lcns:
        print(f"                          | {name}")

    print(f"  - LCN duplicados        | {len(duplicate_lcns)}")
    for name, lcn in duplicate_lcns:
        print(f"                          | LCN {lcn} ({name})")

    print(f"  - Con stream sin EPG    | {len(missing_epg)}")
    for name in missing_epg:
        print(f"                          | {name}")
    print()


# - --  ---   ------------------------------------------------------------
def main() -> None:
    print("=========================================")
    print(" PVR Provider - Auditoría de Catálogos")
    print("=========================================\n")

    global_lcns: set[int] = set()

    if CHANNELS_PATH.is_file():
        channels = load_clean_json(CHANNELS_PATH)
        audit_tv_channels(channels, global_lcns)
    else:
        print(f"[AVISO] No se encontró {CHANNELS_PATH}\n")

    if STATIONS_PATH.is_file():
        stations = load_clean_json(STATIONS_PATH)
        audit_radio_stations(stations, global_lcns)
    else:
        print(f"[AVISO] No se encontró {STATIONS_PATH}\n")


# - --  ---   ------------------------------------------------------------
if __name__ == "__main__":
    main()
