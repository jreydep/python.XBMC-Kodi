#!/usr/bin/env python3
"""
PVR Provider Add-on - TV Channels XMLTV Builder
-----------------------------------------------
Descarga la guía XMLTV configurada para TV (channels_epg_url), filtra los
canales activos en channels.json, remapea channel -> onid y guarda caché.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import gzip
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import requests
import xbmc
import xbmcaddon
import xbmcvfs

ADDON = xbmcaddon.Addon()
DATA_DIR = Path(xbmcvfs.translatePath(ADDON.getAddonInfo("profile")))
CACHE_TV_XML = DATA_DIR / "channels_guide.xml"

DEFAULT_TV_EPG_URL = "https://www.open-epg.com/files/spain.xml.gz"
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}


# - --  ---   ------------------------------------------------------------
def fetch_and_filter_xmltv(
    source_url: str, epg_map: dict[str, dict], label: str
) -> tuple[list[ET.Element], list[ET.Element]]:
    """
    Descarga un XMLTV (.xml o .xml.gz), filtra los canales presentes en epg_map
    y devuelve (lista_elementos_channel, lista_elementos_programme) remapeados al onid.
    """
    normalized_map = {k.lower(): v for k, v in epg_map.items() if k}
    if not normalized_map or not source_url:
        return [], []

    try:
        response = requests.get(source_url, headers=DEFAULT_HEADERS, timeout=25)
        if response.status_code != 200:
            xbmc.log(
                f"[PVR Provider] {label}: HTTP {response.status_code} en {source_url}",
                xbmc.LOGWARNING,
            )
            return [], []

        raw_bytes = response.content
        if source_url.endswith(".gz") or raw_bytes[:2] == b"\x1f\x8b":
            raw_bytes = gzip.decompress(raw_bytes)

        source_root = ET.fromstring(raw_bytes)
    except Exception as exc:
        xbmc.log(
            f"[PVR Provider] {label}: error procesando XMLTV: {exc}", xbmc.LOGWARNING
        )
        return [], []

    channel_elements: list[ET.Element] = []
    for info in normalized_map.values():
        onid = info.get("onid", "")
        names = info.get("name", [])
        if not onid or not names:
            continue

        ch_el = ET.Element("channel", {"id": onid})
        for display_name in names:
            dn_el = ET.SubElement(ch_el, "display-name")
            dn_el.text = display_name
        channel_elements.append(ch_el)

    programme_elements: list[ET.Element] = []
    for prog in source_root.findall("programme"):
        ext_id = (prog.attrib.get("channel") or "").strip().lower()
        if ext_id not in normalized_map:
            continue

        prog.set("channel", normalized_map[ext_id]["onid"])
        programme_elements.append(prog)

    xbmc.log(
        f"[PVR Provider] {label}: {len(programme_elements)} eventos para {len(channel_elements)} canales.",
        xbmc.LOGINFO,
    )
    return channel_elements, programme_elements


# - --  ---   ------------------------------------------------------------
def serialize_xmltv(channels: list[ET.Element], programmes: list[ET.Element]) -> str:
    """Serializa las listas de elementos <channel> y <programme> a una cadena XMLTV."""
    root = ET.Element("tv", {"generator-info-name": "PVR Provider"})
    for ch in channels:
        root.append(ch)
    for prog in programmes:
        root.append(prog)

    ET.indent(root, space="  ")
    xml_body = ET.tostring(root, encoding="unicode")
    return f'<?xml version="1.0" encoding="UTF-8"?>\n{xml_body}\n'


# - --  ---   ------------------------------------------------------------
class ChannelsEPGBuilder:
    """Gestiona la descarga, filtrado y caché local de la guía EPG de televisión."""

    def __init__(self, epg_map: dict[str, dict], cache_hours: int = 12) -> None:
        self.epg_map = epg_map
        self.cache_ttl = timedelta(hours=cache_hours)
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def _is_cache_valid(self) -> bool:
        if not CACHE_TV_XML.is_file():
            return False
        mtime = datetime.fromtimestamp(CACHE_TV_XML.stat().st_mtime)
        return (datetime.now() - mtime) < self.cache_ttl

    def build(self, force_refresh: bool = False) -> str:
        if not force_refresh and self._is_cache_valid():
            return CACHE_TV_XML.read_text(encoding="utf-8")

        url = ADDON.getSettingString("channels_epg_url").strip() or DEFAULT_TV_EPG_URL
        ch_els, prog_els = fetch_and_filter_xmltv(url, self.epg_map, "EPG TV")

        if prog_els:
            xmltv = serialize_xmltv(ch_els, prog_els)
            CACHE_TV_XML.write_text(xmltv, encoding="utf-8")
            return xmltv

        if CACHE_TV_XML.is_file():
            return CACHE_TV_XML.read_text(encoding="utf-8")

        return serialize_xmltv(ch_els, [])
