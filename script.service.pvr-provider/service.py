#!/usr/bin/env python3
"""
PVR Provider Add-on - Local HTTP Service
----------------------------------------
Sirve de forma concurrente y no bloqueante:
  - /channels.m3u       -> Listado M3U de canales de TV
  - /stations.m3u       -> Listado M3U de emisoras de radio
  - /guide.xml          -> Guía EPG XMLTV unificada (TV + Radio) para PVR IPTV Simple
  - /channels-guide.xml -> Guía EPG XMLTV solo de TV
  - /stations-guide.xml -> Guía EPG XMLTV solo de Radio

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import threading
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import xbmc
import xbmcaddon
from resources.modules.channels import ChannelsBuilder
from resources.modules.channels_epg import ChannelsEPGBuilder, serialize_xmltv
from resources.modules.stations import StationsBuilder
from resources.modules.stations_epg import StationsEPGBuilder

ADDON = xbmcaddon.Addon()
ADDON_NAME = ADDON.getAddonInfo("name")


# - --  ---   ------------------------------------------------------------
def merge_xmltv(tv_xml: str, radio_xml: str) -> str:
    """Combina las guías XMLTV de TV y Radio en un único documento XMLTV válido."""
    channels: list[ET.Element] = []
    programmes: list[ET.Element] = []

    for raw in (tv_xml, radio_xml):
        if not raw.strip():
            continue
        try:
            root = ET.fromstring(raw.encode("utf-8"))
            channels.extend(root.findall("channel"))
            programmes.extend(root.findall("programme"))
        except ET.ParseError:
            continue

    return serialize_xmltv(channels, programmes)


# - --  ---   ------------------------------------------------------------
class PVRRequestHandler(BaseHTTPRequestHandler):
    """Manejador HTTP para PVR IPTV Simple Client."""

    channels_m3u: str = ""
    stations_m3u: str = ""
    channels_guide_xml: str = ""
    stations_guide_xml: str = ""
    merged_guide_xml: str = ""

    def do_GET(self) -> None:
        routes = {
            "/channels.m3u": (self.channels_m3u, "audio/x-mpegurl; charset=utf-8"),
            "/stations.m3u": (self.stations_m3u, "audio/x-mpegurl; charset=utf-8"),
            "/guide.xml": (self.merged_guide_xml, "application/xml; charset=utf-8"),
            "/channels-guide.xml": (
                self.channels_guide_xml,
                "application/xml; charset=utf-8",
            ),
            "/stations-guide.xml": (
                self.stations_guide_xml,
                "application/xml; charset=utf-8",
            ),
        }

        if self.path not in routes:
            self.send_error(404, f"Not Found: {self.path}")
            return

        payload, content_type = routes[self.path]
        body = payload.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        xbmc.log(f"[{ADDON_NAME}] HTTP: {format % args}", xbmc.LOGDEBUG)


# - --  ---   ------------------------------------------------------------
def run() -> None:
    port = ADDON.getSettingInt("http_port") or 8089

    tv_data = ChannelsBuilder().build()
    radio_data = StationsBuilder().build()

    tv_xml = ChannelsEPGBuilder(tv_data["epg_map"]).build()
    radio_xml = StationsEPGBuilder(radio_data["epg_map"]).build()

    PVRRequestHandler.channels_m3u = tv_data["m3u"]
    PVRRequestHandler.stations_m3u = radio_data["m3u"]
    PVRRequestHandler.channels_guide_xml = tv_xml
    PVRRequestHandler.stations_guide_xml = radio_xml
    PVRRequestHandler.merged_guide_xml = merge_xmltv(tv_xml, radio_xml)

    server = ThreadingHTTPServer(("127.0.0.1", port), PVRRequestHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    xbmc.log(
        f"[{ADDON_NAME}] Servidor HTTP activo en http://127.0.0.1:{port}/", xbmc.LOGINFO
    )

    monitor = xbmc.Monitor()
    while not monitor.abortRequested():
        if monitor.waitForAbort(5):
            break

    server.shutdown()
    server.server_close()
    xbmc.log(f"[{ADDON_NAME}] Servidor HTTP detenido correctamente.", xbmc.LOGINFO)


# - --  ---   ------------------------------------------------------------
if __name__ == "__main__":
    run()
