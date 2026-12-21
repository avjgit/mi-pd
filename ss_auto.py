"""Atrod jaunus auto sludinājumus ss.lv pēc kritērijiem.

Uzstādīšana:  pip install requests beautifulsoup4
Palaišana:    python ss_auto.py
"""

import json
import re
import smtplib
import sys
import time
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import urljoin

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import requests
from bs4 import BeautifulSoup

# ---- Iestatījumi ----
CENA_NO, CENA_LIDZ = 4000, 6000
GADS_NO = 2010
ATRUMKARBA = "Manuāl"  # der "Manuāla 6 ātrumi" u. tml.
LAPAS = 1  # cik saraksta lapas skatīt katrai markai
PAUZE = 1.0  # sekundes starp pieprasījumiem

EPASTS = ""  # no šīs adreses un uz to

SAKUMS = "https://www.ss.lv/lv/transport/cars/"
MAPE = Path(__file__).parent
REDZETIE = MAPE / "redzetie.json"
REZULTATS = MAPE / "jauni.txt"
PAROLE = MAPE / "parole.txt"  # Gmail lietotnes parole

sesija = requests.Session()
sesija.headers["User-Agent"] = "Mozilla/5.0 (ss.lv listing monitor)"


def lapa(url):
    time.sleep(PAUZE)
    atbilde = sesija.get(url, timeout=20)
    atbilde.raise_for_status()
    return BeautifulSoup(atbilde.content, "html.parser")


def skaitlis(teksts):
    """'4,480 €' vai '4 480 €' -> 4480; ja cenas nav, None."""
    m = re.search(r"(\d[\d\s,]*)\s*€", teksts)
    return int(re.sub(r"\D", "", m.group(1))) if m else None


def markas():
    saites = set()
    for a in lapa(SAKUMS).find_all("a", href=True):
        url = urljoin(SAKUMS, a["href"])
        m = re.fullmatch(re.escape(SAKUMS) + r"([a-z0-9-]+)/", url)
        if m and m.group(1) not in {
            "new",
            "search",
            "exchange",
            "rss",
            "electric-cars",
        }:
            saites.add(url)
    return sorted(saites)


def var_derēt(rinda):
    """Ātra atsijāšana pēc saraksta rindas, lai neatvērtu lieku sludinājumu."""
    if rinda is None:
        return True
    sunas = [td.get_text(" ", strip=True) for td in rinda.find_all("td")]
    cenas = [skaitlis(s) for s in sunas if re.fullmatch(r"[\d\s,]+€.{0,10}", s)]
    gadi = [int(s) for s in sunas if re.fullmatch(r"(19|20)\d\d", s)]
    if cenas and not CENA_NO <= cenas[-1] <= CENA_LIDZ:
        return False
    if gadi and gadi[0] < GADS_NO:
        return False
    return True


def lauks(soup, nosaukums):
    for td in soup.find_all("td"):
        if td.get_text(strip=True) == nosaukums:
            nakamais = td.find_next_sibling("td")
            if nakamais:
                return nakamais.get_text(" ", strip=True)
    return ""


def parbaudi(url):
    """Atver sludinājumu; atgriež aprakstu, ja tas atbilst, citādi None."""
    s = lapa(url)
    marka = lauks(s, "Marka")
    gads = re.search(r"(19|20)\d\d", lauks(s, "Izlaiduma gads:"))
    karba = lauks(s, "Ātrumkārba:")
    cena = skaitlis(lauks(s, "Cena:"))
    if not (gads and cena):
        return None
    if int(gads.group()) < GADS_NO or not CENA_NO <= cena <= CENA_LIDZ:
        return None
    if ATRUMKARBA not in karba:
        return None
    return (
        f"{marka}, {gads.group()}, {cena} €\n"
        f"  {lauks(s, 'Motors:')}, {karba}, {lauks(s, 'Nobraukums, km:')} km\n"
        f"  {url}"
    )


def lietotnes_parole():
    if not PAROLE.exists():
        raise SystemExit("Trūkst faila parole.txt ar Gmail lietotnes paroli.")
    return "".join(PAROLE.read_text(encoding="utf-8-sig").split())


def sutit(tema, teksts):
    zina = EmailMessage()
    zina["Subject"], zina["From"], zina["To"] = tema, EPASTS, EPASTS
    zina.set_content(teksts)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login(EPASTS, lietotnes_parole())
        smtp.send_message(zina)


def main():
    redzetie = set(json.loads(REDZETIE.read_text())) if REDZETIE.exists() else set()
    jauni = []
    saraksts = markas()
    if not saraksts:
        raise SystemExit("Neatradu nevienu marku. Iespējams, mainījusies lapas uzbūve.")

    for marka in saraksts:
        for n in range(1, LAPAS + 1):
            url = marka if n == 1 else f"{marka}page{n}.html"
            try:
                soup = lapa(url)
            except requests.RequestException as k:
                print("  kļūda:", k)
                continue
            for a in soup.select('a[href*="/msg/lv/transport/cars/"]'):
                sl = urljoin(SAKUMS, a["href"])
                if sl in redzetie or not var_derēt(a.find_parent("tr")):
                    continue
                try:
                    apraksts = parbaudi(sl)
                except requests.RequestException as k:
                    print("  kļūda:", k)
                    continue
                redzetie.add(sl)
                if apraksts:
                    jauni.append(apraksts)

    teksts = f"Jauni sludinājumi ({datetime.now():%d.%m.%Y %H:%M}): {len(jauni)}\n\n"
    teksts += "\n\n".join(jauni)
    REZULTATS.write_text(teksts, encoding="utf-8")
    print("\n" + teksts)
    if jauni and PAROLE.exists():  # bez parole.txt e-pastu nesūta
        sutit(f"ss.lv: jauni auto sludinājumi ({len(jauni)})", teksts)
    # Atzīmē kā redzētus tikai pēc veiksmīgas nosūtīšanas
    REDZETIE.write_text(json.dumps(sorted(redzetie)))


if __name__ == "__main__":
    if "--tests" in sys.argv:
        sutit("ss.lv tests", "E-pasta sūtīšana darbojas.")
        print("Testa e-pasts nosūtīts.")
    else:
        main()
