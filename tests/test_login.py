"""Module Authentification : FT / ET."""
import pytest

pytestmark = pytest.mark.login


@pytest.mark.ft
def test_RESVOL_2100_login_valid_user(wt, creds):
    user, pwd = creds
    wt.login(user, pwd)
    assert wt.is_logged_in(user), "Un compte valide doit pouvoir se connecter"


@pytest.mark.ft
def test_RESVOL_2200_sign_off(wt, logged_in):
    wt.sign_off()
    assert wt.visible("login_user", 5), "Apres Sign Off, le formulaire de connexion doit reapparaitre"
    assert not wt.is_logged_in(timeout=1)


@pytest.mark.et
def test_RESVOL_2300_wrong_password(wt, creds):
    user, _ = creds
    wt.login(user, "mauvais_mot_de_passe")
    assert not wt.is_logged_in(timeout=3), "BUG: connexion avec un mauvais mot de passe"


@pytest.mark.et
def test_RESVOL_2600_sql_injection_in_login(wt):
    wt.login("' OR '1'='1", "' OR '1'='1")
    assert not wt.is_logged_in(timeout=3), "BUG: injection SQL possible sur le login"
