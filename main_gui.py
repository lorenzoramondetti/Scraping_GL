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

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Scoping Review Extractor Pro - Zero Errori")
        self.geometry("850x700")

        # Configurazione grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Frame principale
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(1, weight=1)

        # === 1. ISTRUZIONI CHIARE ===
        self.instruction_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.instruction_frame.grid(row=0, column=0, columnspan=2, padx=20, pady=(15, 10), sticky="w")
        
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

        # Separator (Optional, using a frame as a line)
        self.separator = ctk.CTkFrame(self.main_frame, height=2, fg_color="gray30")
        self.separator.grid(row=1, column=0, columnspan=2, padx=20, pady=5, sticky="ew")

        # === 2. SELEZIONE SITO ===
        self.label_site = ctk.CTkLabel(self.main_frame, text="1. Seleziona la Fonte:", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_site.grid(row=2, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.combo_site = ctk.CTkComboBox(self.main_frame, values=["Trip Database", "ECRI", "Guideline Central"], width=300, command=self.update_instructions)
        self.combo_site.grid(row=2, column=1, padx=20, pady=(20, 5), sticky="w")
        
        # Imposta Trip di default e mostra le istruzioni relative
        self.combo_site.set("Trip Database")
        self.update_instructions("Trip Database")

        # === 3. SELEZIONE FILE HTML ===
        self.label_file = ctk.CTkLabel(self.main_frame, text="2. Seleziona il File HTML:", font=ctk.CTkFont(size=14, weight="bold"))
        self.label_file.grid(row=3, column=0, padx=20, pady=(15, 5), sticky="w")

        self.btn_browse = ctk.CTkButton(self.main_frame, text="Sfoglia file HTML...", command=self.browse_html)
        self.btn_browse.grid(row=3, column=1, padx=20, pady=(15, 5), sticky="w")
        
        self.lbl_selected_file = ctk.CTkLabel(self.main_frame, text="Nessun file selezionato.", text_color="gray")
        self.lbl_selected_file.grid(row=4, column=1, padx=20, pady=0, sticky="w")
        self.selected_html_paths = []

        # === 4. AZIONE ===
        self.btn_extract = ctk.CTkButton(
            self.main_frame, 
            text="🚀 ESTRAI E SALVA EXCEL", 
            font=ctk.CTkFont(size=14, weight="bold"), 
            height=45, 
            width=250,
            corner_radius=8,
            fg_color="green", 
            hover_color="darkgreen", 
            command=self.start_extraction
        )
        self.btn_extract.grid(row=5, column=0, columnspan=2, padx=20, pady=(30, 10))

        # === 5. LOG & INFO ===
        self.log_box = ctk.CTkTextbox(self.main_frame, height=200)
        self.log_box.grid(row=6, column=0, columnspan=2, padx=20, pady=(10, 20), sticky="nsew")
        self.main_frame.grid_rowconfigure(6, weight=1)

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
            instructions = (
                "📌 ISTRUZIONI PER ECRI:\n\n"
                "1. Apri ECRI tramite il link qui sotto e fai la tua ricerca.\n"
                "2. Nella casella 'Results per page' seleziona 'All Results'.\n"
                "3. Scorri fino in fondo alla pagina per essere certo che si siano caricati tutti.\n"
                "4. Usa l'estensione gratuita 'SingleFile' (link qui sotto) per scaricare l'HTML.\n"
                "5. Usa questo programma ('Sfoglia file HTML...') per caricare il file perfetto appena salvato.\n"
                "6. Premi su 'Estrai e salva in Excel' per iniziare l'estrazione.\n"
            )
            
            self.lbl_instructions.configure(text=instructions)
            self.lbl_site_link.configure(text="🌍 Clicca qui per aprire il sito di ECRI")
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://guidelines.ecri.org/"))
            self.lbl_site_link.grid()        
            self.lbl_link.configure(text="🔗 Clicca qui per installare l'estensione SingleFile su Chrome/Edge")
            self.lbl_link.grid()
                      
            
            
        elif site_name == "Guideline Central":
            instructions = (
                "📌 ISTRUZIONI PER GUIDELINE CENTRAL:\n\n"
                "1. Apri Guideline Central dal link qui sotto e inserisci i termini di ricerca.\n"
                "2. Metti il filtro per la data di pubblicazione a sinistra per restringere i risultati.\n"
                "3. Continua a scorrere in basso e a premere il pulsante 'Load More Results' finché non hai\n"
                "   visualizzato completamente nella pagina tutti i risultati che ti interessano.\n"
                "4. Solo a questo punto clicca sull'estensione 'SingleFile' in alto nel browser.\n"
                "5. Carica l'HTML scaricato in questo software per generare l'Excel!"
            )
            self.lbl_instructions.configure(text=instructions)
            
            self.lbl_site_link.configure(text="🌍 Clicca qui per aprire il sito di Guideline Central")
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://www.guidelinecentral.com/guidelines/"))
            self.lbl_site_link.grid()

            self.lbl_link.configure(text="🔗 Clicca qui per installare l'estensione SingleFile su Chrome/Edge")
            self.lbl_link.grid()
            
        else: # Trip Database o altri
            instructions = (
                "📌 ISTRUZIONI PER TRIP DATABASE:\n\n"
                "1. Fai la ricerca su Trip Database (usa il comodo link qui sotto per aprire il sito).\n"
                "2. Clicca su 'Guidelines' nel menù a sinistra per filtrare solo le linee guida!\n"
                "3. Trip mostra i risultati su più pagine (1, 2, 3...). ATTENZIONE: Usa l'estensione SingleFile\n"
                "   (link in basso) per salvare OGNI SINGOLA PAGINA HTML.\n"
                "4. In questo programma clicca su 'Sfoglia file HTML...' e SELEZIONA TUTTI I FILE che hai salvato\n"
                "   in un colpo solo. Li uniremo per te in un solo Excel!"
            )
            self.lbl_instructions.configure(text=instructions)
            
            self.lbl_site_link.configure(text="🌍 Clicca qui per aprire il sito di Trip Database")
            self.lbl_site_link.bind("<Button-1>", lambda e: webbrowser.open("https://www.tripdatabase.com/"))
            self.lbl_site_link.grid()
            
            self.lbl_link.configure(text="🔗 Clicca qui per installare l'estensione SingleFile su Chrome/Edge")
            self.lbl_link.grid()

    def browse_html(self):
        filenames = filedialog.askopenfilenames(title="Seleziona le pagine web salvate", filetypes=(("HTML files", "*.html *.htm"), ("All files", "*.*")))
        if filenames:
            self.selected_html_paths = filenames
            if len(filenames) == 1:
                self.lbl_selected_file.configure(text=os.path.basename(filenames[0]), text_color="white")
            else:
                self.lbl_selected_file.configure(text=f"{len(filenames)} file selezionati (pronti all'unione)", text_color="#00FFAA")

    def start_extraction(self):
        site = self.combo_site.get()
        
        if not self.selected_html_paths:
            messagebox.showerror("Errore", "Devi prima selezionare uno o più file HTML scaricati dal sito!")
            return

        self.log(f"--- Inizio Estrazione: {site} ---")
        self.btn_extract.configure(state="disabled")
        
        # Avvia in background per non bloccare la UI
        threading.Thread(target=self.run_extraction, args=(site,), daemon=True).start()

    def run_extraction(self, site):
        all_results = []
        
        # Iteriamo su tutti i file selezionati così da fare il merge se ce ne sono di più (es. Trip)
        for path in self.selected_html_paths:
            self.log(f"Leggendo il file: {os.path.basename(path)}...")
            try:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    html_content = f.read()
            except Exception as e:
                self.log(f"Errore nella lettura del file {os.path.basename(path)}: {e}")
                continue
                
            self.log(f"Analisi dell'HTML in corso...")
            results = []
            try:
                if site == "Trip Database":
                    results = trip_database.extract(html_content)
                elif site == "ECRI":
                    results = ecri.extract(html_content)
                elif site == "Guideline Central":
                    results = guideline_central.extract(html_content)
            except Exception as e:
                self.log(f"Errore durante l'analisi (parsing) di {os.path.basename(path)}: {e}")
                continue
                
            self.log(f"-> Trovati {len(results)} risultati in questo file.")
            all_results.extend(results)

        if not all_results:
            self.log("⚠️ L'estrazione globale ha restituito 0 risultati. Verifica di aver salvato correttamente le pagine dai risultati della ricerca.")
            self.btn_extract.configure(state="normal")
            return

        # Pulizia duplicati tra pagine limitrofe (usando il Link come chiave univoca)
        unique_results = []
        seen_links = set()
        for res in all_results:
            link = res.get("Link alla Linea Guida", "")
            if not link or link not in seen_links:
                if link:
                    seen_links.add(link)
                unique_results.append(res)

        # 3. SALVATAGGIO IN EXCEL
        self.log(f"\n=================================")
        self.log(f"Trovati {len(unique_results)} risultati unici in totale su {len(self.selected_html_paths)} file caricati.")
        self.log(f"=================================")
        
        default_name = f"Estrazione_{site.replace(' ', '_')}.xlsx"
        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile=default_name,
            filetypes=[("Excel files", "*.xlsx")],
            title="Scegli dove salvare i risultati uniti"
        )
        
        if not save_path:
            self.log("Salvataggio annullato dall'utente.")
            self.btn_extract.configure(state="normal")
            return
            
        try:
            df = pd.DataFrame(unique_results)
            df.to_excel(save_path, index=False)
            self.log(f"✅ Fatto! Risultati salvati in: {save_path}")
            messagebox.showinfo("Successo", f"Estrazione completata con successo!\nSalvati {len(unique_results)} risultati in {os.path.basename(save_path)}")
        except Exception as e:
            self.log(f"Errore nel salvare il file Excel: {e}")
            
        self.btn_extract.configure(state="normal")

if __name__ == "__main__":
    app = App()
    app.mainloop()
