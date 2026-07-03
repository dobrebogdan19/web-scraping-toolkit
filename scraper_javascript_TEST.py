"""
============================================================
  SCRAPER PLAYWRIGHT — configurat pe un site REAL de practica
  [versiune imbunatatita: coloane Excel auto-latite]
============================================================
Site-ul: quotes.toscrape.com/js
Citatele se incarca prin JavaScript — cazul in care 'requests'
NU merge si ai nevoie de Playwright.

Rulare:
    python -m playwright install       (o singura data)
    python scraper_javascript_TEST.py
============================================================
"""

from playwright.sync_api import sync_playwright
import pandas as pd
import time
import random

# ============================================================
#  CONFIG
# ============================================================
URL_TEMPLATE = "https://quotes.toscrape.com/js/page/{}/"
PAGINA_START = 1
PAGINA_STOP = 3
FISIER_IESIRE = "citate.xlsx"

SELECTOR_ELEMENT = "div.quote"
HEADLESS = True   # pune False daca vrei sa vezi browserul lucrand


# ============================================================
#  EXTRAGEREA (selectorii specifici acestui site)
# ============================================================
def extrage_dintr_o_pagina(page):
    date = page.evaluate("""
        () => {
            const randuri = [];
            const citate = document.querySelectorAll('div.quote');
            citate.forEach(q => {
                const text  = q.querySelector('.text')?.innerText?.trim() || '';
                const autor = q.querySelector('.author')?.innerText?.trim() || '';
                const taguri = Array.from(q.querySelectorAll('.tag'))
                                    .map(t => t.innerText.trim())
                                    .join(', ');
                randuri.push({ Citat: text, Autor: autor, Taguri: taguri });
            });
            return randuri;
        }
    """)
    return date


# ============================================================
#  SALVARE IN EXCEL CU COLOANE AUTO-LATITE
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
#  MOTORUL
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
                page.wait_for_selector(SELECTOR_ELEMENT, timeout=15000)
            except Exception as e:
                print(f"  ! Nu s-au incarcat datele: {e}")
                break

            randuri_pagina = extrage_dintr_o_pagina(page)
            print(f"  Am extras {len(randuri_pagina)} randuri.")

            if not randuri_pagina:
                print("  Pagina goala — opresc.")
                break

            toate_randurile.extend(randuri_pagina)
            time.sleep(random.uniform(1.5, 3.0))

        browser.close()

    if not toate_randurile:
        print("\nNu am extras nimic. Pune HEADLESS=False sa vezi ce se intampla.")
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
