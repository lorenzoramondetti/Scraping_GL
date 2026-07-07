from bs4 import BeautifulSoup
import re

def extract(html_content):
    """
    Estrae dati dai risultati web di Guideline Central.
    Basato sull'analisi visuale dello screenshot.
    """
    results = []
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Nello screenshot vediamo "408 results" e sotto una serie di card 
    # es. "Adult and Pediatric Antibiotic Prophylaxis during Vascular..."
    # L'organizzazione è sotto, "Society of Interventional Radiology"
    # Anno/Data sotto: "Published: Sep 28, 2018"
    
    # Selettore specifico per le card di Guideline Central: hanno classe 'result' ma non vogliamo 'result-count'
    cards = soup.find_all(['div', 'li', 'article'], class_=lambda c: c and ('result' in c.lower() or 'card' in c.lower()) and 'count' not in c.lower())
    
    if not cards:
        # Fallback basato sui tag <h> e link
        links = soup.find_all('a', text=re.compile(r'.+', re.I))
        valid_links = []
        for a in links:
            # Check se è un titolo (di solito in h2, h3 o classi tipo = title)
            parent_h = a.find_parent(['h2', 'h3', 'h4'])
            if parent_h or 'title' in a.get('class', []):
                valid_links.append(a)
                
        for a in valid_links:
            titolo = a.get_text(strip=True)
            url = a.get('href', '')
            if url and not url.startswith('http'):
                url = 'https://www.guidelinecentral.com' + url
                
            box = a.find_parent(['div', 'li'])
            if not box: continue
            
            text_content = box.get_text(" ", strip=True)
            
            # Anno "Published: Sep 28, 2018" o simili
            anno_match = re.search(r'Published:.*?([2]\d{3})', text_content, re.IGNORECASE)
            anno = anno_match.group(1) if anno_match else ""
            if not anno:
                anno_match = re.search(r'\b(20\d{2})\b', text_content)
                anno = anno_match.group(1) if anno_match else ""
                
            # Organizzazione: di solito tra il titolo e la dicitura Published
            org = ""
            if anno and "Published" in text_content:
                # Titolo ... Società ... Published ...
                # Regex grossolana:
                org_part = text_content.replace(titolo, "").split("Published")[0].strip()
                if org_part and len(org_part) < 100:
                    org = org_part
                    
            if len(titolo) > 5:
                results.append({
                    "title": titolo,
                    "year": anno,
                    "authors": org,
                    "url": url,
                    "abstract": "Abstract not found"
                })
    else:
        for card in cards:
            title_tag = card.find(['h2', 'h3', 'a'])
            if not title_tag: continue
            
            titolo = title_tag.get_text(strip=True)
            if len(titolo) < 5: continue
            
            a_tag = card.find('a', href=True)
            url = a_tag['href'] if a_tag else ""
            if url and not url.startswith('http'):
                url = 'https://www.guidelinecentral.com' + url
                
            text_content = card.get_text(" ", strip=True)
            
            # 1. Trova Data (es. Apr 29, 2023)
            # Cerchiamo l'intero testo dopo Published:
            anno = ""
            anno_match = re.search(r'Published:\s*(.*?)(?:\s+|$)', text_content, re.IGNORECASE)
            if anno_match:
                # Esempio: "Apr 29, 2023"
                anno = anno_match.group(1).strip()
            
            # Se la regex non pulisce bene, cerca un pattern data standard
            if not anno or len(anno) < 4:
                 anno_match = re.search(r'([A-Za-z]{3}\s+\d{1,2},\s+\d{4})', text_content)
                 anno = anno_match.group(1) if anno_match else ""
            
            if not anno: # Fallback all'anno se tutto il resto fallisce
                anno_match = re.search(r'\b(20\d{2})\b', text_content)
                anno = anno_match.group(1) if anno_match else ""
                
            # 2. Trova Organizzazione (Authors)
            org = ""
            if "Published" in text_content:
                try:
                    # Prendi tra Titolo e Published
                    org_part = text_content.replace(titolo, "").split("Published")[0].strip()
                    # Rimuovi eventuale rumore (es. "252 results") se rimasto nel testo
                    org_part = re.sub(r'\d+\s+results?\s*', '', org_part, flags=re.I).strip()
                    if len(org_part) < 120:
                        org = org_part
                except:
                    pass
                    
            # 3. Estrai solo l'anno NUMERICO per il campo year di Rayyan
            numeric_year = ""
            if anno:
                year_match = re.search(r'\b(20\d{2})\b', anno)
                numeric_year = year_match.group(1) if year_match else ""

            results.append({
                "title": titolo,
                "year": numeric_year,
                "date": anno, # Data completa originale
                "authors": org,
                "url": url,
                "abstract": "Abstract not found",
                "source": "Guideline Central"
            })

    # Pulizia deduplicati
    clean = []
    seen = set()
    for r in results:
        # Filtro per falsi positivi
        if "Logout" in r['title'] or "Cart" in r['title'] or "Filters" in r['title']: continue
        if r['url'] not in seen:
            seen.add(r['url'])
            clean.append(r)
            
    return clean
