import numpy as np
import pytest

from lokalizacija.geometrija import BRZINA_ZVUKA, najveci_tdoa, tdoa, u_odmjercima

# kvadrat stranice 3 m, kao na Slici 1 projektnog zadatka
MIKROFONI = np.array([[0.0, 0.0], [3.0, 0.0], [3.0, 3.0], [0.0, 3.0]])


def test_izvor_u_centru_daje_nulte_razlike():
    assert np.allclose(tdoa([1.5, 1.5], MIKROFONI), 0.0)


def test_znak_kasnije_do_mikrofona_i_je_pozitivno():
    # izvor uz mikrofon 0: do svih ostalih zvuk stiže kasnije
    dt = tdoa([0.1, 0.1], MIKROFONI)
    assert np.all(dt > 0)


def test_poznata_vrijednost():
    # izvor na mikrofonu 0: dt_10 = 3 m / c
    dt = tdoa([0.0, 0.0], MIKROFONI)
    assert dt[0] == pytest.approx(3.0 / BRZINA_ZVUKA)
    assert dt[1] == pytest.approx(3.0 * np.sqrt(2) / BRZINA_ZVUKA)


def test_fizicka_granica_vazi_za_slucajne_polozaje():
    rng = np.random.default_rng(1)
    p = rng.uniform(-10, 13, size=(1000, 2))
    assert np.all(np.abs(tdoa(p, MIKROFONI)) <= najveci_tdoa(MIKROFONI) + 1e-12)


def test_vise_polozaja_odjednom_odgovara_pojedinacnom_racunu():
    p = np.array([[0.5, 2.0], [2.5, 0.7]])
    skupno = tdoa(p, MIKROFONI)
    assert np.allclose(skupno[0], tdoa(p[0], MIKROFONI))
    assert np.allclose(skupno[1], tdoa(p[1], MIKROFONI))


def test_najveci_tdoa_dijagonale_u_odmjercima():
    # dijagonala 3*sqrt(2) m pri 48 kHz je oko 594 odmjerka
    assert u_odmjercima(najveci_tdoa(MIKROFONI)[1], 48_000) == pytest.approx(593.7, abs=0.1)
