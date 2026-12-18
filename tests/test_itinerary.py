"""Module Itinerary : FT."""
import pytest

pytestmark = pytest.mark.itinerary


@pytest.mark.ft
def test_RESVOL_4100_booked_flight_appears_in_itinerary(wt, logged_in):
    wt.open_itinerary()
    before = wt.count("it_check")
    assert wt.book_flight("Denver", "London"), "Pre-requis: la reservation doit reussir"
    wt.open_itinerary()
    assert wt.count("it_check") == before + 1, "Le vol reserve doit apparaitre dans l'itineraire"


@pytest.mark.ft
def test_RESVOL_4200_cancel_booked_flight(wt, logged_in):
    assert wt.book_flight("Denver", "London"), "Pre-requis: la reservation doit reussir"
    wt.open_itinerary()
    before = wt.count("it_check")
    assert before >= 1
    wt.find("it_check").click()
    wt.click("it_cancel")
    wt.open_itinerary()
    assert wt.count("it_check") == before - 1, "Le vol annule doit disparaitre de l'itineraire"
