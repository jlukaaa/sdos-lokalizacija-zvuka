import numpy as np
import pytest
from scipy import signal

from lokalizacija.korelacija import interpolacija_vrha, medjukorelacija_fft, procijeni_kasnjenje

FS = 48_000


def sirokopojasni(n, seme=0):
    rng = np.random.default_rng(seme)
    h = signal.firwin(255, 2500, fs=FS)
    return signal.lfilter(h, 1.0, rng.standard_normal(n + 255))[255:]


def zakasni(x, d):
    """Kašnjenje za d odmjeraka (i necjelobrojno) u frekvencijskom domenu."""
    n = x.size
    f = np.fft.rfftfreq(n)
    return np.fft.irfft(np.fft.rfft(x) * np.exp(-2j * np.pi * f * d), n)


def test_korelacija_odgovara_definiciji():
    rng = np.random.default_rng(3)
    xi, x0 = rng.standard_normal(40), rng.standard_normal(40)
    r = medjukorelacija_fft(xi, x0, 5)
    for k in range(-5, 6):
        ocekivano = sum(xi[n + k] * x0[n] for n in range(40) if 0 <= n + k < 40)
        assert r[k + 5] == pytest.approx(ocekivano)


@pytest.mark.parametrize("d", [0, 7, -12, 100, -593])
def test_cjelobrojno_kasnjenje(d):
    x0 = sirokopojasni(8192)
    xi = np.roll(x0, d)
    assert procijeni_kasnjenje(xi, x0, 700) == pytest.approx(d, abs=0.01)


@pytest.mark.parametrize("d", [13.5, -8.25, 25.75, 0.3])
def test_necjelobrojno_kasnjenje_kao_u_kalibraciji(d):
    x0 = sirokopojasni(16384)
    xi = zakasni(x0, d)
    assert procijeni_kasnjenje(xi, x0, 700) == pytest.approx(d, abs=0.02)


def test_znak_kasnije_je_pozitivno():
    x0 = sirokopojasni(4096)
    assert procijeni_kasnjenje(np.roll(x0, 20), x0, 100) > 0
    assert procijeni_kasnjenje(np.roll(x0, -20), x0, 100) < 0


def test_interpolacija_na_ivici_vraca_cijeli_indeks():
    assert interpolacija_vrha(np.array([3.0, 2.0, 1.0]), 0) == 0.0
    assert interpolacija_vrha(np.array([1.0, 2.0, 3.0]), 2) == 2.0
