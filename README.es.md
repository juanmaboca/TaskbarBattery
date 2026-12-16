# TaskbarBattery

[English](README.md) · **Español** · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md)

**La batería de tus periféricos, en la barra de tareas de Windows.**

Creado por **juanmaboca** con **Claude**.

## Demostración

![Demostración de TaskbarBattery](docs/demo.gif)

## Qué hace
- Muestra la batería de tus periféricos en la barra de tareas
- Porcentaje de batería y un icono de carga cuando está cargando
- Una X roja si no hay dato
- El icono desaparece al desconectar el periférico o su receptor
- Detecta automáticamente los periféricos nuevos; también hay un botón de actualizar por si fuera necesario
- Nombre y batería al pasar el ratón por encima
- Elegir qué periféricos mostrar

## Instalación
1. Descarga `TaskbarBattery-Setup.exe` desde **Releases**.
2. Ejecútalo y elige idioma, carpeta, icono de escritorio e inicio con Windows.
3. El instalador no está firmado: si sale "Windows protegió su PC", pulsa
   **Más información → Ejecutar de todas formas** solo si lo has descargado de
   este repositorio.

No es necesario instalar Python.

## Uso
| Acción | Resultado |
|---|---|
| Pasar el ratón | Nombre y batería |
| Clic derecho → Personalizar | Elegir periféricos, porcentaje y actualizar |
| Clic derecho → Ajustes | Idioma e inicio con Windows |
| Clic derecho → Salir | Cerrar la app |

## Compatibilidad
Cada fabricante comunica la batería de forma distinta y esta aplicación no se ha probado con muchas marcas de periféricos. Si no puedes ver la batería de una marca en concreto, te invito a que dejes un comentario o incidencia.

| Periférico | Estado |
|---|---|
| Auriculares HyperX Cloud III S Wireless | Probado: batería y carga |
| Ratón Razer DeathAdder V3 HyperSpeed | Probado: batería y carga |
| Ratón MCHOSE K7 Ultra | Probado: batería y carga |
| Otros periféricos y marcas | Sin probar |

Dos aparatos del mismo modelo exacto aparecen como uno solo.

## Privacidad
La única conexión a internet es con GitHub, para buscar y descargar actualizaciones. Guarda tus opciones en el registro de Windows,
en `HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Añadir tu periférico
Abre una incidencia con la marca, el modelo y sus códigos VID y PID
(Administrador de dispositivos → Propiedades → Detalles → Id. de hardware).

## Ejecutar desde el código
Windows y Python 3.12:

    pip install -r requirements.txt
    python taskbar_battery.py

## Crear el instalador
1. Instala [NSIS](https://nsis.sourceforge.io).
2. Crea una carpeta `runtime/` con Python 3.12 para Windows, Tk y las
   dependencias de `requirements.txt` (Tcl/Tk en `runtime/Library/`).
3. Ejecuta `makensis -INPUTCHARSET UTF8 setup.nsi`.

## Aviso
Esta aplicación se ofrece "tal cual", sin garantías. La usas bajo tu
responsabilidad. El autor no responde de errores, lecturas de batería
incorrectas ni daños derivados de su uso, en la medida en que la ley lo permita.

## Licencia
[MIT](LICENSE) © 2026 juanmaboca. Python y las librerías incluidas en el
instalador tienen sus propias licencias: ver
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Créditos
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): protocolo de batería de los ratones
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) y su
  [incidencia #486](https://github.com/Sapd/HeadsetControl/issues/486): protocolo de los cascos

Las marcas pertenecen a sus propietarios. Proyecto independiente, sin relación
con ellos y sin garantías.
