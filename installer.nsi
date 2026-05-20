; ============================================================
;  GestCredit Pro — Script installateur Windows (NSIS)
;  Produit un setup.exe professionnel avec :
;   - Installation dans Program Files
;   - Raccourci sur le bureau
;   - Raccourci dans le menu Démarrer
;   - Désinstalleur intégré
;   - Entrée dans "Programmes et fonctionnalités"
; ============================================================
;
; PRÉREQUIS : Installer NSIS (nsis.sourceforge.io)
; COMMANDE  : makensis installer.nsi
; ============================================================

!define APP_NAME        "GestCredit Pro"
!define APP_VERSION     "1.0.0"
!define APP_PUBLISHER   "Votre Société"
!define APP_URL         "https://votresite.com"
!define APP_EXE         "GestCreditPro.exe"
!define APP_ICON        "icon.ico"
!define INSTALL_DIR     "$PROGRAMFILES\GestCreditPro"
!define UNINSTALL_KEY   "Software\Microsoft\Windows\CurrentVersion\Uninstall\GestCreditPro"
!define MUI_ICON        "icon.ico"
!define MUI_UNICON      "icon.ico"

; ── Configuration générale ──────────────────────────────────
Name            "${APP_NAME} ${APP_VERSION}"
OutFile         "GestCreditPro_Setup.exe"
InstallDir      "${INSTALL_DIR}"
InstallDirRegKey HKLM "Software\GestCreditPro" "InstallDir"
RequestExecutionLevel admin

; ── Interface moderne ───────────────────────────────────────
!include "MUI2.nsh"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE   "Installation de ${APP_NAME}"
!define MUI_WELCOMEPAGE_TEXT    "Bienvenue dans l'assistant d'installation de GestCredit Pro.$\r$\n$\r$\nCe logiciel est protégé par licence. Vous aurez besoin d'une clé de licence pour l'utiliser.$\r$\n$\r$\nCliquez sur Suivant pour continuer."
!define MUI_FINISHPAGE_RUN      "$INSTDIR\${APP_EXE}"
!define MUI_FINISHPAGE_RUN_TEXT "Lancer GestCredit Pro maintenant"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE   "LICENSE.txt"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "French"

; ── Section principale ──────────────────────────────────────
Section "GestCredit Pro (requis)" SecMain
  SectionIn RO   ; Obligatoire, non décochable

  SetOutPath "$INSTDIR"

  ; Copier les fichiers
  File "dist\${APP_EXE}"
  File "icon.ico"

  ; Créer les dossiers nécessaires
  CreateDirectory "$INSTDIR\data"

  ; Raccourci Bureau
  CreateShortCut "$DESKTOP\${APP_NAME}.lnk" \
                 "$INSTDIR\${APP_EXE}"       \
                 ""                          \
                 "$INSTDIR\icon.ico"         \
                 0

  ; Raccourci Menu Démarrer
  CreateDirectory "$SMPROGRAMS\${APP_NAME}"
  CreateShortCut  "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" \
                  "$INSTDIR\${APP_EXE}"                      \
                  ""                                          \
                  "$INSTDIR\icon.ico"                         \
                  0
  CreateShortCut  "$SMPROGRAMS\${APP_NAME}\Désinstaller ${APP_NAME}.lnk" \
                  "$INSTDIR\Uninstall.exe"

  ; Écrire les infos de désinstallation (Panneau de configuration)
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "DisplayName"      "${APP_NAME}"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "DisplayVersion"   "${APP_VERSION}"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "Publisher"        "${APP_PUBLISHER}"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "URLInfoAbout"     "${APP_URL}"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "UninstallString"  "$INSTDIR\Uninstall.exe"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "InstallLocation"  "$INSTDIR"
  WriteRegStr   HKLM "${UNINSTALL_KEY}" "DisplayIcon"      "$INSTDIR\icon.ico"
  WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoModify"         1
  WriteRegDWORD HKLM "${UNINSTALL_KEY}" "NoRepair"         1

  ; Sauvegarder le chemin d'installation
  WriteRegStr HKLM "Software\GestCreditPro" "InstallDir" "$INSTDIR"

  ; Créer le désinstalleur
  WriteUninstaller "$INSTDIR\Uninstall.exe"

SectionEnd

; ── Désinstalleur ───────────────────────────────────────────
Section "Uninstall"

  ; Supprimer les fichiers
  Delete "$INSTDIR\${APP_EXE}"
  Delete "$INSTDIR\icon.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir  /r "$INSTDIR\data"
  RMDir  "$INSTDIR"

  ; Supprimer les raccourcis
  Delete "$DESKTOP\${APP_NAME}.lnk"
  Delete "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk"
  Delete "$SMPROGRAMS\${APP_NAME}\Désinstaller ${APP_NAME}.lnk"
  RMDir  "$SMPROGRAMS\${APP_NAME}"

  ; Note : La licence et la base de données client sont conservées dans AppData
  ;        pour ne pas perdre les données en cas de réinstallation.
  ;        L'utilisateur peut les supprimer manuellement si besoin.

  ; Supprimer les clés de registre
  DeleteRegKey HKLM "${UNINSTALL_KEY}"
  DeleteRegKey HKLM "Software\GestCreditPro"

  MessageBox MB_ICONINFORMATION \
    "GestCredit Pro a été désinstallé.$\r$\n$\r$\nVos données clients (base de données et licence) ont été conservées dans :$\r$\n%APPDATA%\GestCreditPro$\r$\n$\r$\nSupprimez ce dossier manuellement si vous souhaitez tout effacer." \
    /SD IDOK

SectionEnd

