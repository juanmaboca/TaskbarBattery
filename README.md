# TaskbarBattery

**English** · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md)

**The battery of your peripherals, on the Windows taskbar.**

Created by **juanmaboca** with **Claude**.

## Demo

![TaskbarBattery](docs/demo.gif)

## What it does
- Shows the battery of your peripherals on the taskbar
- Battery percentage, plus a charging icon while charging
- A red X when there is no data
- The icon disappears when you unplug the peripheral or its receiver
- Detects new peripherals automatically; there is also a refresh button in case you need it
- Name and battery when you hover over an icon
- Choose which peripherals to show

## Installation
1. Download `TaskbarBattery-Setup.exe` from **Releases**.
2. Run it and choose the language, folder, desktop icon and start with Windows.
3. The installer is not signed: if "Windows protected your PC" appears, click
   **More info → Run anyway**, only if you downloaded it from this repository.

You do not need to install Python.

## Usage
| Action | Result |
|---|---|
| Hover over an icon | Name and battery |
| Right click → Customize | Choose peripherals, percentage and refresh |
| Right click → Settings | Language and start with Windows |
| Right click → Exit | Close the app |

## Compatibility
Each manufacturer reports the battery in a different way, and this app has not been tested with many peripheral brands. If you cannot see the battery of a particular brand, feel free to leave a comment or issue.

| Peripheral | Status |
|---|---|
| Headset HyperX Cloud III S Wireless | Tested: battery and charging |
| Mouse Razer DeathAdder V3 HyperSpeed | Tested: battery and charging |
| Mouse MCHOSE K7 Ultra | Tested: battery and charging |
| Other peripherals and brands | Untested |

Two devices of the exact same model appear as one.

## Privacy
The only internet connection is to GitHub, to check for and download updates. It stores your options in the Windows registry, under
`HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Add your peripheral
Open an issue with the brand, the model and its VID and PID codes
(Device Manager → Properties → Details → Hardware Ids).

## Run from source
Windows and Python 3.12:

    pip install -r requirements.txt
    python taskbar_battery.py

## Build the installer
1. Install [NSIS](https://nsis.sourceforge.io).
2. Create a `runtime/` folder with Python 3.12 for Windows, Tk and the
   dependencies in `requirements.txt` (Tcl/Tk in `runtime/Library/`).
3. Run `makensis -INPUTCHARSET UTF8 setup.nsi`.

## Disclaimer
This app is provided "as is", without warranties. You use it at your own risk.
The author is not liable for errors, wrong battery readings or damage arising
from its use, to the extent permitted by law.

## License
[MIT](LICENSE) © 2026 juanmaboca. Python and the libraries included in the installer have their own licenses: see
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Credits
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): battery protocol for the mice
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) and its
  [issue #486](https://github.com/Sapd/HeadsetControl/issues/486): headset protocol

Trademarks belong to their owners. Independent project, not affiliated with them, with no warranty.
