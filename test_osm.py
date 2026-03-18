from osm_client import search_businesses_osm, filter_osm_leads_without_website
import json

industry = "Dachdecker"
city = "Bremen"

print(f"Test OSM Request for {industry} in {city}...")
elements = search_businesses_osm(industry, city)

print(f"Found {len(elements)} elements.")
if len(elements) > 0:
    print(json.dumps(elements[0], indent=2))
    
    leads = filter_osm_leads_without_website(elements)
    print(f"Found {len(leads)} leads without website.")
    if len(leads) > 0:
        print(json.dumps(leads[0], indent=2))
