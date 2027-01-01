import numpy as np
import pytest
from scipy import signal

from lokalizacija.filtri import (
    NF_GRANICA_HZ,
    PO_OPSEG_HZ,
    idealni_nf,
    kasnjenje,
    pojacanje_db,
    projektuj_nf,
    projektuj_po,
)


def test_nf_propusta_osnovni_opseg():
    assert np.all(np.abs(pojacanje_db(projektuj_nf(), [0, 1000, 2000, 2500])) < 0.01)


def test_nf_gusi_nosilac_i_modulisani_opseg():
    f = [5000, 7500, 10000, 12500, 20000]
    assert np.all(pojacanje_db(projektuj_nf(), f) < -80)


def test_po_propusta_modulisani_opseg():
    assert np.all(np.abs(pojacanje_db(projektuj_po(), [7500, 10000, 12500])) < 0.01)


def test_po_gusi_osnovni_opseg():
    assert np.all(pojacanje_db(projektuj_po(), [0, 1000, 2500]) < -80)


@pytest.mark.parametrize("projektuj", [projektuj_nf, projektuj_po])
def test_linearna_faza_i_cjelobrojno_kasnjenje(projektuj):
    h = projektuj(101)
    assert np.allclose(h, h[::-1])
    assert kasnjenje(h) == 50


def test_kasnjenje_se_vidi_na_impulsu():
    h = projektuj_nf(51)
    izlaz = np.convolve(np.r_[1.0, np.zeros(100)], h)
    assert np.argmax(izlaz) == kasnjenje(h) == 25


def test_parna_duzina_se_odbija():
    with pytest.raises(ValueError):
        projektuj_nf(100)


def test_nesimetrican_filtar_se_odbija():
    with pytest.raises(ValueError):
        kasnjenje(np.array([1.0, 2.0, 3.0]))


@pytest.mark.parametrize("duzina", [31, 51, 101])
def test_nas_nf_je_isti_kao_scipy_firwin(duzina):
    referenca = signal.firwin(duzina, NF_GRANICA_HZ, window=("kaiser", 8.0), fs=48_000)
    assert np.allclose(projektuj_nf(duzina), referenca, atol=1e-12)


@pytest.mark.parametrize("duzina", [31, 51, 101])
def test_nas_po_je_isti_kao_scipy_firwin(duzina):
    referenca = signal.firwin(
        duzina, PO_OPSEG_HZ, pass_zero=False, window=("kaiser", 8.0), fs=48_000
    )
    assert np.allclose(projektuj_po(duzina), referenca, atol=1e-12)


def test_idealni_nf_centralni_koeficijent():
    # u centru je sinc(0) = 1, pa je h = 2*f_g/fs
    h = idealni_nf(101, 3750, 48_000)
    assert h[50] == pytest.approx(2 * 3750 / 48_000)
