#!/usr/bin/env python3
"""
PVR Provider Add-on - Radio Stations XMLTV Builder
--------------------------------------------------
Descarga la guía XMLTV configurada para emisoras de radio (stations_epg_url),
filtra las emisoras activas en stations.json, remapea channel -> onid y guarda caché.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

from datetime import datetime, timedelta
from pathlib import Path

import xbmcaddon
import xbmcvfs
from resources.modules.channels_epg import fetch_and_filter_xmltv, serialize_xmltv

ADDON = xbmcaddon.Addon()
DATA_DIR = Path(xbmcvfs.translatePath(ADDON.getAddonInfo("profile")))
CACHE_RADIO_XML = DATA_DIR / "stations_guide.xml"

DEFAULT_RADIO_EPG_URL = "https://www.tdtchannels.com/epg/TV.xml.gz"


# - --  ---   ------------------------------------------------------------
class StationsEPGBuilder:
    """Gestiona la descarga, filtrado y caché local de la guía EPG de radios."""

    def __init__(self, epg_map: dict[str, dict], cache_hours: int = 12) -> None:
        self.epg_map = epg_map
        self.cache_ttl = timedelta(hours=cache_hours)
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    def _is_cache_valid(self) -> bool:
        if not CACHE_RADIO_XML.is_file():
            return False
        mtime = datetime.fromtimestamp(CACHE_RADIO_XML.stat().st_mtime)
        return (datetime.now() - mtime) < self.cache_ttl

    def build(self, force_refresh: bool = False) -> str:
        if not force_refresh and self._is_cache_valid():
            return CACHE_RADIO_XML.read_text(encoding="utf-8")

        url = (
            ADDON.getSettingString("stations_epg_url").strip() or DEFAULT_RADIO_EPG_URL
        )
        ch_els, prog_els = fetch_and_filter_xmltv(url, self.epg_map, "EPG Radio")

        if prog_els:
            xmltv = serialize_xmltv(ch_els, prog_els)
            CACHE_RADIO_XML.write_text(xmltv, encoding="utf-8")
            return xmltv

        if CACHE_RADIO_XML.is_file():
            return CACHE_RADIO_XML.read_text(encoding="utf-8")

        return serialize_xmltv(ch_els, [])
