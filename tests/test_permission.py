"""Permission testing : acces aux pages protegees sans etre connecte."""
from urllib.parse import urlparse

import pytest

pytestmark = pytest.mark.pt


@pytest.mark.pt
def test_RESVOL_5100_itinerary_url_without_login(wt):
    wt.open()  # session propre, pas de connexion
    root = urlparse(wt.base_url)
    wt.driver.get(f"{root.scheme}://{root.netloc}/cgi-bin/itinerary.pl")
    page = wt.text()
    assert "No flights have been reserved" not in page and "Flights List" not in page, \
        "BUG: itineraire accessible sans etre connecte"