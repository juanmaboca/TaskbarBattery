# TaskbarBattery

[English](README.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Italiano** · [Português](README.pt.md)

**La batteria delle tue periferiche, nella barra delle applicazioni di Windows.**

Creato da **juanmaboca** con **Claude**.

## Dimostrazione

![TaskbarBattery](docs/demo.gif)

## Funzioni
- Mostra la batteria delle tue periferiche nella barra delle applicazioni
- Percentuale di batteria e icona di ricarica durante la carica
- Una X rossa quando non ci sono dati
- L'icona scompare quando scolleghi la periferica o il suo ricevitore
- Rileva automaticamente le nuove periferiche; c'è anche un pulsante di aggiornamento se serve
- Nome e batteria al passaggio del mouse
- Scelta delle periferiche da mostrare

## Installazione
1. Scarica `TaskbarBattery-Setup.exe` da **Releases**.
2. Eseguilo e scegli lingua, cartella, icona sul desktop e avvio con Windows.
3. Il programma di installazione non è firmato: se compare "PC protetto da Windows", fai clic su
   **Ulteriori informazioni → Esegui comunque**, solo se lo hai scaricato da questo repository.

Non è necessario installare Python.

## Uso
| Azione | Risultato |
|---|---|
| Passare il mouse su un'icona | Nome e batteria |
| Clic destro → Personalizza | Scegliere periferiche, percentuale e aggiornare |
| Clic destro → Impostazioni | Lingua e avvio con Windows |
| Clic destro → Esci | Chiudere l'app |

## Compatibilità
Ogni produttore comunica la batteria in modo diverso e questa app non è stata provata con molte marche. Se non vedi la batteria di una marca in particolare, lascia pure un commento o una segnalazione.

| Periferica | Stato |
|---|---|
| Cuffie HyperX Cloud III S Wireless | Provato: batteria e ricarica |
| Mouse Razer DeathAdder V3 HyperSpeed | Provato: batteria e ricarica |
| Mouse MCHOSE K7 Ultra | Provato: batteria e ricarica |
| Altre periferiche e marche | Non provato |

Due dispositivi esattamente dello stesso modello appaiono come uno solo.

## Privacy
L'unica connessione a internet è con GitHub, per cercare e scaricare gli aggiornamenti. Salva le tue opzioni nel registro di Windows, in
`HKEY_CURRENT_USER\Software\TaskbarBattery`.

## Aggiungi la tua periferica
Apri una segnalazione con marca, modello e codici VID e PID
(Gestione dispositivi → Proprietà → Dettagli → ID hardware).

## Eseguire dal codice
Windows e Python 3.12:

    pip install -r requirements.txt
    python taskbar_battery.py

## Creare il programma di installazione
1. Installa [NSIS](https://nsis.sourceforge.io).
2. Crea una cartella `runtime/` con Python 3.12 per Windows, Tk e le
   dipendenze di `requirements.txt` (Tcl/Tk in `runtime/Library/`).
3. Esegui `makensis -INPUTCHARSET UTF8 setup.nsi`.

## Avvertenza
Questa app è fornita "così com'è", senza garanzie. La usi a tuo rischio.
L'autore non risponde di errori, letture errate della batteria o danni derivanti
dal suo uso, nei limiti consentiti dalla legge.

## Licenza
[MIT](LICENSE) © 2026 juanmaboca. Python e le librerie incluse nel programma di installazione hanno le proprie licenze: vedi
[THIRD_PARTY_LICENSES.txt](THIRD_PARTY_LICENSES.txt).

## Crediti
- [MchoseBatteryTray](https://github.com/HifumiDaisuki01/MchoseBatteryTray) (MIT): MCHOSE
- [OpenRazer](https://github.com/openrazer/openrazer): protocollo della batteria dei mouse
- [HeadsetControl](https://github.com/Sapd/HeadsetControl) e la sua
  [segnalazione #486](https://github.com/Sapd/HeadsetControl/issues/486): protocollo delle cuffie

I marchi appartengono ai rispettivi proprietari. Progetto indipendente, senza legami con essi e senza garanzie.
