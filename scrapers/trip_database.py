from bs4 import BeautifulSoup
import re

def extract(html_content):
    """
    Estrae dati (Titolo, Anno, Organizzazione, Link) dai risultati web di Trip Database.
    """
    results = []
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Invece di cercare div specifici che possono cambiare nome classe (es. layout Pro vs Free),
    # cerchiamo direttamente TUTTI i link che sembrano titoli di linee guida.
    for a in soup.find_all('a', href=True):
        href = a['href'].lower()
        text = a.get_text(strip=True)
        
        # Un titolo valido deve essere lungo. I badge/bottoni sono corti.
        if len(text) < 15: continue
        # Il link verso il documento DEVE solitamente contenere delle cifre (l'ID del documento, es. /guideline/1234/)
        if not re.search(r'\d', href): continue
        # Escludiamo link di navigazione, social, login, o ricerca generica
        if any(x in href for x in ['/search', 'twitter', 'facebook', 'mailto:', '/login', '/register', '/about', '/contact']): continue
        # Escludiamo testi palesemente di sistema
        if 'report broken' in text.lower() or 'read more' in text.lower(): continue
        
        # Superati i filtri, lo consideriamo il link della pubblicazione/linea guida!
        title = text
        url = a['href'] if a['href'].startswith('http') else 'https://www.tripdatabase.com' + a['href']
        
        anno = ""
        org = ""
        
        # Cerchiamo i metadati (Anno e Organizzazione) risalendo l'albero DOM
        # Il badge dell'anno o dell'organizzazione si trova di solito vicino al titolo
        parent = a.parent
        for _ in range(4): # Controlliamo fino a 4 livelli genitore sopra il link
            if not parent: break
            
            # Il testo dell'intero blocco genitore
            parent_text = parent.get_text(separator=' ', strip=True)
            
            # 1) Cerchiamo l'anno
            if not anno:
                anno_match = re.search(r'\b(19\d{2}|20\d{2})\b', parent_text)
                if anno_match:
                    anno = anno_match.group(1)
            
            # 2) Quando troviamo l'anno, cerchiamo l'organizzazione (solitamente testuale subito dopo l'anno)
            if anno and not org:
                # Dividiamo il testo per l'anno trovato in modo da prendere ciò che c'è dopo
                parts = parent_text.split(anno)
                if len(parts) > 1:
                    post_anno = parts[-1].strip()
                    # Rimuoviamo eventuali separatori iniziali (es. la barra verticale " | ")
                    post_anno = re.sub(r'^[\|\-\:\;\.\,]\s*', '', post_anno)
                    
                    if post_anno:
                        words = post_anno.split()
                        # L'organizzazione di solito prende le prime parole
                        org = " ".join(words[:4])
                        if org:
                            break # Trovata
            
            parent = parent.parent
            
        results.append({
            "title": title,
            "year": anno, # Già numerico nel codice esistente
            "date": anno, 
            "authors": org,
            "url": url,
            "abstract": "Abstract not found",
            "source": "Trip Database"
        })
        
    # Deduplica i risultati tramite il link (se nella pagina un link appare 2 volte, lo conta 1)
    unique_results = []
    seen = set()
    for r in results:
        if r['url'] not in seen:
            seen.add(r['url'])
            unique_results.append(r)
            
    return unique_results
