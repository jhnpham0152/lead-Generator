import requests
import time

def search_businesses_osm(industry_keyword, city):
    """
    Sucht nach Unternehmen in einer Stadt über die kostenlose Overpass API (OpenStreetMap).
    Wir suchen per Regex nach dem Schlüsselwort im Namen oder in bestimmten Kategorien
    (wie craft, shop, office) für die ausgewählte Stadt.
    """
    print(f"Sende Anfrage an OpenStreetMap (kostenlos) für '{industry_keyword}' in {city}...")
    
    # Overpass API kann bei großer Auslastung Timeouts werfen. Wir nutzen Fallback-Server.
    overpass_urls = [
        "http://overpass-api.de/api/interpreter",
        "https://lz4.overpass-api.de/api/interpreter",
        "https://z.overpass-api.de/api/interpreter",
        "https://maps.mail.ru/osm/tools/overpass/api/interpreter"
    ]
    overpass_query = f"""
    [out:json][timeout:50];
    {{{{geocodeArea:{city}}}}}->.searchArea;
    (
      nwr["name"~"{industry_keyword}",i](area.searchArea);
      nwr["craft"~"{industry_keyword}",i](area.searchArea);
      nwr["shop"~"{industry_keyword}",i](area.searchArea);
      nwr["office"~"{industry_keyword}",i](area.searchArea);
      nwr["amenity"~"{industry_keyword}",i](area.searchArea);
    );
    out center;
    """
    
    # Overpass-API Interpreter mag das {{geocodeArea}} Makro oft nur über Overpass Turbo.
    # Da wir rohe API queries senden, lösen wir Nominatim manuell oder nutzen eine Bounding Box.
    # Alternativ: Wir nutzen die `area[name="Stadt"]` aber fangen Fehler durch Kleinschreibung ab.
    
    # Wir probieren eine sehr tolerante Query: Wir suchen nach dem Stadtnamen in addr:city ODER wir nutzen die Bounding Box
    
    # Sicherster Weg ohne Area-Fehler bei der reinen API:
    overpass_query = f"""
    [out:json][timeout:90];
    area["name"~"^{city}$", i]["admin_level"~"2|4|6|8"]->.searchArea;
    (
      node["name"~"{industry_keyword}",i](area.searchArea);
      way["name"~"{industry_keyword}",i](area.searchArea);
      relation["name"~"{industry_keyword}",i](area.searchArea);
      
      node["craft"~"{industry_keyword}",i](area.searchArea);
      way["craft"~"{industry_keyword}",i](area.searchArea);
      relation["craft"~"{industry_keyword}",i](area.searchArea);
      
      node["shop"~"{industry_keyword}",i](area.searchArea);
      way["shop"~"{industry_keyword}",i](area.searchArea);
      relation["shop"~"{industry_keyword}",i](area.searchArea);
    );
    out center tags;
    """
    
    # Wir versuchen es über verschiedene Server, falls einer überlastet ist
    for attempt, url in enumerate(overpass_urls):
        try:
            if attempt > 0:
                print(f"  Versuche alternativen Server ({attempt+1}/{len(overpass_urls)})...")
                time.sleep(2) # Kurze Pause vor Retry
                
            response = requests.post(url, data={'data': overpass_query}, timeout=30)
            
            # Bei 429 (Too Many Requests) oder 504 (Timeout) direkt nächsten Server probieren
            if response.status_code in [429, 504]:
                print(f"  Server überlastet. Code: {response.status_code}")
                continue
                
            response.raise_for_status()
            data = response.json()
            return data.get('elements', [])
            
        except requests.exceptions.Timeout:
            print("  Timeout beim Warten auf Server.")
        except Exception as e:
            print(f"  Fehler bei {url}: {e}")
            
    print("Alle Overpass API Server sind aktuell überlastet. Bitte versuchen Sie es in ein paar Minuten erneut.")
    return []

def filter_osm_leads_without_website(elements):
    """
    Filtert die OSM-Ergebnisse nach fehlender Website und baut die Datenstruktur.
    """
    leads = []
    seen_names = set()
    
    for element in elements:
        tags = element.get('tags', {})
        name = tags.get('name')
        
        if not name:
            continue
            
        website = tags.get('website') or tags.get('contact:website')
        
        if not website:
            if name in seen_names:
                continue # Deduplizieren, falls Node und Way denselben Namen haben
                
            seen_names.add(name)
            
            # Adresse zusammenbauen
            street = tags.get('addr:street', '')
            housenumber = tags.get('addr:housenumber', '')
            postcode = tags.get('addr:postcode', '')
            city_name = tags.get('addr:city', '')
            
            address_parts = [p for p in [f"{street} {housenumber}".strip(), f"{postcode} {city_name}".strip()] if p]
            address = ", ".join(address_parts)
            
            phone = tags.get('phone') or tags.get('contact:phone') or 'Keine Telefonnummer in OSM'
            
            element_type = element.get('type', 'node')
            element_id = element.get('id', '')
            
            lead_data = {
                 'Unternehmen': name,
                 'Adresse': address if address else 'Unbekannte Adresse (siehe Map Link)',
                 'Telefon': phone,
                 'Sterne': 'N/A',
                 'Bewertungen (Anzahl)': 0,
                 'Google Maps URL': f"https://www.openstreetmap.org/{element_type}/{element_id}",
                 'Öffnungszeiten': tags.get('opening_hours', 'Nicht verfügbar')
            }
            leads.append(lead_data)
            print(f" -> LEAD GEFUNDEN: {name} (Keine Website im Register)")
        else:
             print(f" -> Ignoriert: {name} (Hat bereits eine Website hinterlegt: {website})")
             
    return leads
