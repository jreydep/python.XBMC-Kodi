#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
PVR Provider Add-on - MediaData.tv Grabber (Python 2.7)
Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import requests
import xbmc

DEFAULT_HEADERS = {
    "user-agent": "Mozilla/5.0 (Windows NT 6.1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/41.0.2228.0 Safari/537.36"
}


# - --  ---   ------------------------------------------------------------
class epg(object):
    """
    Descarga la programación diaria de un canal desde MediaData.tv y la
    normaliza para su posterior ensamblaje en XMLTV.
    """

    def __init__(self, controller, channel_id, date_hash, onid):
        self.controller = controller
        self.channel = channel_id
        self.timedate = date_hash
        self.onid = onid

        self.charset = {"SPA": "es_ES", "GLG": "es_GA", "CAT": "es_CA", "EUS": "es_EU"}
        self.headers = DEFAULT_HEADERS
        self.url = "http://mediadata.tv" % (self.channel, self.timedate)

    def __call__(self):
        xbmc.log(
            "[PVR Provider] Solicitando EPG para canal %s (hash %s)"
            % (self.channel, self.timedate),
            xbmc.LOGDEBUG,
        )
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return

            response.encoding = "utf-8"
            data = response.json()
            items = data if isinstance(data, list) else data.get("programs", [])

            parsed = []
            for item in items:
                if not isinstance(item, dict):
                    continue
                start = item.get("start", "")
                stop = item.get("stop", "")
                title = item.get("title", "")
                desc = item.get("description") or item.get("desc") or ""

                if start and stop and title:
                    parsed.append(
                        {
                            "channel": self.onid,
                            "start": start,
                            "stop": stop,
                            "title": title,
                            "desc": desc,
                        }
                    )

            if parsed:
                self.controller.append_programs(parsed)
        except Exception as exc:
            xbmc.log(
                "[PVR Provider] Error en MediaData grabber (%s): %s"
                % (self.channel, str(exc)),
                xbmc.LOGDEBUG,
            )
