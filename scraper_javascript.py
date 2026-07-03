"""
============================================================
  SCHELET SCRAPER — versiunea PLAYWRIGHT (site-uri cu JavaScript)
============================================================
Folosește-l când versiunea 'requests' vine cu pagina goală —
adică datele se încarcă prin JavaScript după ce se deschide pagina.
(magazine mari, Google Maps, aplicații web moderne React/Vue/Next).

Playwright pornește un browser adevărat (invizibil), lasă
JavaScriptul să ruleze, așteaptă să apară datele, apoi le citește.
Mai lent decât requests, dar trece prin orice site dinamic.
------------------------------------------------------------
Instalare (o singură dată):
    pip install playwright pandas openpyxl
    playwright install chromium
Rulare:
    python scraper_javascript.py
============================================================
"""

from playwright.sync_api import sync_playwright
import pandas as pd
import time
import random

# ============================================================
#  CONFIG — ASTA SCHIMBI LA FIECARE JOB
# ============================================================
URL_TEMPLATE = "https://example.com/listings?page={}"
PAGINA_START = 1
PAGINA_STOP = 5
FISIER_IESIRE = "rezultate.xlsx"

# Selectorul unui element din listă. Scriptul așteaptă să apară
# ASTA pe pagină înainte să citească (dovada că JS-ul a încărcat datele).
SELECTOR_ELEMENT = "div.card"

# headless=True → browserul e invizibil (normal).
# Pune False când debughezi, ca să vezi cu ochii tăi ce face.
HEADLESS = True


# ============================================================
#  EXTRAGEREA — SELECTORII SPECIFICI SITE-ULUI (te ajut eu aici)
# ============================================================
def extrage_dintr_o_pagina(page):
    """
    Rulează JavaScript în pagină ca să scoată datele din fiecare card.
    Întoarce o listă de dict-uri (un dict = un rând).

    Schimbi doar numele câmpurilor și selectorii din interior.
    """
    date = page.evaluate("""
        () => {
            const randuri = [];
            // Selectorul fiecărui element din listă:
            const carduri = document.querySelectorAll('div.card');
            carduri.forEach(card => {
                // Pentru fiecare câmp: găsești sub-elementul și iei textul.
                // ?. și || '' evită erorile dacă un câmp lipsește.
                const nume    = card.querySelector('h2.title')?.innerText?.trim() || '';
                const pret    = card.querySelector('.price')?.innerText?.trim() || '';
                const telefon = card.querySelector('.phone')?.innerText?.trim() || '';
                randuri.push({ Nume: nume, Pret: pret, Telefon: telefon });
            });
            return randuri;
        }
    """)
    return date


# ============================================================
#  MOTORUL — NU O SCHIMBI
# ============================================================
def ruleaza():
    toate_randurile = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0 Safari/537.36"
        )

        for numar_pagina in range(PAGINA_START, PAGINA_STOP + 1):
            url = URL_TEMPLATE.format(numar_pagina)
            print(f"[Pagina {numar_pagina}] Deschid: {url}")

            try:
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                # Aștept să apară primul element din listă (max 15s).
                # Asta confirmă că JavaScriptul a încărcat datele.
                page.wait_for_selector(SELECTOR_ELEMENT, timeout=15000)
            except Exception as e:
                print(f"  ! Nu s-au încărcat datele pe pagina asta: {e}")
                break

            randuri_pagina = extrage_dintr_o_pagina(page)
            print(f"  Am extras {len(randuri_pagina)} rânduri.")

            if not randuri_pagina:
                print("  Pagină goală — opresc.")
                break

            toate_randurile.extend(randuri_pagina)
            time.sleep(random.uniform(1.5, 3.0))

        browser.close()

    # ---- Salvez ----
    if not toate_randurile:
        print("\nNu am extras nimic. Verifică selectorii sau pune HEADLESS=False să vezi ce se întâmplă.")
        return

    df = pd.DataFrame(toate_randurile)
    print(f"\nTOTAL: {len(df)} rânduri.")

    if FISIER_IESIRE.endswith(".csv"):
        df.to_csv(FISIER_IESIRE, index=False, encoding="utf-8-sig")
    else:
        df.to_excel(FISIER_IESIRE, index=False)
    print(f"Salvat în: {FISIER_IESIRE}")


if __name__ == "__main__":
    ruleaza()
