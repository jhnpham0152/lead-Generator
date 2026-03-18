import pandas as pd
import os
from datetime import datetime

class SpreadsheetManager:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
    def export_to_excel(self, leads_data, city, industry):
        """
        Exportiert die Leads in eine formatierte Excel-Datei mit zusätzlichen CRM-Spalten.
        """
        if not leads_data:
            print("Keine Leads zum Exportieren vorhanden.")
            return None
            
        df = pd.DataFrame(leads_data)
        
        # Füge leere CRM Spalten für die manuelle Bearbeitung hinzu
        df['Anruf-Status'] = "" # e.g., 'Nicht erreicht', 'Interessiert', 'Kein Interesse', 'Termin vereinbart'
        df['Rückruf am'] = ""
        df['Besonderheiten / Notizen'] = ""
        
        # Sortiere Spalten in einer sinnvollen Reihenfolge
        column_order = [
            'Unternehmen', 'Telefon', 'Adresse', 
            'Sterne', 'Bewertungen (Anzahl)', 
            'KI-Einschätzung', 'Anruf-Status', 
            'Rückruf am', 'Besonderheiten / Notizen',
            'Öffnungszeiten', 'Google Maps URL'
        ]
        
        # Stelle sicher, dass alle Spalten existieren
        for col in column_order:
            if col not in df.columns:
                df[col] = ""
                
        df = df[column_order]
        
        # Dateinamen generieren
        timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"Leads_{industry.replace(' ', '_')}_{city.replace(' ', '_')}_{timestamp}.xlsx"
        filepath = os.path.join(self.output_dir, filename)
        
        # In Excel schreiben
        try:
            # Nutze openpyxl um ggf. später Dropdowns hinzuzufügen 
            # (pandas to_excel reicht für eine einfache Liste)
            writer = pd.ExcelWriter(filepath, engine='openpyxl')
            df.to_excel(writer, index=False, sheet_name='Cold Call Liste')
            
            # TODO: Hier könnte man mit openpyxl DataValidation für das Dropdown 'Anruf-Status' einbauen
            
            writer.close()
            print(f"\nErfolgreich exportiert nach: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Fehler beim Excel-Export: {e}")
            return None
