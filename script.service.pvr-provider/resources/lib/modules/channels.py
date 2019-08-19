#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - Channels M3U Builder (Python 2.7)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import json
import os

SOURCES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "sources"))
CHANNELS_FILE = os.path.join(SOURCES_DIR, "channels.json")


# - --  ---   ------------------------------------------------------------
class reclaim(object):
    """
    Parsea channels.json, construye el listado #EXTM3U ordenado por LCN
    y extrae los identificadores EPG para MediaData.tv.
    """

    def __init__(self, channels_path=CHANNELS_FILE):
        self.channels_path = channels_path
        self.wrapper = {}
        self.storage = ["#EXTM3U tvg-shift=0\r\n"]
        self.grabber = {}
        self._payload = {}

        self.run()

    def run(self):
        with open(self.channels_path, "r") as fp:
            channels = json.load(fp)

        for channel, info in channels.items():
            onid = info.get("onid", "")
            group = info.get("group", "Generales")
            tvg_name = channel.replace(" ", "_").lower()

            sd = info.get("stream", {}).get("sd", {})
            hd = info.get("stream", {}).get("hd", {})

            if sd.get("address"):
                lcn = int(sd.get("lcn") or 9999)
                self.wrapper[lcn] = (
                    '#EXTINF:-1 tvg-id="%s" tvg-name="%s" tvg-logo="%s" group-title="%s",%s\n%s\n'
                    % (
                        onid,
                        tvg_name,
                        sd.get("logo", ""),
                        group,
                        channel,
                        sd["address"],
                    )
                )

            if hd.get("address"):
                lcn = int(hd.get("lcn") or 9999)
                self.wrapper[lcn] = (
                    '#EXTINF:-1 tvg-id="%s" tvg-name="%s_hd" tvg-logo="%s" group-title="%s",%s HD\n%s\n'
                    % (
                        onid,
                        tvg_name,
                        hd.get("logo", ""),
                        group,
                        channel,
                        hd["address"],
                    )
                )

            if sd.get("address") or hd.get("address"):
                epg_info = info.get("epg", {})
                epg_id = (
                    epg_info.get("id")
                    if epg_info.get("id")
                    else epg_info.get("fallback")
                )
                if epg_id:
                    self.grabber[str(epg_id)] = {
                        "onid": onid,
                        "name": [channel, channel + " HD"],
                        "legend": info.get("legend", ""),
                    }

        for lcn in sorted(self.wrapper.keys()):
            self.storage.append(self.wrapper[lcn])

        self._payload = {"streams": "".join(self.storage), "epg_ids": self.grabber}

    def payload(self):
        """Devuelve el diccionario con el M3U generado y el mapa de IDs EPG."""
        return self._payload
