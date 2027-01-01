"""Razdvajanje na sintetičkom FDM signalu: poznati mikrofoni -> multipleks -> razdvajanje."""

import numpy as np
import pytest
from scipy import signal

from lokalizacija.fdm import PODRAZUMIJEVANI, modulisi
from lokalizacija.filtri import projektuj_nf, projektuj_po
from lokalizacija.razdvajanje import razdvoji_kanal, razdvoji_mikrofone, ukupno_kasnjenje

FS = 48_000
N = 24_000  # 0,5 s
IVICA = 500  # prelazni režim filtara na početku i kraju se ne poredi


def mikrofon(seme, n=N):
    """Širokopojasni signal strogo ograničen na oko 2 kHz, |x| < 1 (omotač ostaje pozitivan).

    Filtar za generisanje mora imati veliko gušenje (Kaiser, beta = 10), inače sadržaj
    iznad 2,5 kHz "procuri" i greška poređenja ne bi mjerila samo razdvajanje.
    """
    rng = np.random.default_rng(seme)
    h = signal.firwin(511, 2000, window=("kaiser", 10.0), fs=FS)
    x = signal.lfilter(h, 1.0, rng.standard_normal(n + h.size))[h.size :]
    return 0.8 * x / np.max(np.abs(x))


@pytest.fixture(scope="module")
def mikrofoni():
    return np.stack([mikrofon(s) for s in range(4)], axis=1)


@pytest.fixture(scope="module")
def razdvojeni(mikrofoni):
    lijevi = modulisi(mikrofoni[:, 0], mikrofoni[:, 1])
    desni = modulisi(mikrofoni[:, 2], mikrofoni[:, 3])
    return razdvoji_mikrofone(lijevi, desni)


def test_ukupno_kasnjenje_je_zbir_kasnjenja_filtara():
    assert ukupno_kasnjenje(projektuj_nf(101), projektuj_po(51)) == 50 + 25


@pytest.mark.parametrize("i", range(4))
def test_svaki_mikrofon_se_vraca_tacno(mikrofoni, razdvojeni, i):
    original = mikrofoni[IVICA:-IVICA, i]
    izdvojen = razdvojeni[IVICA:-IVICA, i]
    greska = np.sqrt(np.mean((izdvojen - original) ** 2)) / np.sqrt(np.mean(original**2))
    assert greska < 1e-4  # bolje od -80 dB


@pytest.mark.parametrize("i", range(4))
def test_mikrofoni_su_vremenski_poravnati(mikrofoni, razdvojeni, i):
    # pomak izdvojenog signala u odnosu na original mora biti tačno 0 odmjeraka
    o = mikrofoni[IVICA:-IVICA, i]
    x = razdvojeni[IVICA:-IVICA, i]
    pomaci = np.arange(-5, 6)
    korel = [np.dot(np.roll(x, -k), o) for k in pomaci]
    assert pomaci[int(np.argmax(korel))] == 0


def test_faza_nosioca_ne_utice_na_rezultat(mikrofoni):
    # isti signal, ali lokalni nosilac pomjeren (n0): kvadraturna demodulacija to ne primijeti
    kanal = modulisi(mikrofoni[:, 0], mikrofoni[:, 1])
    _, a = razdvoji_kanal(kanal)
    _, b = razdvoji_kanal(kanal, n0=7)
    assert np.allclose(a[IVICA:-IVICA], b[IVICA:-IVICA], atol=1e-6)


def test_bez_poravnanja_izlaz_kasni_za_ukupno_kasnjenje(mikrofoni):
    lijevi = modulisi(mikrofoni[:, 0], mikrofoni[:, 1])
    desni = modulisi(mikrofoni[:, 2], mikrofoni[:, 3])
    d = ukupno_kasnjenje(projektuj_nf(), projektuj_po())
    kasni = razdvoji_mikrofone(lijevi, desni, poravnaj=False)
    poravnat = razdvoji_mikrofone(lijevi, desni)
    assert np.allclose(kasni[d:], poravnat[:-d])
    assert PODRAZUMIJEVANI.fc == 10_000
