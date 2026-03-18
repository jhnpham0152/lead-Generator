import time
from osm_client import search_businesses_osm, filter_osm_leads_without_website
from gemini_ai_client import generate_cold_call_insights
from spreadsheet_manager import SpreadsheetManager
import sys

def main():
    print("="*60)
    print("  GMB Lead Finder für Kaltakquise (ohne Website)")
    print("="*60)
    
    # Für automatisierte Tests Argumente erlauben
    if len(sys.argv) > 2:
        industry = sys.argv[1]
        city = sys.argv[2]
        print(f"Lese Argumente: Branche='{industry}', Stadt='{city}'")
    else:
        try:
            industry = input("\nWelche Branche suchen Sie? (z.B. Dachdecker, Zahnarzt, Friseur): ").strip()
            city = input("In welcher Stadt? (z.B. Berlin, München, Köln): ").strip()
        except EOFError:
            print("Fehler beim Lesen der Eingabe.")
            return

    if not industry or not city:
        print("Fehler: Bitte sowohl Branche als auch Stadt eingeben.")
        return

    print(f"\nSuchen nach: '{industry} in {city}'...")
    
    # 1. OpenStreetMap (Overpass API) Suche
    places = search_businesses_osm(industry, city)
    print(f"Es wurden {len(places)} Ergebnisse in der ersten Suche gefunden.")
    
    if not places:
        print("Keine Ergebnisse gefunden. Bitte überprüfen Sie den API Key oder die Suchbegriffe.")
        return
        
    print("\nPrüfe Details und filtere Unternehmen mit Website aus...")
    
    # 2. Filtern: Nur Orte OHNE Website behalten
    leads = filter_osm_leads_without_website(places)
    
    print(f"\nEs blieben {len(leads)} Leads OHNE Website übrig.")
    
    if not leads:
        print("Alle gefundenen Unternehmen haben bereits eine Website. Beende Vorgang.")
        return
        
    # 3. KI Analyse hinzuschalten (Optional)
    print("\nGeneriere KI-Einschätzungen für die Leads...")
    for idx, lead in enumerate(leads):
        name = lead.get('Unternehmen', 'Unbekannt')
        rating = lead.get('Sterne', 'Keine')
        count = lead.get('Bewertungen (Anzahl)', 0)
        
        print(f"  Analysiere Lead {idx+1}/{len(leads)}: {name}...")
        
        insight = generate_cold_call_insights(
            company_name=name,
            industry=industry,
            rating=rating,
            review_count=count
        )
        lead['KI-Einschätzung'] = insight
        
        # Um Rate Limits der APIs zu respektieren, kurze Pausen einbauen
        time.sleep(1)
        
    # 4. Export nach Excel
    print("\nExportiere die Daten nach Excel...")
    manager = SpreadsheetManager()
    output_file = manager.export_to_excel(leads, city, industry)
    
    if output_file:
         print(f"""
============================================================
ERFOLG! Lead-Liste generiert.
Datei: {output_file}
Sie können diese Datei nun in Excel öffnen.
(Da OpenStreetMap kostenlos ist, fallen hier keine Maps-API Kosten an!)
============================================================
         """)

if __name__ == "__main__":
    main()
