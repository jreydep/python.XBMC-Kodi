# script.service.cleaner (Cache Cleaner)

Servicio ligero en segundo plano para **XBMC / Kodi** que limpia automáticamente los archivos temporales, cachés residuales, paquetes antiguos de addons y registros de fallos (_crash logs_) cada vez que se inicia sesión. Requiere python 2.7.

## Instalación en Kodi

1. Descarga o comprime en un archivo `.zip` la carpeta **`script.service.cleaner`** correspondiente a tu versión de Kodi (asegurándote de que `addon.xml` quede en el primer nivel dentro del `.zip`).
2. En **Kodi**, ve a **Ajustes** -> **Add-ons** -> **Instalar desde un archivo .zip** y selecciona el paquete generado.
3. Una vez instalado, entra en **Mis add-ons** -> **Servicios** -> **Cache Cleaner** -> **Configurar** para elegir qué elementos quieres limpiar automáticamente en cada arranque.

## ¿Qué limpia al iniciar?

Desde los **Ajustes del addon** puedes activar o desactivar de forma independiente cada módulo de limpieza:

1. **Caché estándar y temporales (`cache`):** Elimina los archivos residuales dentro de `special://home/cache`, `special://temp` y directorios temporales conocidos sin tocar la base de datos de carátulas (`Thumbnails`).
2. **Paquetes de addons (`pckgs`):** Borra los archivos `.zip` descargados que quedan almacenados en `special://home/addons/packages`.
3. **Registros de fallos (`crash`):** Elimina los archivos antiguos `kodi_crashlog*.*` y `xbmc_crashlog*.*` del directorio de logs del sistema.

## Estructura del addon

```text
script.service.cleaner/
├── addon.xml                         # Manifiesto del servicio (xbmc.python 2.14.0, library="service.py")
├── service.py                        # Lógica principal del limpiador en Python 2.7
├── icon.png                          # Icono del addon
├── LICENSE.txt                       # GNU General Public License v3.0
├── README.md                         # Documentación del addon
└── resources/
    ├── settings.xml                  # Esquema clásico de ajustes de XBMC / Kodi 18
    └── language/
        ├── English/
        │   └── strings.xml           # Cadenas base en inglés (formato XML clásico)
        └── Spanish/
            └── strings.xml           # Traducción al español
```

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
