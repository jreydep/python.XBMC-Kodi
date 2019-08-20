#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - Local HTTP Service (Python 2.7 / Kodi 13-18 Leia)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import threading

import xbmc
import xbmcaddon
from BaseHTTPServer import BaseHTTPRequestHandler, HTTPServer
from resources.lib.modules import channels, epg, stations

ADDON = xbmcaddon.Addon()
ADDON_NAME = ADDON.getAddonInfo("name")


# - --  ---   ------------------------------------------------------------
class pvrProvider(BaseHTTPRequestHandler):
    """
    Manejador HTTP requerido por PVR IPTV Simple Client para servir
    /channels.m3u y /guide.xml en local.
    """

    m3u_content = ""
    stations_content = ""
    guide_content = ""

    def do_GET(self):
        if self.path == "/channels.m3u":
            mimetype = "text/plain; charset=utf-8"
            response = self.m3u_content
        elif self.path == "/stations.m3u":
            mimetype = "text/plain; charset=utf-8"
            response = self.stations_content
        elif self.path in ("/guide.xml", "/guide.m3u"):
            mimetype = "text/xml; charset=utf-8"
            response = self.guide_content
        else:
            self.send_error(404, "File Not Found: %s" % self.path)
            return

        body = response.encode("utf-8") if isinstance(response, unicode) else response
        self.send_response(200)
        self.send_header("Content-type", mimetype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        xbmc.log("[%s] HTTP: %s" % (ADDON_NAME, format % args), xbmc.LOGDEBUG)


# - --  ---   ------------------------------------------------------------
def run():
    port = int(ADDON.getSetting("http_port") or 8089)
    cache_days = int(ADDON.getSetting("cache_days") or 3)

    wrapper = channels.reclaim().payload()
    pvrProvider.m3u_content = wrapper["streams"]
    pvrProvider.stations_content = stations.reclaim().payload()
    pvrProvider.guide_content = epg.reclaim(
        wrapper["epg_ids"], cache_days=cache_days
    ).run()

    server = HTTPServer(("127.0.0.1", port), pvrProvider)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()

    xbmc.log(
        "[%s] Servidor HTTP iniciado en http://127.0.0.1:%d/" % (ADDON_NAME, port),
        xbmc.LOGINFO,
    )

    monitor = xbmc.Monitor()
    while not monitor.abortRequested():
        if monitor.waitForAbort(5):
            break

    server.shutdown()
    server.server_close()
    xbmc.log("[%s] Servidor HTTP detenido correctamente." % ADDON_NAME, xbmc.LOGINFO)


# - --  ---   ------------------------------------------------------------
if __name__ == "__main__":
    run()
