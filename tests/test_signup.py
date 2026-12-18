"""Module Signup : FT / ET / BT. Limites de la spec du prof : username,
password et confirm = obligatoires, 14 caracteres max, username sans
caracteres speciaux, confirm = password."""
import pytest

from wt import unique_username

pytestmark = pytest.mark.signup


# ---------------------------------------------------------------- FT
@pytest.mark.ft
def test_RESVOL_1100_add_user_all_fields(wt):
    user = unique_username()
    wt.signup(user, "1234", first="Ahmed", last="Mahdi", address="Rue12", city="Tunis2000")
    assert wt.registered(user), "L'inscription avec tous les champs valides doit reussir"
    wt.click("su_continue")
    assert wt.is_logged_in(user), "Apres Continue, l'utilisateur doit etre connecte"


@pytest.mark.ft
def test_RESVOL_1200_add_user_mandatory_fields_only(wt):
    user = unique_username()
    wt.signup(user, "1234")
    assert wt.registered(user), "L'inscription avec les 3 champs obligatoires doit reussir"


# ---------------------------------------------------------------- ET
@pytest.mark.et
def test_RESVOL_1201_username_with_special_characters(wt):
    user = unique_username() + "@#!"
    wt.signup(user, "1234")
    assert not wt.registered(user), f"BUG: username '{user}' avec caracteres speciaux accepte"


@pytest.mark.et
def test_RESVOL_1202_same_user_twice(wt):
    user = unique_username()
    wt.signup(user, "1234")
    assert wt.registered(user)
    wt.signup(user, "1234")  # open() repart d'une session propre
    assert not wt.registered(user), "BUG: le meme username a pu etre cree deux fois"


@pytest.mark.et
def test_RESVOL_1203_password_and_confirm_differ(wt):
    user = unique_username()
    wt.signup(user, "1234", confirm="4321")
    assert not wt.registered(user), "BUG: inscription acceptee avec confirm different du password"


@pytest.mark.et
def test_RESVOL_1204_mandatory_fields_empty(wt):
    wt.signup("", "", first="Ahmed", last="Mahdi")
    assert not wt.registered(""), "BUG: inscription acceptee sans username ni password"


# ---------------------------------------------------------------- BT
@pytest.mark.bt
def test_RESVOL_1300_username_and_password_14_chars(wt):
    user = "abcdefghijklmn"  # 14 caracteres
    wt.signup(user, "abcdefghijklmn")
    assert wt.registered(user), "14 caracteres (limite max) doit etre accepte"


@pytest.mark.bt
def test_RESVOL_1301_username_15_chars(wt):
    user = "abcdefghijklmno"  # 15 caracteres
    wt.signup(user, "1234", submit=False)
    if len(wt.value("su_username")) <= 14:
        return  # le champ tronque la saisie : comportement conforme
    wt.click("su_register")
    assert not wt.registered(user), "BUG: username de 15 caracteres accepte (max 14)"
