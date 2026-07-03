"""
============================================================
  SCHELET SCRAPER — versiunea REQUESTS (site-uri simple/statice)
  [versiune imbunatatita: fix encoding + coloane Excel auto-latite]
============================================================
Foloseste-l pe site-uri unde datele apar in "View Page Source"
(directoare de firme, magazine simple, liste, cataloage).

Pentru un job nou schimbi doar CONFIG + selectorii din
extrage_dintr_o_pagina(). Restul ramane la fel.
------------------------------------------------------------
Instalare (o singura data):
    pip install requests beautifulsoup4 pandas lxml openpyxl
Rulare:
    python scraper_simplu.py
============================================================
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# ============================================================
#  CONFIG — ASTA SCHIMBI LA FIECARE JOB
# ============================================================
URL_TEMPLATE = "https://books.toscrape.com/catalogue/page-{}.html"
PAGINA_START = 1
PAGINA_STOP = 5
FISIER_IESIRE = "rezultate.xlsx"   # sau "rezultate.csv"

PAUZA_MIN = 1.0
PAUZA_MAX = 2.5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0 Safari/537.36"
}


# ============================================================
#  EXTRAGEREA — AICI PUI SELECTORII SPECIFICI SITE-ULUI
# ============================================================
def extrage_dintr_o_pagina(soup):
    randuri = []
    elemente = soup.select("article.product_pod")

    for el in elemente:
        try:
            titlu = el.select_one("h3 a")["title"]
        except (TypeError, AttributeError):
            titlu = ""

        try:
            pret = el.select_one("p.price_color").get_text(strip=True)
        except AttributeError:
            pret = ""

        try:
            stoc = el.select_one("p.instock.availability").get_text(strip=True)
        except AttributeError:
            stoc = ""

        randuri.append({
            "Titlu": titlu,
            "Pret": pret,
            "Stoc": stoc,
        })

    return randuri


# ============================================================
#  SALVARE IN EXCEL CU COLOANE AUTO-LATITE (arata profesionist)
# ============================================================
def salveaza_excel_frumos(df, cale):
    with pd.ExcelWriter(cale, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Date")
        worksheet = writer.sheets["Date"]
        for coloana in worksheet.columns:
            lungime_max = 0
            litera = coloana[0].column_letter
            for celula in coloana:
                if celula.value is not None:
                    lungime_max = max(lungime_max, len(str(celula.value)))
            worksheet.column_dimensions[litera].width = min(lungime_max + 3, 60)


# ============================================================
#  MOTORUL — ASTA NU O SCHIMBI
# ============================================================
def ruleaza():
    toate_randurile = []

    for numar_pagina in range(PAGINA_START, PAGINA_STOP + 1):
        url = URL_TEMPLATE.format(numar_pagina)
        print(f"[Pagina {numar_pagina}] Descarc: {url}")

        try:
            raspuns = requests.get(url, headers=HEADERS, timeout=20)
        except requests.RequestException as e:
            print(f"  ! Eroare de retea: {e}. Trec mai departe.")
            continue

        # FIX ENCODING: fortez interpretarea corecta a caracterelor speciale (GBP, diacritice).
        # Asta rezolva problema cu "Â£" din fata pretului.
        raspuns.encoding = raspuns.apparent_encoding

        if raspuns.status_code == 404:
            print("  Pagina nu exista — probabil am ajuns la capat. Opresc.")
            break
        if raspuns.status_code != 200:
            print(f"  ! Status neasteptat: {raspuns.status_code}. Trec mai departe.")
            continue

        soup = BeautifulSoup(raspuns.text, "lxml")
        randuri_pagina = extrage_dintr_o_pagina(soup)
        print(f"  Am extras {len(randuri_pagina)} randuri.")

        if not randuri_pagina:
            print("  Pagina goala — opresc.")
            break

        toate_randurile.extend(randuri_pagina)
        time.sleep(random.uniform(PAUZA_MIN, PAUZA_MAX))

    if not toate_randurile:
        print("\nNu am extras nimic. Verifica selectorii sau URL-ul.")
        return

    df = pd.DataFrame(toate_randurile)
    print(f"\nTOTAL: {len(df)} randuri.")

    if FISIER_IESIRE.endswith(".csv"):
        df.to_csv(FISIER_IESIRE, index=False, encoding="utf-8-sig")
    else:
        salveaza_excel_frumos(df, FISIER_IESIRE)

    print(f"Salvat in: {FISIER_IESIRE}")


if __name__ == "__main__":
    ruleaza()
