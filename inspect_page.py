"""Diagnostic : parcourt TOUTE l'application WebTours et releve la structure reelle
de chaque page (frames, champs, liens) + le texte visible + une capture d'ecran.

Usage :  python inspect_page.py
Resultats : reports/page_structure.txt   (a envoyer)
            reports/screens/*.png        (optionnel)
Une etape qui echoue n'arrete pas le parcours : l'erreur est notee et on continue.
"""
import os
import sys
import time

from selenium import webdriver
from selenium.webdriver.common.by import By

from server import DEFAULT_HOME, WebToursServer
from wt import WebTours, unique_username

BASE_URL = os.getenv("WT_URL", "http://127.0.0.1:1080/WebTours")
HOME = os.getenv("WT_HOME", DEFAULT_HOME)
USER = os.getenv("WT_USER", "jojo")
PASSWORD = os.getenv("WT_PASS", "bean")
OUT = os.path.join("reports", "page_structure.txt")
SHOTS = os.path.join("reports", "screens")
ATTRS = ("type", "name", "id", "value", "href", "action", "src", "method")


def describe(el):
    parts = [el.tag_name]
    for attr in ATTRS:
        val = el.get_attribute(attr)
        if val:
            parts.append(f"{attr}={val!r}")
    text = (el.text or "").strip()
    if text and el.tag_name in ("a", "button", "label"):
        parts.append(f"texte={text[:50]!r}")
    return " ".join(parts)


def dump(driver, lines, path="racine", depth=0):
    pad = "  " * depth
    lines.append(f"{pad}--- frame: {path} | url: {driver.current_url}")
    for el in driver.find_elements(By.CSS_SELECTOR, "form, input, select, textarea, button, a"):
        try:
            lines.append(f"{pad}  {describe(el)}")
        except Exception:
            pass
    for i, fr in enumerate(driver.find_elements(By.CSS_SELECTOR, "frame, iframe")):
        name = fr.get_attribute("name") or f"#{i}"
        try:
            driver.switch_to.frame(i)
        except Exception:
            continue
        dump(driver, lines, f"{path}/{name}", depth + 1)
        driver.switch_to.parent_frame()


def main():
    server = WebToursServer(BASE_URL, home=HOME,
                            log_path=os.path.join("reports", "webtours_server.log"))
    server.start()
    os.makedirs(SHOTS, exist_ok=True)
    driver = webdriver.Chrome()
    driver.set_window_size(1280, 900)
    wt = WebTours(driver, BASE_URL)
    lines = []
    counter = [0]

    def step(title, action):
        counter[0] += 1
        lines.append(f"\n===== {counter[0]:02d}. {title} =====")
        try:
            action()
            time.sleep(2.5)
        except Exception as err:
            lines.append(f"(ETAPE EN ERREUR: {str(err).splitlines()[0][:300]})")
            time.sleep(1)
        try:
            driver.switch_to.default_content()
            dump(driver, lines)
            lines.append("TEXTE VISIBLE:\n" + wt.text()[:1500])
            driver.save_screenshot(os.path.join(SHOTS, f"{counter[0]:02d}.png"))
        except Exception as err:
            lines.append(f"(releve impossible: {err})")

    user = unique_username("t")

    def pay():
        wt.wait_for("pay_card")
        for key, val in (("pay_first", "Ahmed"), ("pay_last", "Mahdi"),
                         ("pay_addr1", "Rue12"), ("pay_addr2", "Tunis2000"),
                         ("pay_card", "1234567812345678"), ("pay_exp", "12/30")):
            wt.fill(key, val)
        if wt.visible("pay_pass1", 1):
            wt.fill("pay_pass1", "Ahmed Mahdi")
        wt.click("pay_buy")

    def choose_flight():
        wt.wait_for("fl_outbound")
        wt.click("fl_outbound")
        wt.click("fl_reserve")

    try:
        step("ACCUEIL", lambda: driver.get(BASE_URL + "/index.htm"))
        step("PAGE INSCRIPTION (clic sur sign up now)", lambda: wt.click("signup_link"))
        step(f"APRES INSCRIPTION (utilisateur {user})",
             lambda: wt.signup(user, "1234", first="Ahmed", last="Mahdi",
                               address="Rue12", city="Tunis2000"))
        step("APRES CLIC SUR CONTINUE", lambda: wt.click("su_continue"))
        step(f"CONNEXION AVEC {USER}", lambda: wt.login(USER, PASSWORD))
        step("PAGE FLIGHTS (clic menu Flights)", lambda: wt.click("menu_flights"))
        step("RESULTATS DE RECHERCHE (Denver -> London)", lambda: wt.search_flights())
        step("PAGE DE PAIEMENT (apres choix du vol)", choose_flight)
        step("CONFIRMATION DE RESERVATION (apres paiement)", pay)
        step("ITINERAIRE (clic menu Itinerary)", lambda: wt.click("menu_itinerary"))
        step("SIGN OFF (clic menu Sign Off)", lambda: wt.click("menu_signoff"))
    finally:
        driver.quit()
        server.stop()
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))
    print(f"\nFichier ecrit : {OUT}")


if __name__ == "__main__":
    sys.exit(main())