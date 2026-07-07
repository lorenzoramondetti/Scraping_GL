from bs4 import BeautifulSoup
import re

def extract(html_content):
    """
    Estrae dati dai file HTML salvati da ECRI Guidelines Trust 
    (Basato su architettura React/Material UI).
    """
    results = []
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Nel nuovo ECRI React, i risultati sono in righe con classe "briefSearchResultItem_searchInfo"
    # Poichè i nomi delle classi hanno hash generati casualmente (es. briefSearchResultItem_searchInfo__1xslO)
    # usiamo una funzione lambda per trovare le classi parziali.
    boxes = soup.find_all('div', class_=lambda c: c and 'briefSearchResultItem_searchInfo' in c)
    
    # Fallback per versioni HTML più vecchie o alternative salvate
    if not boxes:
        boxes = soup.find_all(['li', 'div'], class_=re.compile(r'search-result|result-item|list-group-item', re.I))

    # Fallback estremo se SingleFile non ha catturato i container giusti ma i link sì
    if not boxes:
        # Cerca i link grandi che probabilemente sono titoli
        links = soup.find_all('a', text=re.compile(r'.+', re.I))
        valid_links = []
        for a in links:
            if a.find_parent(['h2', 'h3', 'h4', 'div']) and len(a.get_text(strip=True)) > 15:
                # Controlliamo che l'href sembri un link a una linea guida
                href = a.get('href', '')
                if href and ('/' in href or 'guideline' in href.lower() or '.pdf' in href):
                    boxes.append(a.find_parent('div')) # Usa il contenitore padre come box

    seen = set()
    
    for box in boxes:
        if not box: continue
        
        # 1. Trova il Titolo e il Link
        a_tag = box.find('a', href=True)
        if not a_tag:
             # Cerca a_tag in profondità se il box è un genitore più largo
             a_tags = box.find_all('a', href=True)
             if a_tags: a_tag = a_tags[0]
                
        if a_tag:
            titolo = a_tag.get_text(strip=True)
            # A volte il testo dell'anocra è vuoto ma ha il 'title' (come nello screenshot: title='WHO recommendation...')
            if not titolo and a_tag.has_attr('title'):
                titolo = a_tag['title']
                
            url = a_tag['href']
            if url and not url.startswith('http'):
                url = 'https://guidelines.ecri.org' + url
        else:
            continue
            
        if len(titolo) < 10 or "Logout" in titolo or "Home" in titolo:
            continue
            
        # 2. Estrai il testo completo del box per cercare Anno e Organizzazione
        # Il testo diventerà un array pulito es. ["Titolo", "Guideline ID: 123", "2023 Apr", "Organizzazione (ORG)"]
        text_parts = [p.strip() for p in box.get_text(" | ", strip=True).split(" | ") if p.strip()]
        
        anno = ""
        org = ""
        
        # 3/4. Trova Anno e Organizzazione navigando le parti
        # Di solito: Titolo (0), ID (1), Anno (2), Org (3)
        for i, part in enumerate(text_parts):
            # Troviamo l'anno
            if not anno and re.search(r'\b(199\d|20[0-2]\d)\b', part):
                anno_match = re.search(r'\b(199\d|20[0-2]\d)\b', part)
                anno = anno_match.group(1)
                
                # Se abbiamo trovato l'anno qui, la parte successiva è quasi sempre l'Organizzazione
                if i + 1 < len(text_parts):
                    org = text_parts[i+1].split('.')[0].strip() # Al primo punto
                break
                
        # Se ancora non c'è, proviamo una Regex generica per le parole con parentesi come " (WHO)"
        if not org:
            text_content = " ".join(text_parts)
            org_fallback = re.search(r'([A-Z][A-Za-z\s]+ \([A-Z]+\))', text_content)
            if org_fallback:
                org = org_fallback.group(1)

        if url not in seen:
            seen.add(url)
            results.append({
                "title": titolo,
                "authors": org,
                "year": anno, # Già numerico nel codice esistente
                "date": anno,
                "url": url,
                "abstract": "Abstract not found",
                "source": "ECRI Guidelines Trust"
            })
            
    return results
