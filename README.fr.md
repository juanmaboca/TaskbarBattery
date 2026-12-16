# TaskbarBattery

[English](README.md) · [Español](README.es.md) · **Français** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md)

**La batterie de vos périphériques, dans la barre des tâches de Windows.**

Créé par **juanmaboca** avec **Claude**.

## Démonstration

![TaskbarBattery](docs/demo.gif)

## Fonctions
- Affiche la batterie de vos périphériques dans la barre des tâches
- Pourcentage de batterie et icône de charge pendant la charge
- Une croix rouge en l'absence de données
- L'icône disparaît quand vous débranchez le périphérique ou son récepteur
- Détecte automatiquement les nouveaux périphériques ; un bouton d'actualisation est disponible si besoin
- Nom et batterie au survol de la souris
- Choix des périphériques à afficher

## Installation
1. Téléchargez `TaskbarBattery-Setup.exe` depuis **Releases**.
2. Lancez-le et choisissez la langue, le dossier, l'icône sur le bureau et le lancement avec Windows.
3. L'installateur n'est pas signé : si « Windows a protégé votre ordinateur » apparaît, cliquez sur
   **Informations complémentaires → Exécuter quand même**, seulement si vous l'avez téléchargé depuis ce dépôt.

Il n'est pas nécessaire d'installer Python.

## Utilisation
| Action | Résultat |
|---|---|
| Survoler une icône | Nom et batterie |
| Clic droit → Personnaliser | Choisir les périphériques, le pourcentage et actualiser |
| Clic droit → Paramètres | Langue et lancement avec Windows |
| Clic droit → Quitter | Fermer l'application |

## Compatibilité
Chaque fabricant communique la batterie différemment et cette application n'a pas été testée avec beaucoup de marques. Si la batterie d'une marque ne s'affiche pas, n'hésitez pas à laisser un commentaire ou un ticket.

| Périphérique | État |
|---|---|
| Casque HyperX Cloud III S Wireless | Testé : batterie et charge |
| Souris Razer DeathAdder V3 HyperSpeed | Testé : batterie et charge |
| Souris MCHOSE K7 Ultra | Testé : batterie et charge |
| Autres périphériques et marques | Non testé |

Deux appareils exactement du même modèle apparaissent comme un seul.

## Confidentialité
La seule connexion à internet se fait avec GitHub, pour chercher et télécharger les mises à jour. Il enregistre vos options dans le registre de Windows, sous
`HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Ajouter votre périphérique
Ouvrez un ticket avec la marque, le modèle et ses codes VID et PID
(Gestionnaire de périphériques → Propriétés → Détails → Numéros d'identification du matériel).

## Exécuter depuis le code
Windows et Python 3.12 :

    pip install -r requirements.txt
    python taskbar_battery.py

## Créer l'installateur
1. Installez [NSIS](https://nsis.sourceforge.io).
2. Créez un dossier `runtime/` avec Python 3.12 pour Windows, Tk et les
   dépendances de `requirements.txt` (Tcl/Tk dans `runtime/Library/`).
3. Exécutez `makensis -INPUTCHARSET UTF8 setup.nsi`.

## Avertissement
Cette application est fournie « telle quelle », sans garantie. Vous l'utilisez à vos risques.
L'auteur n'est pas responsable des erreurs, des mesures de batterie incorrectes ni des
dommages liés à son utilisation, dans la mesure permise par la loi.

## Licence
[MIT](LICENSE) © 2026 juanmaboca. Python et les bibliothèques incluses dans l'installateur ont leurs propres licences : voir
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Crédits
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): protocole de batterie des souris
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) et son
  [ticket #486](https://github.com/Sapd/HeadsetControl/issues/486): protocole du casque

Les marques appartiennent à leurs propriétaires. Projet indépendant, sans lien avec eux et sans garantie.
