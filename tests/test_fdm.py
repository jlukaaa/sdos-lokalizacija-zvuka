import numpy as np
import pytest

from lokalizacija.fdm import ParametriFDM, modulisi, nosilac

PAR = ParametriFDM()


def test_nosilac_je_periodican_sa_24_odmjerka():
    # fc/fs = 10/48 = 5/24, pa se nosilac ponavlja svaka 24 odmjerka
    n = np.arange(48)
    assert np.allclose(nosilac(n[:24]), nosilac(n[24:]))


def test_bez_signala_ostaje_samo_nosilac():
    nule = np.zeros(100)
    kanal = modulisi(nule, nule)
    assert np.allclose(kanal, PAR.b * nosilac(np.arange(100)))


def test_faza_nosioca_se_nastavlja_izmedju_blokova():
    rng = np.random.default_rng(0)
    x0 = rng.uniform(-1, 1, 200)
    x1 = rng.uniform(-1, 1, 200)
    cijeli = modulisi(x0, x1)
    u_dva = np.concatenate([modulisi(x0[:77], x1[:77]), modulisi(x0[77:], x1[77:], n0=77)])
    assert np.allclose(cijeli, u_dva)


def test_omotac_mora_ostati_pozitivan():
    with pytest.raises(ValueError):
        modulisi(np.zeros(3), np.array([0.0, 2.0, 0.0]))


def test_razlicite_duzine_se_odbijaju():
    with pytest.raises(ValueError):
        modulisi(np.zeros(3), np.zeros(4))


def test_spektar_zauzima_dva_odvojena_opsega():
    fs, n = PAR.fs, 48_000
    t = np.arange(n) / fs
    x0 = 0.5 * np.sin(2 * np.pi * 1000 * t)
    x1 = 0.5 * np.sin(2 * np.pi * 1500 * t)
    spektar = np.abs(np.fft.rfft(modulisi(x0, x1)))
    f = np.fft.rfftfreq(n, 1 / fs)
    # osnovni opseg: 1 kHz; modulisani: nosilac 10 kHz i bočne 8,5 i 11,5 kHz
    vrhovi = set(np.round(f[np.argsort(spektar)[-4:]]).astype(int))
    assert vrhovi == {1000, 8500, 10000, 11500}
