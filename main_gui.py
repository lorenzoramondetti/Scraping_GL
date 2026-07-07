import os
import sys
import threading
import pandas as pd
import customtkinter as ctk
from tkinter import filedialog, messagebox
import webbrowser

from scrapers import trip_database, ecri, guideline_central

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

TRANSLATIONS = {
    "it": {
        "title": "Guideline Extractor",
        "site_label": "1. Seleziona la Fonte:",
        "file_label": "2. Seleziona il File HTML:",
        "btn_browse": "Sfoglia file HTML...",
        "no_file": "Nessun file selezionato.",
        "files_ready": "{} file selezionati (pronti all'unione)",
        "btn_extract": "🚀 ESTRAI E SALVA",
        "trip_link": "🌍 Clicca qui per aprire il sito di Trip Database",
        "ecri_link": "🌍 Clicca qui per aprire il sito di ECRI",
        "gc_link": "🌍 Clicca qui per aprire il sito di Guideline Central",
        "singlefile_link": "🔗 Clicca qui per installare l'estensione SingleFile su Chrome/Edge",
        "error_no_file": "Devi prima selezionare uno o più file HTML scaricati dal sito!",
        "log_start": "--- Inizio Estrazione: {} ---",
        "log_reading": "Leggendo il file: {}...",
        "log_error_read": "Errore nella lettura del file {}: {}",
        "log_parsing": "Analisi dell'HTML in corso...",
        "log_error_parse": "Errore durante l'analisi (parsing) di {}: {}",
        "log_found": "-> Trovati {} risultati in questo file.",
        "log_zero": "⚠️ L'estrazione globale ha restituito 0 risultati. Verifica di aver salvato correttamente le pagine dai risultati della ricerca.",
        "log_totals": "\n=================================\nTrovati {} risultati unici in totale su {} file caricati.\n=================================",
        "save_cancel": "Salvataggio annullato dall'utente.",
        "save_success_log": "✅ Fatto! Risultati salvati in: {}",
        "save_success_box": "Estrazione completata con successo!\nSalvati {} risultati in {}",
        "save_error": "Errore nel salvare il file: {}",
        "save_dialog_title": "Scegli dove salvare i risultati",
        "format_label": "3. Formato di Esportazione:",
        
        "inst_ecri": (
            "📌 ISTRUZIONI PER ECRI:\n\n"
            "1. Apri ECRI tramite il link qui sotto e fai la tua ricerca.\n"
            "2. Nella casella 'Results per page' seleziona 'All Results'.\n"
            "3. Scorri fino in fondo alla pagina per essere certo che si siano caricati tutti.\n"
            "4. Usa l'estensione gratuita 'SingleFile' (link qui sotto) per scaricare l'HTML.\n"
            "5. Usa questo programma ('Sfoglia file HTML...') per caricare il file perfetto appena salvato.\n"
            "6. Premi su 'Estrai e salva in Excel' per iniziare l'estrazione.\n"
        ),
        "inst_gc": (
            "📌 ISTRUZIONI PER GUIDELINE CENTRAL:\n\n"
            "1. Apri Guideline Central dal link qui sotto e inserisci i termini di ricerca.\n"
            "2. Metti il filtro per la data di pubblicazione a sinistra per restringere i risultati.\n"
            "3. Continua a scorrere in basso e a premere il pulsante 'Load More Results' finché non hai\n"
            "   visualizzato completamente nella pagina tutti i risultati che ti interessano.\n"
            "4. Solo a questo punto clicca sull'estensione 'SingleFile' in alto nel browser.\n"
            "5. Carica l'HTML scaricato in questo software per generare l'Excel!"
        ),
        "inst_trip": (
            "📌 ISTRUZIONI PER TRIP DATABASE:\n\n"
            "1. Fai la ricerca su Trip Database (usa il comodo link qui sotto per aprire il sito).\n"
            "2. Clicca su 'Guidelines' nel menù a sinistra per filtrare solo le linee guida!\n"
            "3. Trip mostra i risultati su più pagine (1, 2, 3...). ATTENZIONE: Usa l'estensione SingleFile\n"
            "   (link in basso) per salvare OGNI SINGOLA PAGINA HTML.\n"
            "4. In questo programma clicca su 'Sfoglia file HTML...' e SELEZIONA TUTTI I FILE che hai salvato\n"
            "   in un colpo solo. Li uniremo per te in un solo Excel!"
        )
    },
    "en": {
        "title": "Guideline Extractor",
        "site_label": "1. Select Source:",
        "file_label": "2. Select HTML File(s):",
        "btn_browse": "Browse HTML files...",
        "no_file": "No files selected.",
        "files_ready": "{} files selected (ready to merge)",
        "btn_extract": "🚀 EXTRACT AND SAVE",
        "trip_link": "🌍 Click here to open Trip Database",
        "ecri_link": "🌍 Click here to open ECRI Guidelines Trust",
        "gc_link": "🌍 Click here to open Guideline Central",
        "singlefile_link": "🔗 Click here to install the SingleFile extension on Chrome/Edge",
        "error_no_file": "You must first select one or more HTML files downloaded from the website!",
        "log_start": "--- Starting Extraction: {} ---",
        "log_reading": "Reading file: {}...",
        "log_error_read": "Error reading file {}: {}",
        "log_parsing": "Parsing HTML in progress...",
        "log_error_parse": "Error during parsing of {}: {}",
        "log_found": "-> Found {} results in this file.",
        "log_zero": "⚠️ Global extraction returned 0 results. Please verify you correctly saved the pages from your search results.",
        "log_totals": "\n=================================\nFound {} total unique results across {} loaded files.\n=================================",
        "save_cancel": "Save operation cancelled by user.",
        "save_success_log": "✅ Done! Results saved to: {}",
        "save_success_box": "Extraction completed successfully!\nSaved {} results in {}",
        "save_error": "Error saving file: {}",
        "save_dialog_title": "Choose where to save results",
        "format_label": "3. Export Format:",
        
        "inst_ecri": (
            "📌 INSTRUCTIONS FOR ECRI:\n\n"
            "1. Open ECRI via the link below and perform your search.\n"
            "2. In the 'Results per page' dropdown, select 'All Results'.\n"
            "3. Scroll to the very bottom of the page to ensure all results are loaded.\n"
            "4. Use the free 'SingleFile' extension (link below) to download the HTML.\n"
            "5. Use this program ('Browse HTML files...') to load the perfectly saved file.\n"
            "6. Click 'Extract and save to Excel' to begin extraction.\n"
        ),
        "inst_gc": (
            "📌 INSTRUCTIONS FOR GUIDELINE CENTRAL:\n\n"
            "1. Open Guideline Central via the link below and enter your search terms.\n"
            "2. Apply the publication date filter on the left to narrow down results.\n"
            "3. Keep scrolling down and clicking 'Load More Results' until you have\n"
            "   visually loaded all relevant results on the page.\n"
            "4. Only then, click the 'SingleFile' extension at the top of your browser.\n"
            "5. Load the downloaded HTML into this software to generate the Excel file!"
        ),
        "inst_trip": (
            "📌 INSTRUCTIONS FOR TRIP DATABASE:\n\n"
            "1. Search on Trip Database (use the convenient link below to open the site).\n"
            "2. Click 'Guidelines' in the left menu to filter only for guidelines!\n"
            "3. Trip shows results across multiple pages (1, 2, 3...). ATTENTION: Use the SingleFile\n"
            "   extension (link below) to save EACH INDIVIDUAL HTML PAGE.\n"
            "4. In this program click 'Browse HTML files...' and SELECT ALL THE FILES you saved\n"
            "   at once. We will merge them for you into a single Excel file!"
        )
    }
}

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.lang = "en"  # Default language is English
        self.t = TRANSLATIONS[self.lang]

        self.title(self.t["title"])
        self.geometry("850x700")

        # Configurazione grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Frame principale
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(1, weight=1)

        # === HEADER (Language Selector) ===
        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.header_frame.grid_columnconfigure(0, weight=1)

        self.combo_lang = ctk.CTkOptionMenu(
            self.header_frame, 
            values=["🇬🇧 English", "🇮🇹 Italiano"], 
            command=self.change_language, 
            width=130
        )
        self.combo_lang.grid(row=0, column=1, sticky="e", pady=(0, 10))
        self.combo_lang.set("🇬🇧 English")

        # === 1. ISTRUZIONI CHIARE ===
        self.instruction_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.instruction_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=(5, 10), sticky="w")
        
        self.lbl_instructions = ctk.CTkLabel(
            self.instruction_frame, 
            text="", 
            justify="left", 
            font=ctk.CTkFont(size=13),
            text_color="#ADD8E6"
        )
        self.lbl_instructions.grid(row=0, column=0, sticky="w")

        # Label per link cliccabile a SingleFile (nascosta di default)
        self.lbl_link = ctk.CTkLabel(
            self.instruction_frame,
            text="",
            justify="left",
            font=ctk.CTkFont(size=13, weight="bold", underline=True),
            text_color="#00BFFF",
            cursor="hand2"
        )
        self.lbl_link.grid(row=1, column=0, sticky="w", pady=(5, 0))
        self.lbl_link.bind("<Button-1>", lambda e: self.open_singlefile_link())
        self.lbl_link.grid_remove() # Nascosta all'inizio

        # Label per link Dinamico al sito web
        self.lbl_site_link = ctk.CTkLabel(
            self.instruction_frame,
            text="",
            justify="left",
            font=ctk.CTkFont(size=13, weight="bold", underline=True),
            text_color="#00FFAA",
            cursor="hand2"
        )
        self.lbl_site_link.grid(row=2, column=0, sticky="w", pady=(5, 0))
        self.lbl_site_link.grid_remove()

        # Separator
        self.separator = ctk.CTkFrame(self.main_frame, height=2, fg_color="gray30")
        self.separator.grid(row=2, column=0, columnspan=2, padx=20, pady=5, sticky="ew")

        # === 2. SELEZIONE SITO ===
        self.label_site = ctk.CTkLabel(self.main_frame, text=self.t["site_label"], font=ctk.CTkFont(size=14, weight="bold"))
        self.label_site.grid(row=3, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.combo_site = ctk.CTkComboBox(self.main_frame, values=["Trip Database", "ECRI", "Guideline Central"], width=300, command=self.update_instructions)
        self.combo_site.grid(row=3, column=1, padx=20, pady=(20, 5), sticky="w")
        
        # === 3. SELEZIONE FILE HTML ===
        self.label_file = ctk.CTkLabel(self.main_frame, text=self.t["file_label"], font=ctk.CTkFont(size=14, weight="bold"))
        self.label_file.grid(row=4, column=0, padx=20, pady=(15, 5), sticky="w")
 
        self.btn_browse = ctk.CTkButton(self.main_frame, text=self.t["btn_browse"], command=self.browse_html)
        self.btn_browse.grid(row=4, column=1, padx=20, pady=(15, 5), sticky="w")
        
        # === 4. SELEZIONE FORMATO ===
        self.label_format = ctk.CTkLabel(self.main_frame, text=self.t["format_label"], font=ctk.CTkFont(size=14, weight="bold"))
        self.label_format.grid(row=5, column=0, padx=20, pady=(15, 5), sticky="w")

        self.combo_format = ctk.CTkComboBox(self.main_frame, values=["CSV (PubMed / Rayyan compatibile)", "Excel (.xlsx)"], width=300)
        self.combo_format.grid(row=5, column=1, padx=20, pady=(15, 5), sticky="w")
        self.combo_format.set("CSV (PubMed / Rayyan compatibile)")

        self.lbl_selected_file = ctk.CTkLabel(self.main_frame, text=self.t["no_file"], text_color="gray")
        self.lbl_selected_file.grid(row=6, column=1, padx=20, pady=0, sticky="w")
        self.selected_html_paths = []

        # === 5. AZIONE ===
        self.btn_extract = ctk.CTkButton(
            self.main_frame, 
            text=self.t["btn_extract"], 
            font=ctk.CTkFont(size=14, weight="bold"), 
            height=45, 
            width=250,
            corner_radius=8,
            fg_color="green", 
            hover_color="darkgreen", 
            command=self.start_extraction
        )
        self.btn_extract.grid(row=7, column=0, columnspan=2, padx=20, pady=(30, 10))

        # === 6. LOG & INFO ===
        self.log_box = ctk.CTkTextbox(self.main_frame, height=200)
        self.log_box.grid(row=8, column=0, columnspan=2, padx=20, pady=(10, 20), sticky="nsew")
        self.main_frame.grid_rowconfigure(8, weight=1)

        # Initial instruction update
        self.combo_site.set("Trip Database")
        self.update_instructions("Trip Database")

    def change_language(self, choice):
        if "English" in choice:
            self.lang = "en"
        else:
            self.lang = "it"
            
        self.t = TRANSLATIONS[self.lang]
        self.update_ui_text()

    def update_ui_text(self):
        self.title(self.t["title"])
        self.label_site.configure(text=self.t["site_label"])
        self.label_file.configure(text=self.t["file_label"])
        self.btn_browse.configure(text=self.t["btn_browse"])
        self.label_format.configure(text=self.t["format_label"])
        
        # Aggiorna contatore stringa selezionati
        if not self.selected_html_paths:
            self.lbl_selected_file.configure(text=self.t["no_file"])
        else:
            if len(self.selected_html_paths) == 1:
                self.lbl_selected_file.configure(text=os.path.basename(self.selected_html_paths[0]))
            else:
                self.lbl_selected_file.configure(text=self.t["files_ready"].format(len(self.selected_html_paths)))
                
        self.btn_extract.configure(text=self.t["btn_extract"])
        
        # Trigger an update of instructions so it gets redrawn with the right language
        self.update_instructions(self.combo_site.get())

    def log(self, text):
        self.log_box.insert("end", text + "\n")
        self.log_box.see("end")

    def open_singlefile_link(self):
        webbrowser.open("https://chrome.google.com/webstore/detail/singlefile/mpiodijhokgodhhofbcjdecpffjipkle")

    def update_instructions(self, site_name):
        self.lbl_link.grid_remove()
        if hasattr(self, 'lbl_site_link'):
            self.lbl_site_link.grid_remove()

        if site_name == "ECRI":
            self.lbl_instructions.configure(text=self.t["inst_ecri"])
            self.lbl_site_link.configure(text=self.t["ecri_link"])
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://guidelines.ecri.org/"))
            self.lbl_site_link.grid()
            self.lbl_link.configure(text=self.t["singlefile_link"])
            self.lbl_link.grid()
            
        elif site_name == "Guideline Central":
            self.lbl_instructions.configure(text=self.t["inst_gc"])
            self.lbl_site_link.configure(text=self.t["gc_link"])
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://www.guidelinecentral.com/guidelines/"))
            self.lbl_site_link.grid()
            self.lbl_link.configure(text=self.t["singlefile_link"])
            self.lbl_link.grid()
            
        else: # Trip Database o altri
            self.lbl_instructions.configure(text=self.t["inst_trip"])
            self.lbl_site_link.configure(text=self.t["trip_link"])
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://www.tripdatabase.com/"))
            self.lbl_site_link.grid()
            self.lbl_link.configure(text=self.t["singlefile_link"])
            self.lbl_link.grid()

    def browse_html(self):
        filenames = filedialog.askopenfilenames(title="HTML", filetypes=(("HTML files", "*.html *.htm"), ("All files", "*.*")))
        if filenames:
            self.selected_html_paths = filenames
            if len(filenames) == 1:
                self.lbl_selected_file.configure(text=os.path.basename(filenames[0]), text_color="white")
            else:
                self.lbl_selected_file.configure(text=self.t["files_ready"].format(len(filenames)), text_color="#00FFAA")

    def start_extraction(self):
        site = self.combo_site.get()
        
        if not self.selected_html_paths:
            messagebox.showerror("Error", self.t["error_no_file"])
            return

        self.log(self.t["log_start"].format(site))
        self.btn_extract.configure(state="disabled")
        
        threading.Thread(target=self.run_extraction, args=(site,), daemon=True).start()

    def run_extraction(self, site):
        all_results = []
        
        for path in self.selected_html_paths:
            self.log(self.t["log_reading"].format(os.path.basename(path)))
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    html_content = f.read()
            except Exception as e:
                self.log(self.t["log_error_read"].format(os.path.basename(path), e))
                continue
                
            self.log(self.t["log_parsing"])
            results = []
            try:
                if site == "Trip Database":
                    results = trip_database.extract(html_content)
                elif site == "ECRI":
                    results = ecri.extract(html_content)
                elif site == "Guideline Central":
                    results = guideline_central.extract(html_content)
            except Exception as e:
                self.log(self.t["log_error_parse"].format(os.path.basename(path), e))
                continue
                
            self.log(self.t["log_found"].format(len(results)))
            all_results.extend(results)

        if not all_results:
            self.log(self.t["log_zero"])
            self.btn_extract.configure(state="normal")
            return

        unique_results = []
        seen_links = set()
        for res in all_results:
            link = res.get("url", "")
            if not link or link not in seen_links:
                if link:
                    seen_links.add(link)
                unique_results.append(res)

        self.log(self.t["log_totals"].format(len(unique_results), len(self.selected_html_paths)))
        
        export_format = self.combo_format.get()
        is_csv = "CSV" in export_format
        
        ext = ".csv" if is_csv else ".xlsx"
        ftypes = [("CSV files", "*.csv")] if is_csv else [("Excel files", "*.xlsx")]
        default_name = f"Estrazione_{site.replace(' ', '_')}{ext}"
        
        save_path = filedialog.asksaveasfilename(
            defaultextension=ext,
            initialfile=default_name,
            filetypes=ftypes,
            title=self.t["save_dialog_title"]
        )
        
        if not save_path:
            self.log(self.t["save_cancel"])
            self.btn_extract.configure(state="normal")
            return
            
        try:
            final_data = []
            for idx, res in enumerate(unique_results):
                authors = res.get("authors", "")
                first_author = authors.split(",")[0].strip() if "," in authors else authors.split("&")[0].strip() if "&" in authors else authors
                pub_year = res.get("year", "")
                source = res.get("source", "")
                title = res.get("title", "")
                url = res.get("url", "")
                abstract = res.get("abstract", "Abstract not found")
                
                # Costruiamo una citazione in stile PubMed
                citation = f"{source}. {pub_year if pub_year else 'n.d.'}. Available from: {url}"
                
                row = {
                    "PMID": 100000 + idx + 1,
                    "Title": title,
                    "Authors": authors,
                    "Citation": citation,
                    "First Author": first_author,
                    "Journal/Book": source,
                    "Publication Year": pub_year,
                    "Create Date": res.get("date", pub_year),
                    "PMCID": "",
                    "NIHMS ID": "",
                    "DOI": url,
                    "Abstract": abstract,
                    "URL": url
                }
                final_data.append(row)
            
            df = pd.DataFrame(final_data)
            cols = ["PMID", "Title", "Authors", "Citation", "First Author", "Journal/Book", "Publication Year", "Create Date", "PMCID", "NIHMS ID", "DOI", "Abstract", "URL"]
            df = df[cols]
            
            if is_csv:
                df.to_csv(save_path, index=False, encoding='utf-8')
            else:
                df.to_excel(save_path, index=False)
                
            self.log(self.t["save_success_log"].format(save_path))
            messagebox.showinfo("Success", self.t["save_success_box"].format(len(unique_results), os.path.basename(save_path)))
        except Exception as e:
            self.log(self.t["save_error"].format(e))
            
        self.btn_extract.configure(state="normal")

if __name__ == "__main__":
    app = App()
    app.mainloop()
