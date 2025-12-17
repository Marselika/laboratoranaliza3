#!/usr/bin/env python3
import cdsapi
import os
import time

# Configurare API
url = "https://ads.atmosphere.copernicus.eu/api"
key = "e4ae2d8b-106c-4fa3-87cb-51082d64ae9e"

home_dir = os.path.expanduser("~")
config_file = os.path.join(home_dir, ".cdsapirc")

with open(config_file, 'w') as f:
    f.write(f"url: {url}\n")
    f.write(f"key: {key}\n")

client = cdsapi.Client()

dataset = "cams-europe-air-quality-forecasts-optimised-at-observation-sites"

months = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]
days = [f"{i:02d}" for i in range(1, 32)]
countries = ["italy", "poland", "romania"]

print("=" * 70)
print("DESCĂRCARE DATE 2024 - Italia, Polonia, România")
print("=" * 70)

# Strategy 1: Încercăm lună cu lună pentru toate țările
for month in months:
    output_file = f"air_quality_2024_{month}.csv"

    if os.path.exists(output_file):
        print(f"\n✓ {output_file} există deja")
        continue

    request = {
        "variable": ["nitrogen_dioxide", "particulate_matter_2.5um"],
        "country": countries,
        "type": ["raw"],
        "leadtime_hour": ["0-23"],
        "year": ["2024"],
        "month": [month],
        "day": days
    }

    print(f"\n⏳ Descarc luna {month}/2024 (toate țările)...")

    try:
        result = client.retrieve(dataset, request)
        result.download(output_file)

        if os.path.exists(output_file):
            size = os.path.getsize(output_file) / (1024 * 1024)
            print(f"✓ {output_file} ({size:.2f} MB)")

        time.sleep(3)

    except Exception as e:
        error_msg = str(e)

        # Dacă e prea mare, încearcă țară cu țară
        if "403" in error_msg or "too large" in error_msg or "cost limit" in error_msg:
            print(f"  ✗ Prea mare! Descarc țară cu țară...")

            for country in countries:
                country_file = f"air_quality_{country}_2024_{month}.csv"

                if os.path.exists(country_file):
                    print(f"    ✓ {country_file} există")
                    continue

                request_country = {
                    "variable": ["nitrogen_dioxide", "particulate_matter_2.5um"],
                    "country": [country],
                    "type": ["raw"],
                    "leadtime_hour": ["0-23"],
                    "year": ["2024"],
                    "month": [month],
                    "day": days
                }

                print(f"    ⏳ Descarc {country} - {month}/2024...")

                try:
                    result = client.retrieve(dataset, request_country)
                    result.download(country_file)

                    if os.path.exists(country_file):
                        size = os.path.getsize(country_file) / (1024 * 1024)
                        print(f"    ✓ {country_file} ({size:.2f} MB)")

                    time.sleep(2)

                except Exception as e2:
                    # Dacă tot e prea mare, încearcă săptămână cu săptămână
                    if "403" in str(e2) or "too large" in str(e2):
                        print(f"      ✗ Tot prea mare! Descarc pe săptămâni...")

                        # Împarte luna în 4 săptămâni
                        week_ranges = [
                            days[0:7],  # zilele 1-7
                            days[7:14],  # zilele 8-14
                            days[14:21],  # zilele 15-21
                            days[21:31]  # zilele 22-31
                        ]

                        for week_idx, week_days in enumerate(week_ranges, 1):
                            week_file = f"air_quality_{country}_2024_{month}_w{week_idx}.csv"

                            if os.path.exists(week_file):
                                print(f"        ✓ {week_file} există")
                                continue

                            request_week = {
                                "variable": ["nitrogen_dioxide", "particulate_matter_2.5um"],
                                "country": [country],
                                "type": ["raw"],
                                "leadtime_hour": ["0-23"],
                                "year": ["2024"],
                                "month": [month],
                                "day": week_days
                            }

                            print(f"        ⏳ {country} - {month}/2024 - săptămâna {week_idx}...")

                            try:
                                result = client.retrieve(dataset, request_week)
                                result.download(week_file)

                                if os.path.exists(week_file):
                                    size = os.path.getsize(week_file) / (1024 * 1024)
                                    print(f"        ✓ {week_file} ({size:.2f} MB)")

                                time.sleep(2)

                            except Exception as e3:
                                print(f"        ✗ Eroare: {str(e3)}")
                                continue
                    else:
                        print(f"      ✗ Eroare: {str(e2)}")
                        continue
        else:
            print(f"  ✗ Eroare: {error_msg}")
            continue

print("\n" + "=" * 70)
print("DESCĂRCARE COMPLETĂ!")
print("=" * 70)

import glob

csv_files = sorted(glob.glob("air_quality*2024*.csv"))
total_size = 0

print(f"\nFișiere descărcate: {len(csv_files)}")
for f in csv_files:
    size = os.path.getsize(f) / (1024 * 1024)
    total_size += size
    print(f"  - {f} ({size:.2f} MB)")

print(f"\nTotal: {total_size:.2f} MB")