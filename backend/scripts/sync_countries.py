import json
import os
import sys
import httpx

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from app.core.database import SessionLocal
from app.models.country import Country

def fetch_and_sync_countries():
    print("Fetching from REST Countries API...")
    url = "https://restcountries.com/v3.1/all?fields=name,cca2,cca3,capital,region,subregion,population,flags,translations,independent"
    response = httpx.get(url, timeout=30)
    response.raise_for_status()
    data = response.json()

    # Filter only independent countries and those with a valid tier (handled later, just seed for now)
    valid_countries = [c for c in data if c.get('independent') is True]

    # Calculate tiers based on population
    valid_countries.sort(key=lambda x: x.get('population', 0), reverse=True)

    countries_data = []
    for rank, country_data in enumerate(valid_countries, start=1):
        if rank <= 40:
            tier = 1
        elif rank <= 80:
            tier = 2
        elif rank <= 125:
            tier = 3
        elif rank <= 165:
            tier = 4
        else:
            tier = 5

        capital_list = country_data.get('capital', [])
        capital_en = capital_list[0] if capital_list else None

        # Skip if capital is missing, per requirements for some questions? No, we just insert them all and questions will filter.
        countries_data.append({
            'cca3': country_data.get('cca3'),
            'cca2': country_data.get('cca2'),
            'name_en': country_data['name'].get('common'),
            'name_es': country_data.get('translations', {}).get('spa', {}).get('common', country_data['name'].get('common')),
            'capital_en': capital_en,
            'region': country_data.get('region'),
            'subregion': country_data.get('subregion'),
            'population': country_data.get('population', 0),
            'tier': tier,
            'flag_png': country_data.get('flags', {}).get('png')
        })

    # Save to seed file
    data_dir = os.path.join(os.path.dirname(__file__), "../data")
    os.makedirs(data_dir, exist_ok=True)
    seed_path = os.path.join(data_dir, "countries_seed.json")
    with open(seed_path, "w", encoding="utf-8") as f:
        json.dump(countries_data, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(countries_data)} countries to {seed_path}")

    # Sync to Postgres
    print("Syncing to Postgres...")
    db = SessionLocal()
    try:
        for c_data in countries_data:
            country = db.query(Country).filter(Country.cca3 == c_data['cca3']).first()
            if country:
                for k, v in c_data.items():
                    setattr(country, k, v)
            else:
                country = Country(**c_data)
                db.add(country)
        db.commit()
        print("Sync completed successfully.")
    except Exception as e:
        print(f"Error syncing to DB: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    fetch_and_sync_countries()
