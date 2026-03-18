import os
import requests
from dotenv import load_dotenv

load_dotenv()

GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

def search_businesses(query, location):
    """
    Sucht nach Unternehmen basierend auf Branche und Ort (z.B. 'Dachdecker in Berlin').
    """
    if GOOGLE_PLACES_API_KEY == "your_google_maps_api_key_here" or not GOOGLE_PLACES_API_KEY:
         print("WARNUNG: Google Places API Key ist nicht gesetzt.")
         return []

    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {
        'query': f"{query} in {location}",
        'key': GOOGLE_PLACES_API_KEY,
        'language': 'de'
    }

    results = []
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'OK':
            results.extend(data.get('results', []))
            
            # Paginierung, falls mehr als 20 Ergebnisse vorliegen
            # next_page_token handling hier ggf. einbauen
        else:
             print(f"Fehler bei Google Places API: {data.get('status')} - {data.get('error_message', '')}")
             
    except Exception as e:
        print(f"Ausnahme bei API Aufruf: {e}")
        
    return results

def get_place_details(place_id):
    """
    Holt detaillierte Informationen (Website, Telefon etc.) für eine bestimmte Place ID.
    """
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        'place_id': place_id,
        'fields': 'name,formatted_phone_number,website,rating,user_ratings_total,current_opening_hours,url',
        'key': GOOGLE_PLACES_API_KEY,
        'language': 'de'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == 'OK':
            return data.get('result', {})
    except Exception as e:
         print(f"Ausnahme bei Details Aufruf: {e}")
         
    return {}

def filter_leads_without_website(places):
    """
    Filtert die Suchergebnisse und behält nur die ohne Website.
    Da der Text Search oft keine Website mitliefert, holen wir die Details und prüfen.
    """
    leads = []
    for place in places:
        place_id = place.get('place_id')
        name = place.get('name')
        
        print(f"Überprüfe Details für: {name}...")
        details = get_place_details(place_id)
        
        has_website = bool(details.get('website'))
        
        if not has_website:
             # Daten zusammenführen
             lead_data = {
                 'Unternehmen': name,
                 'Adresse': place.get('formatted_address', ''),
                 'Telefon': details.get('formatted_phone_number', 'Nicht verfügbar'),
                 'Sterne': details.get('rating', 'Keine'),
                 'Bewertungen (Anzahl)': details.get('user_ratings_total', 0),
                 'Google Maps URL': details.get('url', f"https://www.google.com/maps/place/?q=place_id:{place_id}"),
             }
             
             # Öffnungszeiten vereinfacht auslesen
             opening_hours = details.get('current_opening_hours', {})
             if opening_hours and 'weekday_text' in opening_hours:
                  lead_data['Öffnungszeiten'] = " | ".join(opening_hours['weekday_text'])
             else:
                  lead_data['Öffnungszeiten'] = "Nicht verfügbar"
                  
             leads.append(lead_data)
             print(f" -> LEAD GEFUNDEN: {name} (Keine Website)")
        else:
             print(f" -> Ignoriert: {name} (Hat bereits eine Website: {details.get('website')})")
             
    return leads
