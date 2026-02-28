<div align="center">
  <h1>🔎 Estrattore Scoping Review - Pro Edition</h1>
  <p><b>Software Desktop Open Source per automatizzare l'estrazione di Linee Guida Cliniche da Trip Database, ECRI e Guideline Central.</b></p>
  
  ![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
  ![License](https://img.shields.io/badge/License-MIT-green.svg)
  ![OS](https://img.shields.io/badge/OS-Windows-blue)
  ![UI](https://img.shields.io/badge/UI-CustomTkinter-blueviolet)

</div>

---

## 📖 Descrizione

Questa applicazione desktop, dotata di un'interfaccia grafica (GUI) moderna e intuitiva, permette di estrarre in modo organizzato e automatico i dati (Titolo, Anno, Organizzazione e Link) dai risultati di ricerca delle principali banche dati mondiali di linee guida:
- **Trip Database**
- **ECRI Guidelines Trust**
- **Guideline Central**

I risultati estratti vengono meticolosamente puliti, **deduplicati in automatico** e salvati in un comodo file Excel (`.xlsx`), pronti per essere inseriti in uno studio o in una Scoping Review, bypassando completamente l'esfoliante copia-incolla manuale.

---

## 🚀 Come avviare il software su Windows

1. **Requisiti**: Assicurati di avere [Python](https://www.python.org/downloads/) installato sul tuo computer. Durante l'installazione di Python, non dimenticare di spuntare la casella **"Add python.exe to PATH"**.
2. **Setup**: Scarica questa repository (`Code -> Download ZIP` oppure clonendola con Git) ed estrai la cartella sul desktop.
3. **Avvio**: Fai doppio clic sul file esecutivo `run.bat`. La primissima volta scaricherà automaticamente e installerà nel sistema tutte le librerie grafiche e i parser necessari. Nelle esecuzioni successive avvierà subito l'interfaccia.

---

## 🛡️ Il Metodo Infallibile: Per aggirare i blocchi dei siti

Le banche dati mediche dispongono di protezioni antibot severe (Cloudflare, CAPTCHA) o richiedono l'autenticazione utente.
Per garantire un'estrazione con **zero errori al 100%**, il nostro programma lavora unicamente processando le pagine web che **tu** hai precedentemente visualizzato e salvato sul tuo computer tramite un approccio a "congelamento della pagina" (DOM Caching).

Ottenere l'HTML giusto richiede un'estensione browser fondamentale per via della moderna programmazione Angular/React di siti come ECRI o Guideline Central.

### 🔌 L'Estensione browser obbligatoria: SingleFile
Assicurati di installare **[SingleFile](https://chrome.google.com/webstore/detail/singlefile/mpiodijhokgodhhofbcjdecpffjipkle)** (gratuita per Chrome, Edge o Firefox). Il normale uso del tasto destro "Salva con nome..." salverà solo la struttura della pagina vuota. SingleFile, al clic della sua icona, congelerà la pagina esattamente come la vedono i tuoi occhi prima di scaricarla.

---

## 📚 Istruzioni di Estrazione (per ogni singola banca dati)

### 📌 Trip Database
Questo database supporta il caricamento di `N` file HTML simultanei che il programma unirà autonomamente in un solo Excel.
1. Fai la ricerca su [Trip Database](https://www.tripdatabase.com/).
2. Dal menù, seleziona il filtro **"Guidelines"**.
3. *Opzionale*: Filtra anche per Range di Anno. 
4. Assicurati che l'ordinamento (Display options in alto a destra) sia **By Date**! (di default è Trip Score).
5. Trip mostra i risultati diviso in pagine (max 100 per volta). Carica la prima pagina -> premi **SingleFile** per scaricarla. Fai next (pagina 2) -> premi **SingleFile**. Ripeti finché non hai tutti i file HTML in base fissa.
6. Nel software: usa **"Sfoglia file HTML..."** per selezionarli tutti e premi **ESTRAI E SALVA EXCEL**.

### 📌 ECRI Guidelines Trust
1. Esegui la tua ricerca su [ECRI](https://guidelines.ecri.org/).
2. Scorri e, nella casella di drop-down **'Results per page'**, seleziona **'All Results'**.
3. Scorri fino al fondo estremo della pagina affinché il server si accorga di doverti mandare i restanti risultati.
4. Clicca l'estensione **SingleFile** per scaricare l'intero mega-file HTML.
5. Inserisci quell'unico file nel programma per esportarlo su Excel.

### 📌 Guideline Central
1. Esegui la tua ricerca su [Guideline Central](https://www.guidelinecentral.com/guidelines/).
2. Applica i filtri laterali necessari (es. data di pubblicazione).
3. Continua a scorrere la pagina in basso e premi continuamente il grosso pulsante **"Load More Results"** fino a visualizzare effettivamente e visivamente tutti i documenti sulla pagina.
4. Premi sull'icona di **SingleFile** per salvare.
5. Usa l'estratto su questo software.

---

## 📁 Architettura della Repository

- `main_gui.py`: Il cuore dell'interfaccia grafica generata col pacchetto moderno *CustomTkinter*.
- `estrattore.py`: Legacy script per interagire con extraction engines su layout vecchi originali in PDF. *(Opzionale)*.
- `run.bat`: Il bootloader di comodo per utenti Windows per il check dei requirements e avvio diretto.
- `requirements.txt`: Elenco delle librerie virtuali (`customtkinter`, `beautifulsoup4`, `requests`, `pandas`, `openpyxl`).
- /`scrapers/`:
  - `ecri.py`: Modulo specializzato nel Parsing dell'astratto DOM e logica deduplicativa per Ecri Institute.
  - `guideline_central.py`: Logica di mapping e deduplicazione delle Card per Guideline Central.
  - `trip_database.py`: Universal crawler Engine che sfrutta euristiche (ricerca nidificata nel parent-node) dei metadati, resiliente contro i ridisegnamenti front-end proiettili del Trip.

---

## ⚠️ Disclaimer
Questo tool costituisce uno scanner automatico di stringhe DOM finalizzato unicamente alla classificazione dei trial/linee guida. Non è un software medicale né fornisce, in nessun modo, suggerimenti, consulti o garanzie sull'utilità medica dei link emessi nel file excel. Tutta la responsabilità del review scientifico o accademico resta strettamente imputabile al ricercatore, non al software.

---

## ⚖️ Licenza
Rilasciato sotto licenza MIT. Siete liberi e caldamente invitati a farne una fork per aggiungere scrapers personalizzati (es: PubMed, Cochrane, ecc).
