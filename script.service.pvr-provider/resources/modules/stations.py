#!/usr/bin/env python3
"""
PVR Provider Add-on - Radio Stations M3U & EPG Map Builder
----------------------------------------------------------
Lee resources/sources/stations.json, genera la lista M3U de emisoras
ordenada por LCN (radio="true") y extrae el mapa EPG de radios.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

from pathlib import Path

from resources.modules.channels import load_clean_json

SOURCES_DIR = Path(__file__).resolve().parents[1] / "sources"
STATIONS_FILE = SOURCES_DIR / "stations.json"


# - --  ---   ------------------------------------------------------------
class StationsBuilder:
    """Construye la lista M3U de emisoras de radio y su mapa de mapeo EPG."""

    def __init__(self, stations_path: Path = STATIONS_FILE) -> None:
        self.stations_path = stations_path
        self.entries_by_lcn: dict[int, str] = {}
        self.epg_map: dict[str, dict] = {}

    def build(self) -> dict:
        stations = load_clean_json(self.stations_path)
        self.entries_by_lcn.clear()
        self.epg_map.clear()

        for name, data in stations.items():
            stream_url = str(data.get("stream", "")).strip()
            if not stream_url:
                continue

            onid = str(data.get("onid", "")).strip()
            group = data.get("group", "Radio")
            logo = str(data.get("logo", "")).strip()
            lcn = int(data.get("lcn") or 9999)
            tvg_name = name.replace(" ", "_").lower()

            self.entries_by_lcn[lcn] = (
                f'#EXTINF:-1 tvg-id="{onid}" tvg-name="{tvg_name}" '
                f'tvg-logo="{logo}" group-title="{group}" radio="true",{name}\n'
                f"{stream_url}\n"
            )

            epg_info = data.get("epg", {})
            if isinstance(epg_info, dict):
                raw_id = epg_info.get("id")
                raw_fallback = epg_info.get("fallback")
                epg_key = ""
                if raw_id not in (None, False, ""):
                    epg_key = str(raw_id).strip()
                elif raw_fallback not in (None, False, ""):
                    epg_key = str(raw_fallback).strip()

                if epg_key and onid:
                    self.epg_map[epg_key] = {
                        "onid": onid,
                        "name": [name],
                        "legend": data.get("legend", ""),
                    }

        lines = ["#EXTM3U\n"]
        for lcn in sorted(self.entries_by_lcn.keys()):
            lines.append(self.entries_by_lcn[lcn])

        return {
            "m3u": "".join(lines),
            "epg_map": self.epg_map,
        }
