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
    
    # Cerchiamo le "cards" (potrebbero essere <li> o <article> o <div> con classe card/result)
    cards = soup.find_all(['div', 'li', 'article'], class_=re.compile(r'result|card|list-item', re.I))
    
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
                    "Titolo": titolo,
                    "Anno": anno,
                    "Organizzazione": org,
                    "Link alla Linea Guida": url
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
            anno_match = re.search(r'Published:.*?([2]\d{3})', text_content, re.IGNORECASE)
            anno = anno_match.group(1) if anno_match else ""
            if not anno:
                anno_match = re.search(r'\b(20\d{2})\b', text_content)
                anno = anno_match.group(1) if anno_match else ""
                
            org = ""
            if "Published" in text_content:
                try:
                    org_part = text_content.replace(titolo, "").split("Published")[0].strip()
                    if len(org_part) < 80:
                        org = org_part
                except:
                    pass
                    
            results.append({
                "Titolo": titolo,
                "Anno": anno,
                "Organizzazione": org,
                "Link alla Linea Guida": url
            })

    # Pulizia deduplicati
    clean = []
    seen = set()
    for r in results:
        # Filtro per falsi positivi
        if "Logout" in r['Titolo'] or "Cart" in r['Titolo'] or "Filters" in r['Titolo']: continue
        if r['Link alla Linea Guida'] not in seen:
            seen.add(r['Link alla Linea Guida'])
            clean.append(r)
            
    return clean
