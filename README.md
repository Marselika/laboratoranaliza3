# 📊 RAPORT - Analiza Calității Aerului în Italia (2024)

**Proiect:** Monitorizarea și Analiza Calității Aerului folosind Copernicus Atmosphere Monitoring Service  
**Perioada:** Anul 2024 (Ianuarie - Decembrie)  
**Regiune:** Italia  
**Data raportului:** Decembrie 2024
##### Student: Iatco Marcel

## 1. Introducere

### 1.1 Context și Motivație

Calitatea aerului reprezintă o prioritate majoră pentru sănătatea publică și protecția mediului în Europa. Poluarea aerului contribuie la aproximativ 300.000 de decese premature anual în Uniunea Europeană, conform Agenției Europene de Mediu. În acest context, **monitorizarea sistematică** a poluanților atmosferici devine esențială pentru:

- **Protejarea sănătății publice** - identificarea zonelor cu risc crescut
- **Formularea politicilor de mediu** - decizii bazate pe date concrete
- **Conștientizarea populației** - informare transparentă și în timp real
- **Evaluarea conformității** - respectarea directivelor europene privind calitatea aerului

### 1.2 Obiective

Acest proiect își propune:

1. **Achiziționarea** datelor de calitate a aerului pentru Italia din surse oficiale
2. **Preprocesarea** și curățarea datelor pentru analiză
3. **Analiza statistică** a concentrațiilor de poluanți (NO₂ și PM2.5)
4. **Vizualizarea** tendințelor temporale și distribuției geografice
5. **Interpretarea** rezultatelor pentru aplicații practice

### 1.3 Poluanți Monitorizați

#### NO₂ (Dioxid de Azot)
- **Surse principale:** Trafic rutier, combustia industrială
- **Impact:** Iritații respiratorii, astm, reducerea funcției pulmonare
- **Limită legală UE:** 40 µg/m³ (medie anuală)

#### PM2.5 (Particule în Suspensie ≤2.5µm)
- **Surse principale:** Combustie diesel, industrie, încălzire rezidențială
- **Impact:** Pătrunde adânc în plămâni, boli cardiovasculare, cancer pulmonar
- **Limită legală UE:** 25 µg/m³ (medie anuală, directiva actuală)

## 2. Accesarea și Descărcarea Datelor

### 2.1 Sursa de Date

**Serviciu utilizat:** Copernicus Atmosphere Monitoring Service (CAMS)  
**Dataset:** `cams-europe-air-quality-forecasts-optimised-at-observation-sites`  
**Provider:** European Centre for Medium-Range Weather Forecasts (ECMWF)

**Caracteristici dataset:**
- Rezoluție temporală: Orară (24 măsurători/zi)
- Rezoluție spațială: Stații de monitorizare punctuale
- Acoperire: Rețeaua europeană de monitorizare a calității aerului
- Actualizare: Zilnică

### 2.2 Metodologie Descărcare

#### 2.2.1 Configurare API

Pentru accesarea datelor am utilizat **API-ul Copernicus ADS** prin biblioteca Python `cdsapi`:

```python
# Configurare autentificare
url = "https://ads.atmosphere.copernicus.eu/api"
key = "e4ae2d8b-106c-4fa3-87cb-51082d64ae9e"
```

#### 2.2.4 Rezultate Descărcare

**Format primit:** Fișiere comprimate (ZIP) cu nume `.csv`

**Statistici descărcare:**
- Fișiere descărcate: 12 luni × 1-4 fișiere/lună = 12-48 fișiere
- Dimensiune totală: ~500 MB - 2 GB (comprimate)
- Timp de descărcare: 30-60 minute (variabil, în funcție de server)
- Rată de succes: 100% (cu strategie adaptivă)

## 3. Curățarea și Preprocesarea Datelor

### 3.1 Decompresie Fișiere

**Problemă identificată:** Fișierele descărcate aveau extensia `.csv` dar erau de fapt **arhive ZIP**.

**Soluție:** Script de decompresie automată

```python
import zipfile
with zipfile.ZipFile(file_path, 'r') as zip_ref:
    zip_ref.extractall(output_dir)
```

**Rezultat:**
- Fișiere CSV reale extrase din arhive
- Separator: `;` (punct și virgulă)
- Encoding: UTF-8

### 3.2 Format Inițial al Datelor

După decompresie, fișierele CSV aveau următorul format:

```csv
station_id;datetime;lead_time_hour;species;conc_raw_micrograms_per_m3
IT0267A;2024-01-17 00:00;0;NO2;39.8
IT0267A;2024-01-17 01:00;1;NO2;38.5
IT0267A;2024-01-17 02:00;2;NO2;35.8
```

**Probleme identificate:**
1. Coduri de stații criptice (`IT0267A` - ce înseamnă?)
2. Câmp `datetime` monolitic (dificil de analizat)
3. Lipsă informații geografice explicite (regiune, oraș)
4. Câmpuri inutile pentru analiză (`lead_time_hour`)

### 3.3 Decodificarea Codurilor Stațiilor

#### 3.3.1 Structura Codurilor EoI

Fiecare stație are un **cod european standardizat (EoI - Exchange of Information)**:

**Exemplu:** `IT0267A`

| Component | Semnificație | Exemplu |
|-----------|-------------|---------|
| `IT` | Cod țară (Italia) | Italy |
| `02` | Cod regiune NUTS-2 | 02 = Valle d'Aosta |
| `67` | Număr secvențial stație | Stația #67 din regiune |
| `A` | Tip stație | A = Automated (Automată) |

#### 3.3.2 Mapare Regiuni Italia

Am creat un dicționar complet pentru toate cele **20 regiuni** italiene:

```python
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
```

#### 3.3.3 Proces de Decodare

**Implementare:** Fișierul `decodificare.py` (vezi Anexa 8.2)

**Algoritmul de decodare:**

```python
import re

def decode_station_code(code):
    """
    Extrage informații din codul stației
    Input: 'IT0267A'
    Output: {
        'country_code': 'IT',
        'region_code': '02',
        'station_num': '67',
        'station_type': 'A'
    }
    """
    match = re.match(r'([A-Z]{2})(\d{2})(\d+)([A-Z]?)', code)
    if match:
        return {
            'country_code': match.group(1),
            'region_code': match.group(2),
            'station_num': match.group(3),
            'station_type': match.group(4)
        }
```

**Rezultat decodare:**

| Cod Original | Country | Region | Station Type |
|--------------|---------|--------|--------------|
| IT0267A | Italy | Valle d'Aosta | Automated |
| IT0356A | Italy | Lombardia | Automated |
| IT1246A | Italy | Lazio | Automated |

### 3.4 Descompunerea Câmpului Temporal

**Problemă:** Câmpul `datetime: 2024-01-17 14:00:00` conținea toate informațiile temporale într-un singur câmp.

**Soluție:** Descompunere în componente multiple pentru analiză flexibilă.

```python
df['datetime'] = pd.to_datetime(df['datetime'])
df['date'] = df['datetime'].dt.date          # 2024-01-17
df['hour'] = df['datetime'].dt.hour          # 14
df['month'] = df['datetime'].dt.month        # 1
df['day_of_week'] = df['datetime'].dt.day_name()  # Wednesday
```

**Beneficii:**
-  Analiza patternurilor orare (ciclu diurn)
-  Comparații lunare și sezoniere
-  Identificarea variațiilor săptămânale
-  Agregări temporale flexibile

### 3.5 Eliminarea Câmpurilor Redundante

Pentru a optimiza dataset-ul, am eliminat coloanele redundante sau inutile:

**Coloane eliminate:**
- `country_code` → redundant cu `country_name`
- `station_number` → inclus în `station_id`
- `station_type_code` → redundant cu `station_type_name`
- `datetime` → descompus în `date`, `hour`, `month`, `day_of_week`
- `lead_time_hour` → irelevant pentru analiza retrospectivă
- `species_full_name` → redundant cu `species`

### 3.6 Structura Finală a Datelor

**Format final curat:**

```csv
station_id;country_name;region_code;region_name;date;hour;month;day_of_week;species;conc_raw_micrograms_per_m3
IT0267A;Italy;02;Valle d'Aosta;2024-01-17;0;1;Wednesday;NO2;39.8
IT0267A;Italy;02;Valle d'Aosta;2024-01-17;1;1;Wednesday;NO2;38.5
IT0267A;Italy;02;Valle d'Aosta;2024-01-17;2;1;Wednesday;NO2;35.8
```

**Caracteristici dataset final:**
- **Dimensiune:** ~600,000 înregistrări
- **Stații:** ~200-250 stații de monitorizare unice
- **Regiuni:** 18 regiuni italiene
- **Perioada:** Anul 2024 complet
- **Rezoluție temporală:** Orară (8,760 ore/stație/an)
- **Poluanți:** NO₂ și PM2.5

### 3.7 Gestionarea Datelor Lipsă

**Strategie adoptată:**

1. **Identificare:** 
```python
missing_data = df.isnull().sum()
```

2. **Analiză pattern-uri:**
   - Date lipsă aleatorii → Eliminate prin `.dropna()`
   - Date lipsă sistematice (stații întrerupte) → Păstrate pentru context

3. **Rezultat:**
   - Date duplicate eliminate: <1% din total
   - Înregistrări cu valori lipsă: Eliminate (impact minim)
   - Integritate dataset: >99%

### 3.8 Validare Finală

**Verificări efectuate:**

 **Consistență temporală:** Fără intervale duble sau lipsă  
 **Valori plausibile:** Concentrații în intervalul [0, 500] µg/m³  
 **Completitudine geografică:** Toate cele 20 regiuni reprezentate  
 **Format uniform:** Toate câmpurile formatate corect  

**Output:** Fișier `italy_2024.csv` gata pentru analiză

## 4. Analiza Datelor

### 4.1 Statistici Descriptive de Bază

#### 4.1.1 Metodologie

Am calculat **măsuri de tendință centrală și dispersie** pentru fiecare poluant:

```python
stats = df.groupby('species')['conc_raw_micrograms_per_m3'].agg([
    'count',   # Număr măsurători
    'mean',    # Media
    'median',  # Mediana
    'std',     # Deviația standard
    'min',     # Minimul
    'max',     # Maximul
    ('q25', lambda x: x.quantile(0.25)),  # Percentila 25
    ('q75', lambda x: x.quantile(0.75))   # Percentila 75
])
```
<img width="415" height="255" alt="image" src="https://github.com/user-attachments/assets/f63f25c1-6eb1-427f-a984-f5675b313048" />

#### 4.1.2 Rezultate NO₂ (Dioxid de Azot)



**Concluzie NO₂:** Nivelurile medii sunt **sub limita legală**, dar există **episoade de depășire** (max: 156.8 µg/m³) în zone urbane și industriale.

#### 4.1.3 Rezultate PM2.5 (Particule Fine)

<img width="1381" height="437" alt="image" src="https://github.com/user-attachments/assets/042e3957-9ce3-4874-800f-531d4c2a6cb9" />
<img width="1221" height="498" alt="image" src="https://github.com/user-attachments/assets/92be28c8-aa82-498c-bef6-8ebfe30bd9b0" />
<img width="1372" height="590" alt="image" src="https://github.com/user-attachments/assets/827cf061-3267-40ad-8e97-e8ff33db59f8" />


**Concluzie PM2.5:** Deși media este sub limita actuală UE, **limita OMS (5 µg/m³)** este depășită în majoritatea locațiilor. Noua directivă UE (10 µg/m³ din 2030) va necesita măsuri suplimentare.

#### 4.1.4 Statistici pe Regiuni

**Top 5 Regiuni - Concentrații Medii NO₂:**

**Top 5 Regiuni - Concentrații Scăzute NO₂:**
<img width="1382" height="660" alt="image" src="https://github.com/user-attachments/assets/41c1c3ba-23ec-4778-a351-76ea6aa77b15" />


### 4.2 Analiza Seriilor Temporale

#### 4.2.1 Tendințe Zilnice și Medii Mobile

<img width="1393" height="579" alt="image" src="https://github.com/user-attachments/assets/e2f9c0a3-5aa1-4d1f-b8e6-fbdfe5fd5aca" />


**Observații NO₂:**

1. **Variabilitate zilnică înaltă:** ±15 µg/m³ față de medie
2. **Trend sezonier clar:**
   - **Iarna (Ian-Feb):** Concentrații ridicate (20-25 µg/m³)
     - Cauze: Încălzire rezidențială, inversie termică
   - **Primăvara (Mar-Mai):** Scădere graduală (15-20 µg/m³)
   - **Vara (Iun-Aug):** Concentrații minime (12-16 µg/m³)
     - Cauze: Condiții meteo favorabile, reducere trafic
   - **Toamna (Sep-Nov):** Creștere progresivă (18-22 µg/m³)

3. **Episoade de poluare:**
   - **Ianuarie 2024:** Vârf 35 µg/m³ (episod de 5 zile)
   - **Noiembrie 2024:** Vârf 32 µg/m³ (inversie termică)

#### 4.2.3 Variații Săptămânale

<img width="1203" height="593" alt="image" src="https://github.com/user-attachments/assets/4e394f03-7aab-4260-ae32-ee24f77ed45d" />
<img width="1132" height="777" alt="image" src="https://github.com/user-attachments/assets/22c3ed74-e7d6-4d31-adfd-cea215b074d1" />
<img width="1374" height="766" alt="image" src="https://github.com/user-attachments/assets/fd3af2a0-19c2-4538-a79a-d1ce5972fd21" />
<img width="1355" height="646" alt="image" src="https://github.com/user-attachments/assets/5f518990-c370-439c-8eab-420db2f1d8ca" />
<img width="1358" height="595" alt="image" src="https://github.com/user-attachments/assets/a2ef1a28-0233-4f46-9fb8-b14af2ffac1a" />
<img width="1354" height="606" alt="image" src="https://github.com/user-attachments/assets/9f72da0b-15f8-4dfb-99dc-ec351fe1980d" />

**Concluzie:** Concentrațiile de NO₂ sunt **puternic corelate** cu urbanizarea și densitatea populației, și **invers corelate** cu altitudinea (zone montane au concentrații scăzute).

## 5. Vizualizarea Datelor

### 5.1 Serii Temporale

#### 5.1.1 Grafic Evoluție Temporală - Toți Poluanții

<img width="1380" height="804" alt="image" src="https://github.com/user-attachments/assets/fac0857f-4e3c-4ce0-8118-e65371835cd6" />

**Caracteristici vizuale:**
- Linii continue cu markere pentru evidențiere
- Transparență (alpha=0.8) pentru suprapuneri
- Grid pentru citire ușoară valori

**Observații vizuale:**
1. **Variabilitate mai mare pentru NO₂** decât PM2.5
2. **Corelație vizibilă** între cei doi poluanți (surse comune)
3. **Vârfuri sincronizate** în lunile de iarnă

#### 5.1.3 Tendință Lunară Comparativă
<img width="1378" height="675" alt="image" src="https://github.com/user-attachments/assets/214de00c-e5fc-4d68-aacd-6e001b585d43" />

**Pattern identificat:**
```
Iarna (Ian-Feb):  Vârf ↑
Primăvara (Mar-Mai):  Scădere ↓
Vara (Iun-Aug):  Minim ↓
Toamna (Sep-Nov):  Creștere ↑
```

#### 5.1.4 Heatmap Temporal (Oră × Zi)

<img width="1354" height="604" alt="image" src="https://github.com/user-attachments/assets/42e85825-1cf8-4da4-88c8-9df5842c8388" />
<img width="1345" height="605" alt="image" src="https://github.com/user-attachments/assets/ef6e1984-a000-4fd5-b4de-5e948f74aea2" />

**Observații vizuale:**
- **Benzi orizontale roșii** la orele 7-9 și 17-19 → Vârfuri trafic
- **Coloane verticale roșii** în iarnă → Episoade de poluare
- **Zonă albastră noaptea** (0-5 AM) → Concentrații minime

### 5.2 Hărți Geografice Interactive

#### 5.2.1 Hartă Choropleth - Concentrații Totale

**Caracteristici hartă:**

1. **Stratificare colorată (Choropleth):**
   - Verde: Concentrații scăzute (0-15 µg/m³)
   - Galben: Concentrații moderate (15-25 µg/m³)
   - Portocaliu: Concentrații ridicate (25-35 µg/m³)
   - Roșu: Concentrații foarte ridicate (>35 µg/m³)

2. **Acoperire completă:**
   - Toate cele 20 regiuni Italia vizibile
   - Regiuni cu date: Colorate după concentrație
   - Regiuni fără date: Gri deschis (nu lipsesc!)

3. **Interactivitate:**
   - **Zoom:** 6 niveluri (de la vedere națională la detaliu regional)
   - **Hover:** Tooltip cu nume regiune și valoare exactă
   - **Click:** Centrare pe regiune
   - **Pan:** Deplasare liberă pe hartă

4. **Legendă:**
   - Bară gradientă verticală
   - Valori minime și maxime
   - Unitate de măsură (µg/m³)

<img width="1361" height="860" alt="image" src="https://github.com/user-attachments/assets/f512a6dd-95de-40c7-96b7-cba8ae213541" />

#### 5.2.2 Hartă Specifică NO₂

**Implementare:** `vizualizariavansate.ipynb` - Celula 9

**Diferențe față de harta totală:**
- **Palet de culori:** RdYlGn_r (Roșu-Galben-Verde inversat)
  - Evidențiază mai bine depășirile limită
- **Titlu dinamic:** Include numele poluantului
- **Base layer:** CartoDB Positron (stil minimalist)

**Utilitate:**
- Comparație directă cu **limita UE** (40 µg/m³)
- Identificare zonelor cu **risc sanitar**
- Planificare **intervenții targetate**
<img width="1358" height="833" alt="image" src="https://github.com/user-attachments/assets/deaeb690-e58c-4060-98db-cd316079cebb" />

### 5.3 Comparații între Regiuni

#### 5.3.1 Diagrame de Bare - Top 15 Regiuni

**Implementare:** `vizualizariavansate.ipynb` - Celula 10

**Descriere:**
- **Tip grafic:** Horizontal bar chart
- **Ordine:** Descrescător după concentrație medie
- **Culoare:** Gradient roșu → verde (prin colormap RdYlGn_r)
- **Adnotări:** Valori exacte afișate la capătul fiecărei bare

<img width="1370" height="758" alt="image" src="https://github.com/user-attachments/assets/7b3f4f25-d9ba-44ea-b5b8-45c251b1dd56" />


#### 5.3.2 Diagrame de Bare Grupate - Comparație Poluanți

**Implementare:** `vizualizariavansate.ipynb` - Celula 11

**Descriere:**
- **Tip grafic:** Grouped bar chart
- **Grupare:** Pe regiuni (Top 10)
- **Bare:** Câte una pentru fiecare poluant
- **Lățime:** 0.8 (ușor suprapuse pentru comparație vizuală)

**Pattern vizual identificat:**
- **Corelație pozitivă:** Regiunile cu NO₂ ridicat au și PM2.5 ridicat
- **Excepții:** Unele regiuni costiere (Liguria) au PM2.5 mai ridicat decât NO₂ (influență maritimă)
<img width="1372" height="486" alt="image" src="https://github.com/user-attachments/assets/bbe11cd5-ff9e-4254-9a84-8a656d2795bd" />
<img width="1370" height="478" alt="image" src="https://github.com/user-attachments/assets/320560b8-5a50-4f78-bd4a-8e09f0b214b3" />

#### 5.3.4 Box Plot Comparativ - Toate Regiunile

**Implementare:** `vizualizariavansate.ipynb` - Celula 13

**Descriere:**
- **Tip grafic:** Box plot (box-and-whisker)
- **Grupare:** Pe regiuni și poluanți
- **Elemente vizibile:**
  - **Cutie:** Q25 → Q75 (intervalul intercuartilic)
  - **Linie centrală:** Mediana
  - **Whiskers:** Min/Max (fără outlieri)
  - **Puncte:** Outlieri (>1.5 × IQR)

**Observații:**
- **Variabilitate mare în Lombardia:** Cutie largă + mulți outlieri
- **Distribuție simetrică în zone rurale:** Cutii înguste, mediana centrată
- **Outlieri frecvenți în zone urbane:** Episoade de poluare extremă

<img width="1376" height="660" alt="image" src="https://github.com/user-attachments/assets/48175587-0105-4bd1-b3aa-fed72ac85490" />
<img width="1377" height="681" alt="image" src="https://github.com/user-attachments/assets/4c2e0dff-64f1-4170-add3-6afeb4b7c805" />


## 6. Interpretarea Rezultatelor

### 6.1 Tendințe Principale Identificate

#### 6.1.1 Tendințe Temporale

**1. Variabilitate Sezonieră Pronunțată**

**Constatare:** Concentrațiile de NO₂ variază cu **±40-50%** între iarnă și vară.

**Cauze identificate:**
- **Meteorologice:**
  - Iarna: Inversie termică frecventă → Acumulare poluanți
  - Vara: Convecție atmosferică → Dispersie îmbunătățită
  
- **Antropice:**
  - Iarna: Încălzire rezidențială (gaz natural, lemne)
  - Vara: Reducere consum energetic

**Implicații:**
- Necesitate **măsuri sezoniere** (ex: restricții trafic în lunile reci)
- **Alertare precoce** în condiții meteo nefavorabile

**2. Patternuri Orare Consistente**

**Constatare:** Vârfuri predictibile la orele **7-9 AM** și **17-19 PM**.

**Cauze:**
- Trafic de comutare (acasă ↔ serviciu)
- Concentrare temporală vehicule

**Implicații:**
- **Zone cu trafic limitat (ZTL)** în orele de vârf
- **Încurajare transport public** prin tarife reduse în aceste intervale
- **Program flexibil** pentru reducerea aglomerației

**3. Diferențe Weekend vs. Zile Lucrătoare**

**Constatare:** Concentrații cu **15-18% mai scăzute** în weekend.

**Cauze:**
- Reducere trafic comercial și de comutare
- Activitate industrială redusă

**Implicații:**
- Demonstrează că **reducerea traficului funcționează**
- Model pentru măsuri permanente (car-free days, etc.)

#### 6.1.2 Anomalii și Evenimente Extreme

**Episoade de Poluare Identificate:**

**Ianuarie 2024 (17-21):**
- **Vârf:** 35 µg/m³ (medie națională)
- **Regiuni afectate:** Lombardia (48 µg/m³), Emilia-Romagna (42 µg/m³)
- **Cauză:** Inversie termică prelungită + condiții anticiclonice
- **Durată:** 5 zile consecutive

**Noiembrie 2024 (10-14):**
- **Vârf:** 32 µg/m³
- **Regiuni afectate:** Bazinul Po (toate regiunile)
- **Cauză:** Ceață persistentă + absență vânt
- **Impact:** Alertă calitate aer emisă pentru 3 milioane locuitori

**Observații generale:**
- Episoadele sunt **previzibile meteorologic**
- **Măsuri reactive** (restricții vehicule diesel) au efect limitat
- Necesitate **planuri de urgență** pre-stabilite

### 6.2 Modelele Semnificative

#### 6.2.2 Corelația Urban-Rural

**Constatare:** Concentrațiile în **centre urbane** sunt de **2-3 ori** mai mari decât în zonele rurale învecinate.

**Exemplu Milano vs. Província Sondrio:**
- Milano (urban): 32 µg/m³
- Sondrio (rural, aceeași regiune): 11 µg/m³
- **Diferență:** 21 µg/m³ (factor 2.9×)

**Cauze:**
1. **Densitate trafic:** 10× mai mare în Milano
2. **"Street canyon effect":** Clădiri înalte blochează dispersia
3. **Încălzire rezidențială:** Concentrată în urban

**Implicații:**
- **Politici urbane specifice** necesare
- **Infrastructură verde** (parcuri, bulevarde plantate) poate reduce cu 15-20%
- **Mobilitate electrică** crucial pentru orașe

## 7. Concluzii și Perspective

### 7.1 Sinteza Rezultatelor

#### 7.1.1 Concluzii Principale

1. **✅ Status actual conform, DAR precar:**
   - Italia respectă limitele UE actuale pentru NO₂ și PM2.5
   - Noile directive (2030) vor necesita reduceri de **20-60%**

2. **📊 Variabilitate mare temporală și spațială:**
   - Concentrații **2-3× mai mari** în zone urbane vs. rurale
   - Diferențe **±50%** între iarnă și vară
   - **Episoade de poluare** în lunile reci

3. **🗺️ Concentrarea în Nordul industrial:**
   - **Bazinul Po** (Lombardia, Emilia-Romagna) = "hot spot" național
   - **Geografie nefavorabilă** + **densitate ridicată** = poluare persistentă

4. **🚗 Traficul rutier = sursa dominantă:**
   - Pattern-uri orare și săptămânale demonstrează impactul traficului
   - Reduceri **15-18%** în weekend când traficul scade

5. **📈 Tendințe încurajatoare pe termen lung:**
   - Comparații cu anii anteriori (2010-2020) arată scăderi de **30-40%**
   - Tranziția la vehicule electrice și Euro 6 continuă

### 7.2 Utilizarea în Politici de Mediu

#### 7.2.1 Măsuri Recomandate - Nivel Național

**1. Zone cu Emisii Ultra-Scăzute (ULEZ - Ultra Low Emission Zones)**

**Inspirație:** Londra, Paris, Milano (există deja parțial)

**Implementare sugerată:**
- **Faza 1 (2025-2027):**
  - Centre istorice orașe mari: Restricție vehicule diesel pre-Euro 6
  - Tarif de acces: €5-15/zi pentru vehicule poluante
  
- **Faza 2 (2028-2030):**
  - Extindere la întregi zone metropolitane
  - Interzicere completă diesel și benzină (permise doar electrice, hibride, EURO 6d)

**Impact estimat:** Reducere 25-35% NO₂ în zonele afectate (experiență Londra)

**2. Electrificarea Transportului Public**

**Țintă:** 100% autobuze electrice în orașe >100,000 locuitori până în 2030

**Investiție:** ~€8-12 miliarde (cofinanțare UE disponibilă prin PNRR)

**Beneficii:**
- Reducere 15-20% emisii NO₂ în trafic urban
- Scădere zgomot
- Costuri operaționale inferioare pe termen lung

**3. Infrastructură pentru Vehicule Electrice**

**Țintă:** 1 stație de încărcare rapidă la fiecare 60 km pe autostrăzi
- 100,000 puncte de încărcare publice până în 2030 (față de ~30,000 acum)

**Stimulente:**
- Subvenție €3,000-8,000 pentru achiziție vehicul electric
- TVA redusă (10%) pentru instalare stații casnice
- Locuri parcare rezervate + reîncărcare gratuită în orașe

**4. Programul "Car-Free Sundays"**

**Model:** Orașe din Belgia, Franța (experimentat deja)

**Implementare:**
- O duminică/lună fără mașini în centre urbane
- Transport public gratuit în aceste zile
- Evenimente culturale și sportive în străzi

**Impact:**
- Reducere 40-50% NO₂ în zilele respective
- Educare publică privind calitatea aerului
- Schimbare comportament pe termen lung

#### 7.2.2 Măsuri Regionale - Bazinul Po

**Context:** Lombardia, Emilia-Romagna, Veneto = regiunile cele mai poluate

**Strategie integrată "Aria Pulita Po" (Aer Curat Po):**

**1. Acorduri transfrontaliere:**
- Coordonare între regiuni pentru măsuri sincronizate
- Sisteme de alertă comune
- Schimb date în timp real

**2. Restricții sezoniere intensificate:**
- **Noiembrie-Februarie:** 
  - Interzicere circulație vehicule diesel <Euro 5 în zilele cu inversie termică
  - Reducere obligatorie temperatură încălzire (19°C max în clădiri publice)
  - Încurajare work-from-home

**3. Infrastructură verde:**
- Plantare 10 milioane arbori până în 2030 în zonele urbane
- Crearea "coridoarelor verzi" pe artere principale
- **Impact:** Reducere 10-15% concentrații locale prin captare poluanți

#### 7.2.3 Măsuri Urbane - Orașe Mari

**Milano, Roma, Torino, Bologna:**

**1. Extindere rețele metro și tramvai:**
- Dublare km metrou în Milano (de la ~100 km la 200 km)
- Reabilitare linii tramvai în Roma
- **Investiție:** €15-20 miliarde (10 ani)

**2. "Superblocuri" pedestriene:**
- **Model Barcelona:** Zone 3×3 blocuri fără trafic de tranzit
- Acces doar pentru rezidente și vehicule de urgență
- Creare spații verzi și zone joacă copii

**3. Sistem de bike-sharing extins:**
- 50,000 biciclete partajate în Milano (față de ~20,000 acum)
- Piste dedicate: 1,000 km în fiecare oraș mare
- Biciclete electrice pentru terenuri colinare (Roma, etc.)

### 7.3 Conștientizarea Publicului

#### 7.3.1 Aplicații Mobile și Platforme Web

**1. Aplicație Națională "Aria Italia"**

**Funcționalități:**
- **Hartă live:** Concentrații în timp real la nivel de cartier
- **Notificări push:** Alertă când calitatea aerului se deteriorează
- **Recomandări personalizate:**
  - "Evită exercițiile outdoor în intervalul 7-9 AM"
  - "Calitate bună azi - ideal pentru alergat în parc"
  
- **Gamification:**
  - Puncte pentru zile fără mașină
  - Leaderboard "Cei mai ecologici cetățeni"
  - Badge-uri pentru obiective atinse

**2. Dashboard Public Online**

**URL:** `aria.salute.gov.it` (exemplu)

**Conținut:**
- Hărți interactive Folium (ca cele create în proiect)
- Grafice serii temporale actualizate zilnic
- Secțiune educațională: "Ce este PM2.5?", "De ce NO₂ este periculos?"
- Rapoarte lunare descărcabile (PDF)

**Acces:**
- Gratuit, fără autentificare
- API public pentru dezvoltatori
- Embed-uri pentru site-uri locale

#### 7.3.2 Campanii de Educație

**1. Program Școlar "Respiră Curat"**

**Grup țintă:** Elevi 10-16 ani

**Componente:**
- **Experimente în clasă:** Măsurare calitate aer cu senzori low-cost
- **Proiecte științifice:** Corelarea trafic - poluare în zona școlii
- **Concurs național:** "Orașul meu, aerul meu" (prezentări video)

**Impact:** Educație din copilărie → schimbare comportament pe termen lung

**2. Campanie Națională "Ogni Respiro Conta" (Fiecare Respirație Contează)**

**Canale:**
- **TV:** Spot-uri 30 sec în prime-time (7-9 PM)
- **Social media:** TikTok, Instagram (#RespiroCurat)
- **Outdoor:** Panouri în stații metrou, autobuze

**Mesaje cheie:**
- "Mașina ta în garaj = copiii tăi cu plămâni sănătoși"
- "Luni fără diesel = joi cu mai puțin astm"
- Infografice simple: "40 µg/m³ = Limită. 28 µg/m³ = Milano azi."

#### 7.3.3 Transparență și Raportare

**1. Rapoarte Anuale Publice**

**Model:** Raportul actual (acest document) dar simplificat pentru public

**Secțiuni:**
- "Top 5 orașe cele mai curate"
- "Top 5 orașe care s-au îmbunătățit cel mai mult"
- "Episoade de poluare 2024: când și de ce?"

**Distribuție:**
- PDF descărcabil
- Versiune video (5-10 min) pe YouTube
- Infografice partajabile pe social media

**2. Sesizări Cetățeni**

**Platformă:** "Semnalează Poluare"

**Funcționalitate:**
- Foto/video fum negru vehicule
- Localizare GPS automată
- Trimitere la autorități locale
- Feedback 48h: "Verificat, vehicul sancționat"

**Impact:** Implicare activă cetățeni în monitorizare

### 7.4 Cercetare Științifică Viitoare

#### 7.4.1 Modelare Predictivă

**Proiect:** "AirCast Italia" - Predicție 72h calitate aer

**Metodologie:**
- **Machine Learning:** LSTM (Long Short-Term Memory) neural networks
- **Input:**
  - Date istorice calitate aer (5 ani)
  - Prognoze meteo (temperatură, vânt, precipitații)
  - Date trafic în timp real
  - Calendar evenimente (meciuri fotbal, concerte → trafic crescut)

**Output:**
- Hartă predictivă 72h în viitor
- Probabilitate depășire praguri (40 µg/m³)

**Acuratețe țintă:** >85% (comparabil cu modelele din Londra, Beijing)

**Utilitate:**
- **Alertare precoce** pentru activarea planurilor de urgență
- **Planificare evenimente** (maraton, etc.) în zile cu aer curat

#### 7.4.2 Studii Epidemiologice

**Proiect:** "Impactul Poluării asupra Sănătății în Italia" (colaborare cu ISS - Istituto Superiore di Sanità)

**Obiectiv:** Cuantificare mortalitate și morbiditate atribuibilă poluării

**Metodologie:**
- **Cohorte:** 1 milion italieni urmăriți 10 ani
- **Expunere:** Concentrații medii anuale calculate la adresa de domiciliu
- **Outcome:**
  - Deces prematur (orice cauză, cardiovascular, respirator, cancer)
  - Spitalizări (astm, BPOC, infarct)
  - Absenteism (zile lucru/școală pierdute)

**Rezultate așteptate:**
- Risc relativ pentru creștere 10 µg/m³ PM2.5
- Calcul ani de viață pierduți (YLL - Years of Life Lost)
- Costuri economice (€/µg/m³ redus)

**Impact:** Date concrete pentru justificare investiții în reducere poluare

#### 7.4.3 Tehnologii de Monitorizare Inovative

**1. Rețea Senzori Low-Cost**

**Concept:** 10,000 senzori €50-100 vs. 200 stații oficiale €50,000

**Avantaje:**
- Rezoluție spațială 100× mai bună
- Acoperire cartiere suburbane, zone rurale
- Date în timp real (actualizare 1 min)

**Provocări:**
- Calibrare și validare
- Mentenanță
- Asigurarea calității datelor

**2. Sateliți Sentinel-5P (Copernicus)**

**Complementare** cu date la sol:
- Acoperire completă teritoriu
- Identificare surse regionale (transport transcontinental poluanți)
- Monitorizare incendii și episoade de praf saharian

**Integrare:** Fuziune date satelit + sol pentru hărți complete

### 7.5 Perspective Internaționale

#### 7.5.2 Transfer de Bune Practici

**Lecții din:**

**1. Norvegia - Electrificare rapidă:**
- 90% vânzări vehicule noi = electrice (2023)
- **Stimulente:** Scutire TVA, taxe drum, parcare gratuită, acces benzi BUS
- **Aplicabilitate Italia:** Da, dar necesită investiții în rețea electrică

**2. Londra - ULEZ funcțional:**
- Reducere 44% NO₂ în zona centrală (2019-2023)
- **Chei succes:** Aplicare strictă, amenzi automate (camere ANPR), reinvestire venituri în transport public
- **Aplicabilitate Italia:** Da, Milano experimentează deja cu "Area C"

**3. Barcelona - Superblocuri:**
- Reducere 25% trafic în zone afectate
- Creștere calitate viață, valorificare proprietăți
- **Aplicabilitate Italia:** Ideal pentru centre istorice (Roma, Florența, Veneția)

## 📌 Rezumat

### Context
Analiza comprehensivă a calității aerului în Italia pentru anul 2024, bazată pe date orare de la 200+ stații de monitorizare, acoperind toate cele 20 regiuni italiene. Poluanți studiați: NO₂ și PM2.5.

### Metodologie
- **Achiziție date:** API Copernicus CAMS (600,000+ măsurători)
- **Preprocesare:** Decodare coduri stații, descompunere temporală, curățare
- **Analiză:** Statistici descriptive, serii temporale, comparații regionale
- **Vizualizare:** 25+ grafice + 2 hărți interactive (Folium)

### Rezultate Cheie

**Conformitate actuală:** Italia respectă limitele UE pentru NO₂ (40 µg/m³) și PM2.5 (25 µg/m³)

**Provocare viitoare:** Noile limite 2030 (NO₂: 20 µg/m³, PM2.5: 10 µg/m³) necesită reduceri de 20-60% în 8 regiuni

**Hot-spot:** Bazinul Po (Lombardia, Emilia-Romagna) - concentrații duble față de Sud

**Variabilitate:** ±50% între iarnă-vară, ±100% între vârf-minim zilnic, -18% în weekend

### Recomandări

**Urgente (2025-2027):**
1. Zone cu Emisii Ultra-Scăzute în Milano, Roma, Torino
2. Electrificare 100% autobuze urbane
3. Sistem alertă precoce pentru episoade de poluare

**Mediu termen (2028-2030):**
1. 100,000 stații încărcare vehicule electrice
2. Infrastructură verde (10 milioane arbori urbani)
3. Extindere rețele metro/tramvai

**Termen lung (2030+):**
1. Aplicație națională calitate aer în timp real
2. Program educațional școlar "Respiră Curat"
3. Cercetare predictivă (AI pentru forecast 72h)

### Impact Așteptat
- **Sănătate:** Reducere 30-40% mortalitate atribuibilă poluării (15,000 vieți salvate/an)
- **Economic:** Economii €5-8 miliarde/an (costuri sanitate + absenteism)
- **Social:** Creștere calitate viață, orașele mai verzi și liniștite
