#!/usr/bin/env python3
"""
PVR Provider Add-on - TV Channels M3U Builder
---------------------------------------------
Lee resources/sources/channels.json, genera la lista M3U ordenada por LCN
(usando onid como tvg-id) y extrae el mapa de identificadores para Open-EPG.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import json
from pathlib import Path

SOURCES_DIR = Path(__file__).resolve().parents[1] / "sources"
CHANNELS_FILE = SOURCES_DIR / "channels.json"


# - --  ---   ------------------------------------------------------------
def load_clean_json(filepath: Path) -> dict:
    """Carga un JSON tolerando líneas comentadas con // al inicio."""
    lines = [
        line
        for line in filepath.read_text(encoding="utf-8").splitlines()
        if not line.lstrip().startswith("//")
    ]
    return json.loads("\n".join(lines))


# - --  ---   ------------------------------------------------------------
class ChannelsBuilder:
    """Construye la lista M3U de televisión y el diccionario de mapeo para Open-EPG."""

    def __init__(self, channels_path: Path = CHANNELS_FILE) -> None:
        self.channels_path = channels_path
        self.entries_by_lcn: dict[int, str] = {}
        self.epg_map: dict[str, dict] = {}

    def build(self) -> dict:
        channels = load_clean_json(self.channels_path)

        self.entries_by_lcn.clear()
        self.epg_map.clear()

        for name, data in channels.items():
            onid = str(data.get("onid", "")).strip()
            group = data.get("group", "Generales")
            tvg_base = name.replace(" ", "_").lower()

            sd = data.get("stream", {}).get("sd", {})
            hd = data.get("stream", {}).get("hd", {})

            if sd.get("address"):
                lcn = int(sd.get("lcn") or 9999)
                self.entries_by_lcn[lcn] = (
                    f'#EXTINF:-1 tvg-id="{onid}" tvg-name="{tvg_base}" '
                    f'tvg-logo="{sd.get("logo", "")}" group-title="{group}",{name}\n'
                    f"{sd['address']}\n"
                )

            if hd.get("address"):
                lcn = int(hd.get("lcn") or 9999)
                self.entries_by_lcn[lcn] = (
                    f'#EXTINF:-1 tvg-id="{onid}" tvg-name="{tvg_base}_hd" '
                    f'tvg-logo="{hd.get("logo", "")}" group-title="{group}",{name} HD\n'
                    f"{hd['address']}\n"
                )

            if sd.get("address") or hd.get("address"):
                epg_info = data.get("epg", {})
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
                        "name": [name, f"{name} HD"],
                        "legend": data.get("legend", ""),
                    }

        lines = ["#EXTM3U tvg-shift=0\n"]
        for lcn in sorted(self.entries_by_lcn.keys()):
            lines.append(self.entries_by_lcn[lcn])

        return {
            "m3u": "".join(lines),
            "epg_map": self.epg_map,
        }
