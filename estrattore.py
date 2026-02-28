import os
import glob
import pandas as pd
import pdfplumber
import re
import logging

# Sopprime gli avvisi (warning) fastidiosi di pdfminer sulla console
logging.getLogger("pdfminer").setLevel(logging.ERROR)

def extract_data_from_pdf(pdf_path):
    """
    Estrae Titolo, Anno, Organizzazione e Link direttamente dai metadati e dai riferimenti
    delle annotazioni(hyperlink) interne al PDF di Trip Database, saltando la ricerca su Google.
    """
    print(f"Estrazione da: {os.path.basename(pdf_path)}")
    results = []
    
    # Pattern per catturare Anno e Organizzazione dalla riga successiva al titolo
    # Tipicamente: "[Tipo Evidenza] [20XX] [Organizzazione] [Eventuale Trip Score]"
    meta_pattern = re.compile(r'^(?:.*?)\s*(20\d{2})\s+(.*?)(?:\s+Trip\s+S.*)?$', re.IGNORECASE)
    
    # URL di sistema di TripDatabase da ignorare
    ignore_urls = [
        'tripdatabase.com/Home', 'tripdatabase.com/ask', 'tripdatabase.com/Searchresult', 
        'tripdatabase.com/!/#', 'tripdatabase.com/About', 'tripdatabase.com/Howtouse',
        'tripdatabase.com/Contact', 'tripdatabase.com/view/evidence', 'tripdatabase.com/Popularsearches',
        'blog.tripdatabase.com', 'tripdatabase.com/Why', 'tripdatabase.com/Terms',
        'tripdatabase.com/Privacy', 'tripdatabase.com/Accessibility', 'tripdatabase.com/Acceptableuse',
        'tripdatabase.com/Cookies', 'zooz-consulting.com', 'tripdatabase.com/!'
    ]
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                if not hasattr(page, 'hyperlinks'):
                    continue
                    
                links = page.hyperlinks
                
                for lnk in links:
                    uri = lnk.get('uri', '')
                    
                    if not uri:
                        continue
                        
                    # Ignora i link dell'interfaccia utente
                    is_ignored = False
                    for iw in ignore_urls:
                        if iw in uri:
                            is_ignored = True
                            break
                    
                    # Ignora anche semplici link alla home o frammenti vuoti
                    if uri == 'https://www.tripdatabase.com/' or uri == 'https://www.tripdatabase.com/!#':
                        is_ignored = True
                        
                    if is_ignored:
                        continue
                        
                    # Estraiamo il titolo dalla bounding box del link
                    # Aggiungiamo un leggero padding di sicurezza
                    pad = 2
                    x0 = max(0, lnk['x0'] - pad)
                    top = max(0, lnk['top'] - pad)
                    x1 = min(page.width, lnk['x1'] + pad)
                    bottom = min(page.height, lnk['bottom'] + pad)
                    
                    # Ignora link che sono confinati nella barra di sinistra (filtri)
                    if x1 < 180:
                        continue
                        
                    title_crop = page.crop((x0, top, x1, bottom))
                    titolo = title_crop.extract_text()
                    
                    if not titolo:
                        continue
                        
                    # Pulizia del titolo (rimuove newline)
                    titolo = " ".join(titolo.replace('\n', ' ').split())
                    
                    # Cerchiamo Anno e Organizzazione subito sotto al titolo
                    # Consideriamo un blocco di 45 punti di altezza per assicurarci di prendere la riga giusta
                    meta_top = bottom
                    meta_bottom = min(page.height, meta_top + 45)
                    meta_crop = page.crop((180, meta_top, page.width, meta_bottom))
                    meta_text = meta_crop.extract_text()
                    
                    anno = ""
                    org = ""
                    
                    if meta_text:
                        meta_lines = [line.strip() for line in meta_text.split('\n') if line.strip()]
                        for line in meta_lines:
                            match = meta_pattern.search(line)
                            if match:
                                anno = match.group(1).strip()
                                org = match.group(2).strip()
                                
                                # Pulizia se catturiamo "Trip Score" o testo simile a destra
                                if 'Trip Score' in org:
                                    org = org.split('Trip Score')[0].strip()
                                elif 'Trip S' in org:
                                    org = org.split('Trip S')[0].strip()
                                break
                    
                    results.append({
                        "Titolo": titolo,
                        "Anno": anno,
                        "Organizzazione": org,
                        "Link Trip Database": uri
                    })
    except Exception as e:
        print(f"❌ Errore nella lettura di {pdf_path}: {e}")
        
    return results

def main():
    # Ottiene la directory in cui si trova lo script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    input_dir = os.path.join(base_dir, "input")
    output_dir = os.path.join(base_dir, "output")
    
    # Crea le cartelle se non esistono
    os.makedirs(input_dir, exist_ok=True)
    os.makedirs(output_dir, exist_ok=True)

    pdf_files = glob.glob(os.path.join(input_dir, "*.pdf"))
    if not pdf_files:
        print(f"Nessun file PDF trovato nella cartella 'input'.")
        print(f"Assicurati di copiare i tuoi file PDF in: {input_dir}")
        return
        
    all_results = []
    
    print(f"Trovati {len(pdf_files)} file PDF. Inizio l'estrazione...")
    for pdf_file in pdf_files:
        extracted = extract_data_from_pdf(pdf_file)
        
        # Rimuove eventuali duplicati o risultati spuri (titoli troppo corti)
        for item in extracted:
            # Controllo di integrita' base
            if len(item['Titolo']) < 5:
                continue
                
            # Verifica che non sia gia' presente
            is_dup = any(x['Titolo'] == item['Titolo'] and x['Link Trip Database'] == item['Link Trip Database'] for x in all_results)
            if not is_dup:
                all_results.append(item)
                
    print(f"\nTrovati e processati {len(all_results)} risultati unici in totale!")
    
    output_excel = os.path.join(output_dir, "risultati_ricerca.xlsx")
    try:
        df = pd.DataFrame(all_results)
        df.to_excel(output_excel, index=False)
        print(f"\nFatto! File Excel salvato con successo in:\n{output_excel}")
    except Exception as e:
        print(f"\nErrore durante il salvataggio dell'Excel: {e}")

if __name__ == "__main__":
    main()
