#!/usr/bin/env python3
"""
Cache Clean Service for Kodi (Python 3 / Kodi 19+)
--------------------------------------------------
Based on the original XBMC script (v0.0.3), modernized for Kodi Omega/Nexus.

Author:  Worked <operador@gmail.com>
License: GNU General Public License v3.0
"""

import os
import shutil
from pathlib import Path

import xbmc
import xbmcaddon
import xbmcgui
import xbmcvfs

ADDON = xbmcaddon.Addon()
ADDON_NAME = ADDON.getAddonInfo("name")
ADDON_ICON = ADDON.getAddonInfo("icon")

# Rutas estándar de caché y temporales en Kodi moderno
CACHE_TARGETS = [
    (True, "special://home/cache"),
    (True, "special://temp"),
    (False, "/private/var/mobile/Library/Caches/AppleTV/Video/Other"),
    (False, "/private/var/mobile/Library/Caches/AppleTV/Video/LocalAndRetal"),
]


# - --  ---   ------------------------------------------------------------
def notify(message: str, duration_ms: int = 4000) -> None:
    """Muestra una notificación nativa en la interfaz de Kodi."""
    xbmcgui.Dialog().notification(ADDON_NAME, message, ADDON_ICON, duration_ms)


# - --  ---   ------------------------------------------------------------
def purge_directory_contents(target_path: Path) -> int:
    """Elimina archivos y subcarpetas dentro de target_path sin borrar la carpeta raíz."""
    if not target_path.is_dir():
        return 0

    removed = 0
    for item in target_path.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                item.unlink()
                removed += 1
            elif item.is_dir():
                removed += sum(1 for f in item.rglob("*") if f.is_file())
                shutil.rmtree(item)
        except OSError as exc:
            xbmc.log(f"[{ADDON_NAME}] No se pudo eliminar {item}: {exc}", xbmc.LOGDEBUG)

    return removed


# - --  ---   ------------------------------------------------------------
def clean_standard_cache() -> None:
    total_removed = 0
    for is_special, raw_path in CACHE_TARGETS:
        resolved = xbmcvfs.translatePath(raw_path) if is_special else raw_path
        total_removed += purge_directory_contents(Path(resolved))

    notify(f"Eliminados {total_removed} archivos de la caché estándar")


# - --  ---   ------------------------------------------------------------
def clean_packages_cache() -> None:
    packages_dir = Path(xbmcvfs.translatePath("special://home/addons/packages"))
    removed = purge_directory_contents(packages_dir)
    notify(f"Eliminados {removed} paquetes antiguos de addons")


# - --  ---   ------------------------------------------------------------
def clean_crash_logs() -> None:
    log_dir = Path(xbmcvfs.translatePath("special://logpath"))
    if not log_dir.is_dir():
        return

    removed = 0
    for pattern in ("kodi_crashlog*.*", "xbmc_crashlog*.*"):
        for crash_file in log_dir.glob(pattern):
            try:
                crash_file.unlink()
                removed += 1
            except OSError:
                pass

    notify(f"Eliminados {removed} logs de errores")


# - --  ---   ------------------------------------------------------------
def run() -> None:
    # Pequeña espera no bloqueante para dejar que Kodi termine de cargar la interfaz
    monitor = xbmc.Monitor()
    if monitor.waitForAbort(3):
        return

    if ADDON.getSettingBool("cache"):
        clean_standard_cache()

    if ADDON.getSettingBool("pckgs"):
        clean_packages_cache()

    if ADDON.getSettingBool("crash"):
        clean_crash_logs()


# - --  ---   ------------------------------------------------------------
if __name__ == "__main__":
    run()
