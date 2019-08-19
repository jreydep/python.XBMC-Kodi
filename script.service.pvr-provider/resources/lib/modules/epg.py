#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - EPG Controller & XMLTV Builder (Python 2.7)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import os
import threading
from datetime import datetime, timedelta
from xml.sax.saxutils import escape

import requests
import xbmc
import xbmcaddon
from resources.lib.modules import mediadata, workers

ADDON = xbmcaddon.Addon()
PROFILE_DIR = xbmc.translatePath(ADDON.getAddonInfo("profile")).decode("utf-8")
CACHE_FILE = os.path.join(PROFILE_DIR, "guide.xml")


# - --  ---   ------------------------------------------------------------
class reclaim(object):
    """
    Controlador principal para descargar la guía EPG desde MediaData.tv
    mediante hilos concurrentes, cachearla en disco y servirla en XMLTV.
    """

    def __init__(self, ids, cache_days=3):
        self.channels = ids
        self.cache_days = cache_days
        self.update = []
        self.threads = []
        self.programs = []
        self._lock = threading.Lock()
        self.xmltv = ""

        if not os.path.exists(PROFILE_DIR):
            os.makedirs(PROFILE_DIR)

    def append_programs(self, items):
        """Añade programas descargados de forma segura desde múltiples hilos."""
        with self._lock:
            self.programs.extend(items)

    def _is_cache_valid(self):
        if not os.path.isfile(CACHE_FILE):
            return False
        mtime = datetime.fromtimestamp(os.path.getmtime(CACHE_FILE))
        return (datetime.now() - mtime) < timedelta(days=self.cache_days)

    def run(self):
        """Actualiza la EPG si la caché ha caducado o devuelve el XMLTV almacenado."""
        if self._is_cache_valid():
            with open(CACHE_FILE, "r") as fp:
                self.xmltv = fp.read().decode("utf-8")
            return self.xmltv

        self.update = self.fetch(headers=mediadata.DEFAULT_HEADERS)

        if self.update:
            for channel_id, info in self.channels.items():
                onid = info.get("onid", "")
                for date_hash, _human_date in self.update:
                    worker = mediadata.epg(self, channel_id, date_hash, onid)
                    self.threads.append(workers.Thread(worker))

            xbmc.log(
                "[PVR Provider] Lanzando %d hilos EPG..." % len(self.threads),
                xbmc.LOGINFO,
            )
            for t in self.threads:
                t.start()
            for t in self.threads:
                t.join()

        self.xmltv = self._build_xmltv()

        if self.programs or not os.path.isfile(CACHE_FILE):
            with open(CACHE_FILE, "w") as fp:
                fp.write(self.xmltv.encode("utf-8"))
        elif os.path.isfile(CACHE_FILE):
            with open(CACHE_FILE, "r") as fp:
                self.xmltv = fp.read().decode("utf-8")

        return self.xmltv

    def fetch(self, headers):
        """Obtiene el índice de hashes diarios desde MediaData.tv."""
        hashes = []
        try:
            response = requests.get("http://mediadata.tv", headers=headers, timeout=10)
            if response.status_code == 200:
                response.encoding = "utf-8"
                results = response.json()

                for key in sorted(results.keys()):
                    if key.startswith("data") and isinstance(results[key], basestring):
                        temp = [h.strip() for h in results[key].split(",") if h.strip()]
                        for idx, item in enumerate(temp):
                            human_date = unicode(
                                (datetime.now() + timedelta(days=idx)).date()
                            )
                            hashes.append([item, human_date])
        except Exception as exc:
            xbmc.log(
                "[PVR Provider] No se pudo conectar con MediaData.tv: %s" % str(exc),
                xbmc.LOGWARNING,
            )

        return hashes

    def _build_xmltv(self):
        """Serializa los canales y programas al formato estándar XMLTV."""
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>\n',
            '<tv generator-info-name="PVR Provider (MediaData.tv)">\n',
        ]

        for info in self.channels.values():
            onid = info.get("onid", "")
            names = info.get("name", [])
            if onid and names:
                lines.append('  <channel id="%s">\n' % escape(onid))
                for display_name in names:
                    lines.append(
                        "    <display-name>%s</display-name>\n"
                        % escape(unicode(display_name))
                    )
                lines.append("  </channel>\n")

        for prog in self.programs:
            lines.append(
                '  <programme start="%s" stop="%s" channel="%s">\n'
                % (
                    escape(unicode(prog["start"])),
                    escape(unicode(prog["stop"])),
                    escape(unicode(prog["channel"])),
                )
            )
            lines.append(
                '    <title lang="es">%s</title>\n' % escape(unicode(prog["title"]))
            )
            if prog.get("desc"):
                lines.append(
                    '    <desc lang="es">%s</desc>\n' % escape(unicode(prog["desc"]))
                )
            lines.append("  </programme>\n")

        lines.append("</tv>\n")
        return "".join(lines)
