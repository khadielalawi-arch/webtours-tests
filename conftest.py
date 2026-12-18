import os

import pytest
from selenium import webdriver

from server import DEFAULT_HOME, WebToursServer
from wt import WebTours


def pytest_addoption(parser):
    parser.addoption("--wt-url", default=os.getenv("WT_URL", "http://127.0.0.1:1080/WebTours"),
                     help="URL de base de WebTours")
    parser.addoption("--wt-home", default=os.getenv("WT_HOME", DEFAULT_HOME),
                     help="Dossier contenant startserver.bat")
    parser.addoption("--wt-start-cmd", default=os.getenv("WT_START_CMD"),
                     help="Commande de demarrage personnalisee (defaut: startserver.bat)")
    parser.addoption("--no-autostart", action="store_true",
                     default=bool(os.getenv("WT_NO_AUTOSTART")),
                     help="Ne pas demarrer WebTours automatiquement")
    parser.addoption("--browser", default=os.getenv("WT_BROWSER", "chrome"),
                     choices=["chrome", "edge", "firefox"])
    parser.addoption("--headless", action="store_true", default=bool(os.getenv("WT_HEADLESS")),
                     help="Lancer le navigateur sans fenetre (Jenkins)")
    parser.addoption("--wt-user", default=os.getenv("WT_USER", "jojo"),
                     help="Compte existant pour les tests qui demandent une connexion")
    parser.addoption("--wt-pass", default=os.getenv("WT_PASS", "bean"))


@pytest.fixture(scope="session", autouse=True)
def webtours_server(request):
    """Demarre WebTours avant les tests et l'arrete apres (si on l'a lance)."""
    cfg = request.config
    if cfg.getoption("--no-autostart"):
        yield None
        return
    server = WebToursServer(
        cfg.getoption("--wt-url"),
        home=cfg.getoption("--wt-home"),
        start_cmd=cfg.getoption("--wt-start-cmd"),
        log_path=os.path.join(str(cfg.rootpath), "reports", "webtours_server.log"),
    )
    try:
        server.start()
    except RuntimeError as err:
        pytest.exit(f"\nERREUR DEMARRAGE WEBTOURS\n{err}", returncode=2)
    yield server
    server.stop()


@pytest.fixture
def driver(request):
    name = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")
    if name == "chrome":
        opts = webdriver.ChromeOptions()
        if headless:
            opts.add_argument("--headless=new")
        drv = webdriver.Chrome(options=opts)
    elif name == "edge":
        opts = webdriver.EdgeOptions()
        if headless:
            opts.add_argument("--headless=new")
        drv = webdriver.Edge(options=opts)
    else:
        opts = webdriver.FirefoxOptions()
        if headless:
            opts.add_argument("-headless")
        drv = webdriver.Firefox(options=opts)
    drv.set_window_size(1280, 900)
    yield drv
    drv.quit()


@pytest.fixture
def wt(driver, request):
    return WebTours(driver, request.config.getoption("--wt-url"))


@pytest.fixture
def creds(request):
    return request.config.getoption("--wt-user"), request.config.getoption("--wt-pass")


@pytest.fixture
def logged_in(wt, creds):
    user, pwd = creds
    wt.login(user, pwd)
    assert wt.is_logged_in(user), (
        f"Connexion impossible avec {user}/{pwd}: creez ce compte ou "
        "passez --wt-user / --wt-pass")
    return user


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture d'ecran integree au rapport HTML quand un test echoue."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            try:
                import pytest_html
                b64 = drv.get_screenshot_as_base64()
                rep.extras = getattr(rep, "extras", []) + [pytest_html.extras.png(b64)]
            except Exception:
                pass
