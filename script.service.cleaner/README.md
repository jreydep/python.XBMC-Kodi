# script.service.cleaner (Cache Cleaner)

Servicio ligero en segundo plano para **Kodi** que limpia automáticamente los archivos temporales, cachés residuales, paquetes antiguos de addons y registros de fallos (_crash logs_) cada vez que se inicia sesión.

## Versiones disponibles

| Versión               | Compatibilidad                            | Entorno Python                 |
| :-------------------- | :---------------------------------------- | :----------------------------- |
| **Actual (`v1.0.0`)** | **Kodi 19 Matrix / 20 Nexus / 21 Omega+** | Python 3 (`xbmc.python 3.0.1`) |

## ¿Qué limpia al iniciar?

Desde los **Ajustes del addon** puedes activar o desactivar de forma independiente cada módulo de limpieza:

1. **Caché estándar y temporales (`cache`):** Elimina los archivos residuales dentro de `special://home/cache`, `special://temp` y directorios temporales conocidos sin tocar la base de datos de carátulas (`Thumbnails`).
2. **Paquetes de addons (`pckgs`):** Borra los archivos `.zip` descargados que quedan almacenados en `special://home/addons/packages`.
3. **Registros de fallos (`crash`):** Elimina los archivos antiguos `kodi_crashlog*.*` y `xbmc_crashlog*.*` del directorio de logs del sistema.

## Instalación en Kodi

1. Descarga o comprime en un archivo `.zip` la carpeta **`script.service.cleaner`** correspondiente a tu versión de Kodi (asegurándote de que `addon.xml` quede en el primer nivel dentro del `.zip`).
2. En **Kodi**, ve a **Ajustes** -> **Add-ons** -> **Instalar desde un archivo .zip** y selecciona el paquete generado.
3. Una vez instalado, entra en **Mis add-ons** -> **Servicios** -> **Cache Cleaner** -> **Configurar** para elegir qué elementos quieres limpiar automáticamente en cada arranque.

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
