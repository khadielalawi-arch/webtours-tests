"""Helpers Selenium pour WebTours.

WebTours est construit avec des frames (navbar, info, ...). Au lieu de coder
les noms de frames en dur, on cherche chaque element dans TOUTES les frames
(recherche recursive). Tous les selecteurs sont centralises dans LOC :
si un test echoue avec "Element introuvable", corrigez le selecteur ICI,
une seule fois, et tous les tests en profitent.
"""
import time
from datetime import date, timedelta

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select


# Le formulaire de connexion et celui d'inscription ont tous deux un champ
# "username" : on les distingue par la presence du champ "passwordConfirm".
SIGNUP_FORM = "//form[.//input[@name='passwordConfirm']]"
LOGIN_FORM = ("//form[.//input[@name='username'] "
              "and not(.//input[@name='passwordConfirm'])]")
SUBMIT = "//input[@type='image' or @type='submit']"


# Les selecteurs commencant par // sont des XPath, les autres du CSS.
LOC = {
    # --- authentification (formulaire de gauche) ---
    "login_user": [LOGIN_FORM + "//input[@name='username']"],
    "login_pass": [LOGIN_FORM + "//input[@name='password']"],
    "login_btn": ["input[name='login']", "input[name='login.x']", LOGIN_FORM + SUBMIT],
    # --- menu (apres connexion) ---
    "menu_flights": ["a[href*='page=search']", "a[href*='search']"],
    "menu_itinerary": ["a[href*='page=itinerary']", "a[href*='itinerary']"],
    "menu_home": ["a[href*='page=menu']"],
    "menu_signoff": ["a[href*='signOff']"],
    # --- inscription (page Customer Profile) ---
    "signup_link": ["a[href*='getInfo=true']", "//a[contains(.,'sign up now')]"],
    "su_username": [SIGNUP_FORM + "//input[@name='username']"],
    "su_password": [SIGNUP_FORM + "//input[@name='password']"],
    "su_confirm": ["input[name='passwordConfirm']"],
    "su_first": ["input[name='firstName']"],
    "su_last": ["input[name='lastName']"],
    "su_address": ["input[name='address1']"],
    "su_city": ["input[name='address2']"],
    "su_register": ["input[name='register']", "input[name='register.x']", SIGNUP_FORM + SUBMIT],
    "su_continue": ["a[href*='welcome.pl?page=menus']"],
    # --- recherche de vol ---
    "fl_depart": ["select[name='depart']"],
    "fl_arrive": ["select[name='arrive']"],
    "fl_depart_date": ["input[name='departDate']"],
    "fl_return_date": ["input[name='returnDate']"],
    "fl_passengers": ["input[name='numPassengers']"],
    "fl_roundtrip": ["input[name='roundtrip']"],
    "fl_find": ["input[name='findFlights']", "input[name='findFlights.x']"],
    "fl_outbound": ["input[name='outboundFlight']"],
    "fl_reserve": ["input[name='reserveFlights']", "input[name='reserveFlights.x']"],
    # --- paiement ---
    "pay_first": ["input[name='firstName']"],
    "pay_last": ["input[name='lastName']"],
    "pay_addr1": ["input[name='address1']"],
    "pay_addr2": ["input[name='address2']"],
    "pay_pass1": ["input[name='pass1']"],
    "pay_card": ["input[name='creditCard']"],
    "pay_exp": ["input[name='expDate']"],
    "pay_buy": ["input[name='buyFlights']", "input[name='buyFlights.x']"],
    # --- itineraire ---
    "it_check": ["input[type='checkbox'][name^='flightID']", "input[type='checkbox']"],
    "it_cancel": ["input[name='removeFlights']", "input[name='removeFlights.x']"],
}

# Textes affiches par l'application (voir les resultats attendus du prof)
TXT_REGISTERED = "for registering"
TXT_WELCOME = "to the Web Tours reservation pages"
TXT_BOOKED = "Thank you for booking"


def future_date(days=7):
    """Date au format MM/DD/YYYY attendu par WebTours."""
    return (date.today() + timedelta(days=days)).strftime("%m/%d/%Y")


def unique_username(prefix="u"):
    """Username unique, <= 14 caracteres (limite de la spec)."""
    return f"{prefix}{int(time.time() * 1000) % 10**9}"


class WebTours:
    def __init__(self, driver, base_url, timeout=8):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    # ------------------------------------------------------------ bas niveau
    @staticmethod
    def _by(sel):
        return (By.XPATH, sel) if sel.startswith("//") else (By.CSS_SELECTOR, sel)

    def _frame_count(self):
        return len(self.driver.find_elements(By.CSS_SELECTOR, "frame, iframe"))

    def _walk(self, selectors, many=False):
        for sel in selectors:
            els = self.driver.find_elements(*self._by(sel))
            if els:
                return els if many else els[0]
        for i in range(self._frame_count()):
            try:
                self.driver.switch_to.frame(i)
            except Exception:
                continue
            found = self._walk(selectors, many)
            if found:
                return found  # on reste dans la frame de l'element
            self.driver.switch_to.parent_frame()
        return [] if many else None

    def _locate(self, key, many=False):
        self.driver.switch_to.default_content()
        return self._walk(LOC[key], many)

    def find(self, key, timeout=None, required=True):
        end = time.time() + (self.timeout if timeout is None else timeout)
        while True:
            try:
                el = self._locate(key)
            except Exception:  # page en cours de rechargement
                el = None
            if el:
                return el
            if time.time() >= end:
                break
            time.sleep(0.3)
        if required:
            raise AssertionError(f"Element introuvable: {key} {LOC[key]}")
        return None

    def wait_for(self, key, timeout=None):
        return self.find(key, timeout)

    def visible(self, key, timeout=2):
        return self.find(key, timeout, required=False) is not None

    def count(self, key):
        try:
            return len(self._locate(key, many=True))
        except Exception:
            return 0

    def fill(self, key, value):
        el = self.find(key)
        el.clear()
        el.send_keys(str(value))

    def value(self, key):
        return self.find(key).get_attribute("value")

    def click(self, key):
        self.find(key).click()

    def select(self, key, visible_text):
        Select(self.find(key)).select_by_visible_text(visible_text)

    def check(self, key):
        el = self.find(key)
        if not el.is_selected():
            el.click()

    # ------------------------------------------------------------ texte
    def _collect(self):
        parts = [b.text for b in self.driver.find_elements(By.TAG_NAME, "body")]
        for i in range(self._frame_count()):
            self.driver.switch_to.frame(i)
            parts.append(self._collect())
            self.driver.switch_to.parent_frame()
        return "\n".join(parts)

    def text(self):
        """Texte visible de toutes les frames."""
        self.driver.switch_to.default_content()
        try:
            return self._collect()
        except Exception:
            return ""

    def wait_text(self, expected, timeout=None):
        end = time.time() + (self.timeout if timeout is None else timeout)
        while time.time() < end:
            if expected in self.text():
                return True
            time.sleep(0.4)
        return expected in self.text()

    # ------------------------------------------------------------ scenarios
    def open(self):
        """Ouvre l'accueil avec une session propre (cookies supprimes)."""
        url = f"{self.base_url}/index.htm"
        self.driver.get(url)
        self.driver.delete_all_cookies()
        self.driver.get(url)
        self.wait_for("login_user")

    def signup(self, username, password, confirm=None, first="", last="",
               address="", city="", submit=True):
        """Remplit le formulaire d'inscription. Une valeur vide laisse le champ vide."""
        self.open()
        self.click("signup_link")
        self.wait_for("su_username")
        confirm = password if confirm is None else confirm
        for key, val in (("su_username", username), ("su_password", password),
                         ("su_confirm", confirm), ("su_first", first),
                         ("su_last", last), ("su_address", address),
                         ("su_city", city)):
            if val:
                self.fill(key, val)
        if submit:
            self.click("su_register")

    def registered(self, username, timeout=4):
        return self.wait_text(f"Thank you, {username}, {TXT_REGISTERED}", timeout)

    def login(self, username, password):
        self.open()
        if username:
            self.fill("login_user", username)
        if password:
            self.fill("login_pass", password)
        self.click("login_btn")

    def is_logged_in(self, username=None, timeout=4):
        ok = self.wait_text(TXT_WELCOME, timeout)
        return ok and (username is None or f"Welcome, {username}" in self.text())

    def sign_off(self):
        self.click("menu_signoff")

    def search_flights(self, depart="Denver", arrive="London", passengers=1,
                       roundtrip=False, depart_date=None, return_date=None):
        self.click("menu_flights")
        self.wait_for("fl_depart")
        self.select("fl_depart", depart)
        self.select("fl_arrive", arrive)
        self.fill("fl_depart_date", depart_date or future_date(7))
        if roundtrip:
            self.check("fl_roundtrip")
            self.fill("fl_return_date", return_date or future_date(14))
        self.fill("fl_passengers", passengers)
        self.click("fl_find")

    def book_flight(self, depart="Denver", arrive="London", passengers=1):
        """Recherche, choix du premier vol, paiement. True si confirmation."""
        self.search_flights(depart, arrive, passengers)
        self.wait_for("fl_outbound")
        self.click("fl_outbound")
        self.click("fl_reserve")
        self.wait_for("pay_card")
        for key, val in (("pay_first", "Ahmed"), ("pay_last", "Mahdi"),
                         ("pay_addr1", "Rue12"), ("pay_addr2", "Tunis2000"),
                         ("pay_card", "1234567812345678"), ("pay_exp", "12/30")):
            self.fill(key, val)
        if self.visible("pay_pass1", 1):
            self.fill("pay_pass1", "Ahmed Mahdi")
        self.click("pay_buy")
        return self.wait_text(TXT_BOOKED, 6)

    def open_itinerary(self):
        self.click("menu_itinerary")
        self.find("it_check", timeout=4, required=False)