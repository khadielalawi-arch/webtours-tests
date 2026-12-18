"""Module Flights : FT / ET / BT."""
import pytest

from wt import future_date

pytestmark = pytest.mark.flights


@pytest.mark.ft
def test_RESVOL_3100_search_one_way_flight(wt, logged_in):
    wt.search_flights("Denver", "London")
    assert wt.visible("fl_outbound", 6), "La recherche Denver -> London doit proposer des vols"


@pytest.mark.ft
def test_RESVOL_3200_book_flight(wt, logged_in):
    assert wt.book_flight("Denver", "London"), "La reservation doit afficher la confirmation"


@pytest.mark.et
def test_RESVOL_3300_same_departure_and_arrival(wt, logged_in):
    wt.search_flights("Denver", "Denver")
    assert not wt.visible("fl_outbound", 3), "BUG: vol propose avec depart = arrivee"


@pytest.mark.et
def test_RESVOL_3400_return_date_before_departure(wt, logged_in):
    wt.search_flights("Denver", "London", roundtrip=True,
                      depart_date=future_date(14), return_date=future_date(7))
    assert not wt.visible("fl_outbound", 3), "BUG: aller-retour accepte avec retour avant le depart"


@pytest.mark.bt
def test_RESVOL_3500_zero_passengers(wt, logged_in):
    wt.search_flights("Denver", "London", passengers=0)
    assert not wt.visible("fl_outbound", 3), "BUG: 0 passager accepte"
