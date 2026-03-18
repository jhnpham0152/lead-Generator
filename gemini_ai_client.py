import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def generate_cold_call_insights(company_name, industry, rating, review_count):
    """
    Nutzt Gemini AI, um einen kurzen Icebreaker oder Einschätzung für den Cold Call zu generieren.
    """
    if GEMINI_API_KEY == "your_gemini_api_key_here" or not GEMINI_API_KEY:
        return "KI-Einschätzung nicht verfügbar (API Key fehlt)."

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        
        prompt = f"""
        Du bist ein Experte für B2B-Kaltakquise und Webdesign-Verkauf.
        Ich bereite einen Cold Call für folgendes Unternehmen vor:
        Name: {company_name}
        Branche: {industry}
        Bekanntheitsgrad (Google Bewertungen): {rating} Sterne (bei {review_count} Bewertungen). (Falls N/A, beziehe dich nicht auf Bewertungen).
        
        Dieses Unternehmen hat laut Geschäftsregister (OSM/Maps) AKTUELL KEINE WEBSITE!
        
        Aufgabe: 
        1. Formuliere einen SEHR kurzen, sympathischen "Icebreaker" Satz für den Anruf (z.B. direkter Einstieg über die guten Bewertungen, aber fehlende Website).
        2. Gib mir in einem Satz ein starkes Verkaufsargument, warum sie uns brauchen.
        
        Halte es extrem kurz und knackig, geeignet für eine Excel-Tabelle. Format: "Icebreaker: [Text]\nArgument: [Text]"
        """

        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text.strip()
        
    except Exception as e:
        print(f"Fehler bei Gemini API: {e}")
        return "Fehler bei der KI-Generierung."
