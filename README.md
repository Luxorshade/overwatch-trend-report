# OW Trend Report

App Android che mostra il report settimanale di audio, hashtag e novità di Overwatch
per i video su interazioni, voiceline e doppiatori italiani.

## Come funziona

- Ogni mercoledì alle 14:47 un agent scrive un nuovo report in `data/reports/` e aggiorna `data/index.json`.
- L'app scarica i file da questo repository pubblico (`raw.githubusercontent.com`), li salva per l'uso offline
  e ti avvisa con una notifica push quando esce un report nuovo (vedi "Notifiche push").

## Struttura

```
app/                      codice Android (Kotlin + Jetpack Compose)
data/config.json          fonti dati attive (web / Dashboard Instagram)
data/index.json           elenco dei report
data/reports/*.json       un file per settimana
AGENT_PROMPT.md           istruzioni dell'agent settimanale
```

## Compilare con Android Studio

1. Clona il repository e apri la cartella principale con Android Studio (File → Open).
2. Alla prima apertura Android Studio scarica Gradle e le librerie: accetta se propone di creare il Gradle wrapper.
3. Per provarla: collega il telefono e premi ▶ Run.
4. Per l'APK firmato: Build → Generate Signed App Bundle / APK → APK → usa la tua chiave.

Requisiti: Android 8.0 o superiore.

## Notifiche push (arrivano anche ad app chiusa)

Quando l'agent pubblica un report, la GitHub Action `.github/workflows/notifica-report.yml`
manda una push tramite Firebase Cloud Messaging all'argomento `report-settimanale`, a cui l'app
si iscrive da sola. Il controllo ogni 4 ore resta come riserva.

Configurazione, una volta sola:

1. Vai su https://console.firebase.google.com → **Aggiungi progetto** (Google Analytics non serve).
2. Nel progetto: icona Android → nome pacchetto `it.luxorshade.owtrend` → **Registra app**.
   Scarica `google-services.json` e mettilo nella cartella `app/` (è escluso da git, resta sul tuo computer).
3. Impostazioni progetto (ingranaggio) → **Account di servizio** → **Genera nuova chiave privata**:
   scarichi un file JSON. **Non metterlo nel repository.**
4. Su GitHub: repository → Settings → Secrets and variables → Actions → **New repository secret**.
   Nome `FIREBASE_SERVICE_ACCOUNT`, valore: tutto il contenuto del file JSON del punto 3.
   Poi cancella quel file dal computer.
5. Ricompila l'APK in Android Studio e installalo sopra quello vecchio, poi apri l'app una volta
   e consenti le notifiche (così si iscrive alle push).
6. Prova: su GitHub → Actions → **Notifica nuovo report** → **Run workflow**. Il telefono deve
   ricevere la notifica dell'ultimo report anche con l'app chiusa.

Perché arrivi sempre: non usare "Arresto forzato" sull'app. Su Xiaomi, Huawei, Oppo e simili,
imposta l'app su "Nessuna restrizione" nel risparmio batteria e attiva l'avvio automatico.

## Attivare la Dashboard Instagram

In `data/config.json` metti `"enabled": true` sotto `instagramDashboard`. Il mercoledì all'ora del report
il computer deve essere acceso, con Chrome aperto e l'estensione Claude in Chrome attiva.
