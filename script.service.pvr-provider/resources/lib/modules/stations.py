#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - Radio Stations M3U Builder (Python 2.7)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import json
import os

SOURCES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sources"))
STATIONS_FILE = os.path.join(SOURCES_DIR, "stations.json")


# - --  ---   ------------------------------------------------------------
class reclaim(object):
    """
    Parsea stations.json y construye el listado #EXTM3U de emisoras
    ordenado por LCN con radio="true" para PVR IPTV Simple Client.
    """

    def __init__(self, stations_path=STATIONS_FILE):
        self.stations_path = stations_path
        self.wrapper = {}
        self.storage = ["#EXTM3U\r\n"]
        self._payload = ""

        self.run()

    def run(self):
        if not os.path.isfile(self.stations_path):
            self._payload = "#EXTM3U\r\n"
            return

        # Limpia posibles comentarios // al inicio de línea antes de parsear JSON
        with open(self.stations_path, "r") as fp:
            clean_lines = [line for line in fp if not line.lstrip().startswith("//")]

        stations = json.loads("".join(clean_lines))

        for name, info in stations.items():
            stream_url = info.get("stream", "").strip()
            if not stream_url:
                continue

            onid = str(info.get("onid", ""))
            group = info.get("group", "Radio")
            logo = info.get("logo", "")
            lcn = int(info.get("lcn") or 9999)
            tvg_name = name.replace(" ", "_").lower()

            self.wrapper[lcn] = (
                '#EXTINF:-1 tvg-id="%s" tvg-name="%s" tvg-logo="%s" group-title="%s" radio="true",%s\n%s\n'
                % (onid, tvg_name, logo, group, name, stream_url)
            )

        for lcn in sorted(self.wrapper.keys()):
            self.storage.append(self.wrapper[lcn])

        self._payload = "".join(self.storage)

    def payload(self):
        """Devuelve la cadena M3U generada para las emisoras de radio."""
        return self._payload
