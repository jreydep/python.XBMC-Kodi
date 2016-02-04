# python.XBMC-Kodi

Colección de servicios y utilidades desarrolladas para **XBMC / Kodi**, para funcionar en instalaciones con Python 2.7.

## Estructura de la rama

```text
python.XBMC-Kodi/
├── script.service.cleaner/         # Limpiador automático de caché, paquetes y logs
├── LICENSE
└── README.md
```

## Addons incluidos

### `script.service.cleaner` (Cache Cleaner)

Servicio ligero que se ejecuta al iniciar sesión en Kodi para eliminar archivos residuales en `cache` y `temp`, paquetes `.zip` antiguos en `addons/packages` y registros de fallos (`kodi_crashlog` / `xbmc_crashlog`), manteniendo intacta la base de datos de carátulas (`Thumbnails`).

## Instalación en Kodi

1. Descarga esta rama desde **Code -> Download ZIP** (o comprime en un `.zip` individual la carpeta `script.service.cleaner`, asegurándote de que `addon.xml` quede en el primer nivel del `.zip`).
2. En **Kodi**, ve a **Sistema -> Ajustes -> Add-ons -> Instalar desde un archivo .zip** y selecciona el paquete correspondiente.

## Licencia

Distribuido bajo la licencia **GNU General Public License v3.0 (GPL-3.0)**.
