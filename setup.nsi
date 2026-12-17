Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "nsDialogs.nsh"
!include "Sections.nsh"
Var OldDir
Var BtnX
Var BtnY
Var BtnW
Var BtnH
!define NOMBRE "TaskbarBattery"
!define ACCESO "Taskbar Battery"  ; name of the shortcuts and of the entry in Apps
!define UNKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\TaskbarBattery"
!define VERSION "1.6.0"
Name "${NOMBRE} ${VERSION}"
BrandingText "TaskbarBattery ${VERSION} · juanmaboca"
VIProductVersion "1.6.0.0"
VIAddVersionKey "ProductName" "TaskbarBattery"
VIAddVersionKey "FileDescription" "TaskbarBattery Setup"
VIAddVersionKey "FileVersion" "1.6.0.0"
VIAddVersionKey "ProductVersion" "${VERSION}"
VIAddVersionKey "CompanyName" "juanmaboca"
VIAddVersionKey "LegalCopyright" "Copyright (c) 2026 juanmaboca"
OutFile "TaskbarBattery-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\TaskbarBattery"
SetCompressor /SOLID lzma
!define MUI_ICON "taskbar_battery.ico"
!define MUI_UNICON "taskbar_battery.ico"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "$(RUNNOW)"
!define MUI_FINISHPAGE_RUN_FUNCTION Abrir
Page custom PageInstalled PageInstalledLeave
!insertmacro MUI_PAGE_WELCOME
!define MUI_LICENSEPAGE_CHECKBOX
!insertmacro MUI_PAGE_LICENSE "LICENSE"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Spanish"
!insertmacro MUI_LANGUAGE "French"
!insertmacro MUI_LANGUAGE "German"
!insertmacro MUI_LANGUAGE "Italian"
!insertmacro MUI_LANGUAGE "Portuguese"
LangString RUNNOW ${LANG_SPANISH} "Abrir ahora"
LangString S_APP ${LANG_SPANISH} "Aplicación"
LangString S_DESK ${LANG_SPANISH} "Icono en el escritorio"
LangString S_AUTO ${LANG_SPANISH} "Iniciar con Windows"
LangString RUNNOW ${LANG_ENGLISH} "Open now"
LangString S_APP ${LANG_ENGLISH} "Application"
LangString S_DESK ${LANG_ENGLISH} "Desktop icon"
LangString S_AUTO ${LANG_ENGLISH} "Start with Windows"
LangString RUNNOW ${LANG_FRENCH} "Ouvrir maintenant"
LangString S_APP ${LANG_FRENCH} "Application"
LangString S_DESK ${LANG_FRENCH} "Icône sur le bureau"
LangString S_AUTO ${LANG_FRENCH} "Lancer avec Windows"
LangString RUNNOW ${LANG_GERMAN} "Jetzt öffnen"
LangString S_APP ${LANG_GERMAN} "Anwendung"
LangString S_DESK ${LANG_GERMAN} "Desktopsymbol"
LangString S_AUTO ${LANG_GERMAN} "Mit Windows starten"
LangString RUNNOW ${LANG_ITALIAN} "Apri ora"
LangString S_APP ${LANG_ITALIAN} "Applicazione"
LangString S_DESK ${LANG_ITALIAN} "Icona sul desktop"
LangString S_AUTO ${LANG_ITALIAN} "Avvia con Windows"
LangString RUNNOW ${LANG_PORTUGUESE} "Abrir agora"
LangString S_APP ${LANG_PORTUGUESE} "Aplicação"
LangString S_DESK ${LANG_PORTUGUESE} "Ícone no ambiente de trabalho"
LangString S_AUTO ${LANG_PORTUGUESE} "Iniciar com o Windows"

LangString OLD_TITLE ${LANG_SPANISH} "Ya está instalado"
LangString OLD_TEXT ${LANG_SPANISH} "TaskbarBattery ya está instalado en este equipo."
LangString OLD_INFO ${LANG_SPANISH} "Se desinstalará la versión actual y se volverá a instalar. Tus opciones se conservan."
LangString OLD_BUTTON ${LANG_SPANISH} "Desinstalar y reinstalar"
LangString OLD_TITLE ${LANG_ENGLISH} "Already installed"
LangString OLD_TEXT ${LANG_ENGLISH} "TaskbarBattery is already installed on this computer."
LangString OLD_INFO ${LANG_ENGLISH} "The current version will be uninstalled and installed again. Your options are kept."
LangString OLD_BUTTON ${LANG_ENGLISH} "Uninstall and reinstall"
LangString OLD_TITLE ${LANG_FRENCH} "Déjà installé"
LangString OLD_TEXT ${LANG_FRENCH} "TaskbarBattery est déjà installé sur cet ordinateur."
LangString OLD_INFO ${LANG_FRENCH} "La version actuelle sera désinstallée puis réinstallée. Vos options sont conservées."
LangString OLD_BUTTON ${LANG_FRENCH} "Désinstaller et réinstaller"
LangString OLD_TITLE ${LANG_GERMAN} "Bereits installiert"
LangString OLD_TEXT ${LANG_GERMAN} "TaskbarBattery ist bereits auf diesem Computer installiert."
LangString OLD_INFO ${LANG_GERMAN} "Die aktuelle Version wird deinstalliert und neu installiert. Ihre Einstellungen bleiben erhalten."
LangString OLD_BUTTON ${LANG_GERMAN} "Neu installieren"
LangString OLD_TITLE ${LANG_ITALIAN} "Già installato"
LangString OLD_TEXT ${LANG_ITALIAN} "TaskbarBattery è già installato su questo computer."
LangString OLD_INFO ${LANG_ITALIAN} "La versione attuale verrà disinstallata e installata di nuovo. Le opzioni vengono conservate."
LangString OLD_BUTTON ${LANG_ITALIAN} "Disinstalla e reinstalla"
LangString OLD_TITLE ${LANG_PORTUGUESE} "Já está instalado"
LangString OLD_TEXT ${LANG_PORTUGUESE} "O TaskbarBattery já está instalado neste computador."
LangString OLD_INFO ${LANG_PORTUGUESE} "A versão atual será desinstalada e instalada novamente. As suas opções são mantidas."
LangString OLD_BUTTON ${LANG_PORTUGUESE} "Desinstalar e reinstalar"

LangString OLD_VER ${LANG_SPANISH} "Versión instalada"
LangString NEW_VER ${LANG_SPANISH} "Versión que se instalará"
LangString OLD_VER ${LANG_ENGLISH} "Installed version"
LangString NEW_VER ${LANG_ENGLISH} "Version to be installed"
LangString OLD_VER ${LANG_FRENCH} "Version installée"
LangString NEW_VER ${LANG_FRENCH} "Version à installer"
LangString OLD_VER ${LANG_GERMAN} "Installierte Version"
LangString NEW_VER ${LANG_GERMAN} "Neue Version"
LangString OLD_VER ${LANG_ITALIAN} "Versione installata"
LangString NEW_VER ${LANG_ITALIAN} "Versione da installare"
LangString OLD_VER ${LANG_PORTUGUESE} "Versão instalada"
LangString NEW_VER ${LANG_PORTUGUESE} "Versão a instalar"

; shown only when the app is already installed
Function PageInstalled
  StrCmp $OldDir "" 0 +2
  Abort
  !insertmacro MUI_HEADER_TEXT "$(OLD_TITLE)" ""
  nsDialogs::Create 1018
  Pop $0
  ${NSD_CreateLabel} 0 10u 100% 24u "$(OLD_TEXT)"
  Pop $0
  ${NSD_CreateLabel} 0 42u 100% 36u "$(OLD_INFO)"
  Pop $0
  ReadRegStr $1 HKCU "${UNKEY}" "DisplayVersion"
  StrCmp $1 "" no_old_version
  ${NSD_CreateLabel} 0 82u 100% 12u "$(OLD_VER): $1"
  Pop $0
no_old_version:
  ${NSD_CreateLabel} 0 96u 100% 12u "$(NEW_VER): ${VERSION}"
  Pop $0
  ; wider "Next" button so the text fits
  GetDlgItem $0 $HWNDPARENT 1
  System::Call '*(i, i, i, i) p .r1'
  System::Call 'user32::GetWindowRect(p r0, p r1)'
  System::Call 'user32::MapWindowPoints(p 0, p $HWNDPARENT, p r1, i 2)'
  System::Call '*$1(i .r2, i .r3, i .r4, i .r5)'
  System::Free $1
  StrCpy $BtnX $2
  StrCpy $BtnY $3
  IntOp $BtnW $4 - $2
  IntOp $BtnH $5 - $3
  IntOp $6 $BtnW * 2
  IntOp $7 $4 - $6
  System::Call 'user32::MoveWindow(p r0, i r7, i r3, i r6, i $BtnH, i 1)'
  SendMessage $0 ${WM_SETTEXT} 0 "STR:$(OLD_BUTTON)"
  nsDialogs::Show
FunctionEnd
Function PageInstalledLeave
  GetDlgItem $0 $HWNDPARENT 1
  System::Call 'user32::MoveWindow(p r0, i $BtnX, i $BtnY, i $BtnW, i $BtnH, i 1)'
FunctionEnd

; Win32_Process gives the path even from this 32-bit installer (Get-Process does not)
!macro Cerrar CARPETA
  nsExec::Exec `powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $$_.ExecutablePath -eq '${CARPETA}\runtime\pythonw.exe' } | ForEach-Object { Stop-Process -Id $$_.ProcessId -Force }"`
  Pop $0
  Sleep 1000
!macroend
!macro Acceso RUTA
  SetOutPath "$INSTDIR"
  CreateShortcut "${RUTA}" "$INSTDIR\runtime\pythonw.exe" '"$INSTDIR\taskbar_battery.pyw"' "$INSTDIR\bolt.ico"
!macroend

Section "$(S_APP)" SecApp
  SectionIn RO
  !insertmacro Cerrar "$INSTDIR"
  ; quitar la version anterior, si la hay
  ReadRegStr $1 HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\Bateria" "UninstallString"
  StrCmp $1 "" sin_anterior
  StrCpy $1 $1 "" 1
  StrCpy $1 $1 -1
  ${GetParent} $1 $2
  !insertmacro Cerrar "$2"
  ExecWait '"$1" /S _?=$2'
  Delete "$1"
  RMDir "$2"
sin_anterior:
  ; uninstall the existing copy (the options in the registry are kept)
  StrCmp $OldDir "" no_old
  IfFileExists "$OldDir\taskbar_battery.pyw" 0 no_old
  !insertmacro Cerrar "$OldDir"
  RMDir /r "$OldDir\runtime"
  Delete "$OldDir\THIRD_PARTY_LICENSES.txt"
  Delete "$OldDir\taskbar_battery.pyw"
  Delete "$OldDir\taskbar_battery.ico"
  Delete "$OldDir\bolt.ico"
  Delete "$OldDir\desinstalar.exe"
  Delete "$DESKTOP\${ACCESO}.lnk"
  SetOutPath "$TEMP"
  RMDir "$OldDir"
no_old:
  SetOutPath "$INSTDIR"
  File "/oname=taskbar_battery.pyw" "taskbar_battery.py"
  File "/oname=bolt.ico" "taskbar_battery.ico"
  Delete "$INSTDIR\taskbar_battery.ico"
  File "THIRD_PARTY_LICENSES.txt"
  File /r "runtime"
  WriteUninstaller "$INSTDIR\desinstalar.exe"
  !insertmacro Acceso "$SMPROGRAMS\${ACCESO}.lnk"
  IfSilent language_done
  StrCmp $LANGUAGE ${LANG_SPANISH} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "es"
  StrCmp $LANGUAGE ${LANG_ENGLISH} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "en"
  StrCmp $LANGUAGE ${LANG_FRENCH} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "fr"
  StrCmp $LANGUAGE ${LANG_GERMAN} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "de"
  StrCmp $LANGUAGE ${LANG_ITALIAN} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "it"
  StrCmp $LANGUAGE ${LANG_PORTUGUESE} 0 +2
  WriteRegStr HKCU "Software\TaskbarBattery" "installer_language" "pt"
language_done:
  ; accesos de la version anterior
  Delete "$SMPROGRAMS\Batería de periféricos.lnk"
  Delete "$DESKTOP\Batería de periféricos.lnk"
  Delete "$SMSTARTUP\Batería de periféricos.lnk"
  Delete "$SMPROGRAMS\${NOMBRE}.lnk"
  Delete "$DESKTOP\${NOMBRE}.lnk"
  Delete "$SMSTARTUP\${NOMBRE}.lnk"
  WriteRegStr HKCU "${UNKEY}" "DisplayName" "${ACCESO}"
  WriteRegStr HKCU "${UNKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr HKCU "${UNKEY}" "Publisher" "juanmaboca"
  WriteRegStr HKCU "${UNKEY}" "URLInfoAbout" "https://github.com/juanmaboca"
  WriteRegStr HKCU "${UNKEY}" "DisplayIcon" "$INSTDIR\bolt.ico"
  ; tell Explorer to refresh cached icons
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
  WriteRegStr HKCU "${UNKEY}" "UninstallString" '"$INSTDIR\desinstalar.exe"'
SectionEnd
Section "$(S_DESK)" SecDesk
  !insertmacro Acceso "$DESKTOP\${ACCESO}.lnk"
SectionEnd
Section "$(S_AUTO)" SecInicio
  !insertmacro Acceso "$SMSTARTUP\${ACCESO}.lnk"
SectionEnd
Function Abrir
  ExecShell "" "$SMPROGRAMS\${ACCESO}.lnk"
FunctionEnd
Section "Uninstall"
  !insertmacro Cerrar "$INSTDIR"
  Delete "$SMPROGRAMS\${ACCESO}.lnk"
  Delete "$DESKTOP\${ACCESO}.lnk"
  Delete "$SMSTARTUP\${ACCESO}.lnk"
  Delete "$SMPROGRAMS\${NOMBRE}.lnk"
  Delete "$DESKTOP\${NOMBRE}.lnk"
  Delete "$SMSTARTUP\${NOMBRE}.lnk"
  RMDir /r "$INSTDIR\runtime"
  Delete "$INSTDIR\THIRD_PARTY_LICENSES.txt"
  Delete "$INSTDIR\taskbar_battery.pyw"
  Delete "$INSTDIR\bolt.ico"
  Delete "$INSTDIR\desinstalar.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UNKEY}"
  DeleteRegKey HKCU "Software\TaskbarBattery"
SectionEnd
Function .onInit
  IfSilent no_dialog
  ; English first in the list; the Windows language stays preselected
  Push ""
  Push ${LANG_PORTUGUESE}
  Push "Português"
  Push ${LANG_ITALIAN}
  Push "Italiano"
  Push ${LANG_GERMAN}
  Push "Deutsch"
  Push ${LANG_FRENCH}
  Push "Français"
  Push ${LANG_SPANISH}
  Push "Español"
  Push ${LANG_ENGLISH}
  Push "English"
  Push A
  LangDLL::LangDialog "TaskbarBattery ${VERSION}" "Language"
  Pop $LANGUAGE
  StrCmp $LANGUAGE "cancel" 0 +2
  Abort
no_dialog:
  ; previous installation, also when it is in a custom folder
  ReadRegStr $0 HKCU "${UNKEY}" "UninstallString"
  StrCmp $0 "" done_old
  StrCpy $0 $0 "" 1
  StrCpy $0 $0 -1
  ${GetParent} $0 $OldDir
  StrCpy $INSTDIR $OldDir
  ; silent update: keep the desktop icon and autostart as the user has them
  IfSilent 0 done_old
  IfFileExists "$DESKTOP\${ACCESO}.lnk" keep_desktop
  IfFileExists "$DESKTOP\${NOMBRE}.lnk" keep_desktop
  !insertmacro UnselectSection ${SecDesk}
keep_desktop:
  IfFileExists "$SMSTARTUP\${ACCESO}.lnk" keep_startup
  IfFileExists "$SMSTARTUP\${NOMBRE}.lnk" keep_startup
  !insertmacro UnselectSection ${SecInicio}
keep_startup:
done_old:
FunctionEnd

; after a silent update, open the app again
Function .onInstSuccess
  IfSilent 0 +2
  Call Abrir
FunctionEnd
