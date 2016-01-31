#!/usr/bin/python
# -*- coding: utf-8 -*-

"""
Cache Clean Service for Kodi (Legacy Kodi 13-18 Leia / Python 2.7)
-----------------------------------------------------------------
Based on the original XBMC script ("Xunity" community), restored and
bug-fixed for legacy Kodi installations still running Python 2.7.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import glob
import os
import shutil

import xbmc
import xbmcaddon

__addon__ = xbmcaddon.Addon()
__name__ = __addon__.getAddonInfo("name")
__icon__ = __addon__.getAddonInfo("icon")

# Rutas estándar de caché, temporales y datos residuales de addons en XBMC / Kodi 18.
# Formato: {indice: [usar_translatePath, ruta_base, subcarpeta]}
CACHE_TARGETS = {
    0: [True, "special://home", "cache"],
    1: [True, "special://home", "temp"],
    2: [False, "/private/var/mobile/Library/Caches/AppleTV/Video/", "Other"],
    3: [False, "/private/var/mobile/Library/Caches/AppleTV/Video/", "LocalAndRetal"],
    4: [True, "special://profile/addon_data/plugin.video.whatthefurk/cache", ""],
    5: [True, "special://profile/addon_data/plugin.video.4od/cache", ""],
    6: [
        True,
        "special://profile/addon_data/plugin.video.iplayer/iplayer_http_cache",
        "",
    ],
    7: [True, "special://profile/addon_data/script.module.simple.downloader", ""],
    8: [True, "special://profile/addon_data/plugin.video.itv/Images", ""],
}


# - --  ---   ------------------------------------------------------------
def notify(message, duration_ms=5000):
    """Muestra una notificación nativa en la interfaz de XBMC / Kodi."""
    xbmc.executebuiltin(
        "Notification(%s, %s, %d, %s)" % (__name__, message, duration_ms, __icon__)
    )


# - --  ---   ------------------------------------------------------------
def purge_directory_contents(target_path):
    """
    Elimina todos los archivos y subcarpetas dentro de target_path sin
    borrar el directorio raíz, devolviendo el número total de archivos borrados.
    """
    if not os.path.exists(target_path):
        return 0

    removed = 0
    for item in os.listdir(target_path):
        full_path = os.path.join(target_path, item)
        try:
            if os.path.isfile(full_path) or os.path.islink(full_path):
                os.unlink(full_path)
                removed += 1
            elif os.path.isdir(full_path):
                # Contabiliza los archivos internos antes de eliminar el árbol completo
                for _root, _dirs, files in os.walk(full_path):
                    removed += len(files)
                shutil.rmtree(full_path)
        except Exception as exc:
            xbmc.log(
                "[%s] No se pudo eliminar %s: %s" % (__name__, full_path, str(exc)),
                xbmc.LOGDEBUG,
            )

    return removed


# - --  ---   ------------------------------------------------------------
def clean_standard_cache():
    """Recorre y limpia las rutas de caché estándar y temporales configuradas."""
    total_removed = 0

    for _idx, folder in CACHE_TARGETS.items():
        if folder[0] is True:
            path = os.path.join(xbmc.translatePath(folder[1]), folder[2])
        else:
            path = os.path.join(folder[1], folder[2])

        total_removed += purge_directory_contents(path)

    notify("Eliminados %s archivos de la cache estandar" % str(total_removed))


# - --  ---   ------------------------------------------------------------
def clean_packages_cache():
    """Elimina los paquetes ZIP de addons descargados en special://home/addons/packages."""
    packages_dir = xbmc.translatePath(
        os.path.join("special://home/addons/packages", "")
    )
    try:
        removed = purge_directory_contents(packages_dir)
        notify("Eliminados %s paquetes de la cache" % str(removed))
    except Exception:
        notify("No se ha podido eliminar la cache de paquetes")


# - --  ---   ------------------------------------------------------------
def resolve_log_directory():
    """Determina la ruta del directorio de logs según la versión de XBMC/Kodi y plataforma."""
    version_number = int(xbmc.getInfoLabel("System.BuildVersion")[0:2])

    if version_number < 12:
        if xbmc.getCondVisibility("system.platform.osx"):
            if xbmc.getCondVisibility("system.platform.atv2"):
                return "/var/mobile/Library/Preferences"
            return os.path.join(os.path.expanduser("~"), "Library/Logs")
        if xbmc.getCondVisibility("system.platform.ios"):
            return "/var/mobile/Library/Preferences"
        if xbmc.getCondVisibility("system.platform.windows"):
            return xbmc.translatePath("special://home")
        if xbmc.getCondVisibility("system.platform.linux"):
            return xbmc.translatePath("special://home/temp")

    return xbmc.translatePath("special://logpath")


# - --  ---   ------------------------------------------------------------
def clean_crash_logs():
    """Localiza y elimina los registros de fallos antiguos (kodi_crashlog / xbmc_crashlog)."""
    log_path = resolve_log_directory()
    if not os.path.exists(log_path):
        return

    removed = 0
    for pattern in ("kodi_crashlog*.*", "xbmc_crashlog*.*"):
        for crash_file in glob.glob(os.path.join(log_path, pattern)):
            try:
                os.remove(crash_file)
                removed += 1
            except Exception as exc:
                xbmc.log(
                    "[%s] No se pudo eliminar log %s: %s"
                    % (__name__, crash_file, str(exc)),
                    xbmc.LOGDEBUG,
                )

    notify("Eliminados %s logs de errores" % str(removed))


# - --  ---   ------------------------------------------------------------
def run():
    """Punto de entrada del servicio al iniciar sesión en Kodi."""
    if __addon__.getSetting("cache") == "true":
        clean_standard_cache()

    if __addon__.getSetting("pckgs") == "true":
        clean_packages_cache()

    if __addon__.getSetting("crash") == "true":
        clean_crash_logs()


# - --  ---   ------------------------------------------------------------
if __name__ == "__main__":
    run()
