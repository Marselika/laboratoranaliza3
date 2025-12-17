#!/usr/bin/env python3
import pandas as pd
import re

print("=" * 70)
print("DECODARE CODURI STAȚII")
print("=" * 70)

# Încarcă datele
input_file = "ITALY_POLAND_ROMANIA_2024_FINAL.csv"

try:
    # Citește CSV cu separator ;
    df = pd.read_csv(input_file, sep=';')
    print(f"\n✓ Încărcat: {input_file}")
    print(f"✓ Rânduri: {len(df):,}")
    print(f"✓ Coloane: {list(df.columns)}")
except:
    try:
        df = pd.read_csv(input_file)
        print(f"\n✓ Încărcat: {input_file}")
        print(f"✓ Rânduri: {len(df):,}")
    except:
        print(f"\n✗ Nu găsesc fișierul: {input_file}")
        exit(1)


# Decodarea codului EoI
def decode_station_code(code):
    if pd.isna(code) or not isinstance(code, str):
        return {'country_code': None, 'region_code': None, 'station_num': None, 'station_type': None}

    match = re.match(r'([A-Z]{2})(\d{2})(\d+)([A-Z]?)', code)

    if match:
        return {
            'country_code': match.group(1),
            'region_code': match.group(2),
            'station_num': match.group(3),
            'station_type': match.group(4) if match.group(4) else None
        }

    return {'country_code': None, 'region_code': None, 'station_num': None, 'station_type': None}


# Dicționare
country_names = {
    'RO': 'Romania',
    'PL': 'Poland',
    'IT': 'Italy'
}

romania_regions = {
    '01': 'Nord-Vest',
    '02': 'Centru',
    '03': 'Nord-Est',
    '04': 'Sud-Est',
    '05': 'Sud-Muntenia',
    '06': 'București-Ilfov',
    '07': 'Sud-Vest Oltenia',
    '08': 'Vest'
}

poland_regions = {
    '01': 'Dolnośląskie',
    '02': 'Kujawsko-Pomorskie',
    '03': 'Lubelskie',
    '04': 'Lubuskie',
    '05': 'Łódzkie',
    '06': 'Małopolskie',
    '07': 'Mazowieckie',
    '08': 'Opolskie',
    '09': 'Podkarpackie',
    '10': 'Podlaskie',
    '11': 'Pomorskie',
    '12': 'Śląskie',
    '13': 'Świętokrzyskie',
    '14': 'Warmińsko-Mazurskie',
    '15': 'Wielkopolskie',
    '16': 'Zachodniopomorskie'
}

italy_regions = {
    '01': 'Piemonte',
    '02': 'Valle d\'Aosta',
    '03': 'Lombardia',
    '04': 'Trentino-Alto Adige',
    '05': 'Veneto',
    '06': 'Friuli-Venezia Giulia',
    '07': 'Liguria',
    '08': 'Emilia-Romagna',
    '09': 'Toscana',
    '10': 'Umbria',
    '11': 'Marche',
    '12': 'Lazio',
    '13': 'Abruzzo',
    '14': 'Molise',
    '15': 'Campania',
    '16': 'Puglia',
    '17': 'Basilicata',
    '18': 'Calabria',
    '19': 'Sicilia',
    '20': 'Sardegna'
}

station_types = {
    'A': 'Automated',
    'M': 'Manual',
    'B': 'Both',
    'R': 'Remote',
    None: 'Unknown'
}

species_names = {
    'NO2': 'Nitrogen Dioxide',
    'PM2.5': 'Particulate Matter 2.5µm',
    'PM10': 'Particulate Matter 10µm',
    'O3': 'Ozone',
    'CO': 'Carbon Monoxide'
}

print(f"\n⏳ Decodez codurile stațiilor...")

# Decodează station_id
decoded_data = df['station_id'].apply(decode_station_code)
decoded_df = pd.DataFrame(decoded_data.tolist())

# Adaugă coloane noi
df['country_code'] = decoded_df['country_code']
df['country_name'] = df['country_code'].map(country_names)
df['region_code'] = decoded_df['region_code']
df['station_number'] = decoded_df['station_num']
df['station_type_code'] = decoded_df['station_type']
df['station_type_name'] = df['station_type_code'].map(station_types)


# Adaugă numele regiunii
def get_region_name(row):
    if pd.isna(row['country_code']) or pd.isna(row['region_code']):
        return None

    if row['country_code'] == 'RO':
        return romania_regions.get(row['region_code'], f"RO-{row['region_code']}")
    elif row['country_code'] == 'PL':
        return poland_regions.get(row['region_code'], f"PL-{row['region_code']}")
    elif row['country_code'] == 'IT':
        return italy_regions.get(row['region_code'], f"IT-{row['region_code']}")

    return None


df['region_name'] = df.apply(get_region_name, axis=1)

# Adaugă numele complet al speciei
df['species_full_name'] = df['species'].map(species_names)

# Convertește datetime în format corect
df['datetime'] = pd.to_datetime(df['datetime'])
df['date'] = df['datetime'].dt.date
df['hour'] = df['datetime'].dt.hour
df['month'] = df['datetime'].dt.month
df['day_of_week'] = df['datetime'].dt.day_name()

# Reordonează coloanele pentru claritate
column_order = [
    'station_id',
    'country_code',
    'country_name',
    'region_code',
    'region_name',
    'station_number',
    'station_type_code',
    'station_type_name',
    'datetime',
    'date',
    'hour',
    'month',
    'day_of_week',
    'lead_time_hour',
    'species',
    'species_full_name',
    'conc_raw_micrograms_per_m3'
]

# Păstrează doar coloanele care există
column_order = [col for col in column_order if col in df.columns]
df = df[column_order]

# Salvează
output_file = "ITALY_POLAND_ROMANIA_2024_DECODED.csv"
df.to_csv(output_file, index=False, sep=';')

size_mb = os.path.getsize(output_file) / (1024 * 1024)

print(f"\n" + "=" * 70)
print("DECODARE COMPLETĂ!")
print("=" * 70)
print(f"\n✓ Fișier nou: {output_file}")
print(f"✓ Dimensiune: {size_mb:.2f} MB")
print(f"✓ Rânduri: {len(df):,}")

print(f"\n📊 Coloane noi adăugate:")
print("  ✓ country_name - Numele țării")
print("  ✓ region_name - Numele regiunii")
print("  ✓ station_type_name - Tipul stației")
print("  ✓ species_full_name - Numele complet al poluantului")
print("  ✓ date, hour, month, day_of_week - Componente temporale")

print(f"\n📍 Distribuție pe țări:")
country_dist = df.groupby('country_name')['station_id'].nunique()
for country, count in country_dist.items():
    print(f"  {country}: {count} stații unice")

print(f"\n🗺️ Top 10 regiuni după număr de măsurători:")
region_dist = df['region_name'].value_counts().head(10)
for region, count in region_dist.items():
    print(f"  {region}: {count:,} măsurători")

print(f"\n🏢 Tipuri stații:")
for stype, count in df['station_type_name'].value_counts().items():
    print(f"  {stype}: {count:,} măsurători")

print(f"\n🔬 Poluanți monitorizați:")
for species, count in df['species'].value_counts().items():
    full_name = species_names.get(species, species)
    print(f"  {species} ({full_name}): {count:,} măsurători")

print(f"\n📅 Perioada datelor:")
print(f"  De la: {df['datetime'].min()}")
print(f"  Până la: {df['datetime'].max()}")

print(f"\n📋 Preview primele 5 rânduri:")
print("=" * 70)
preview_cols = ['station_id', 'country_name', 'region_name', 'datetime',
                'species', 'conc_raw_micrograms_per_m3']
print(df[preview_cols].head(5).to_string(index=False))

print(f"\n✓ Date decodate și gata de analizat!")
print("=" * 70)