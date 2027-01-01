"""Razdvajanje četiri mikrofona iz dva FDM kanala.

Jedan kanal:  k[n] = a*x_osn[n] + b*(1 + mu*x_mod[n]) * cos(2*pi*fc/fs*n)

Osnovni opseg:   NF filtar, zatim kašnjenje za dužinu PO filtra, pa dijeljenje sa a.
Modulisani:      PO filtar, pa kvadraturna demodulacija:
                     I = NF{ k_po * cos(w n) },  Q = NF{ k_po * sin(w n) }
                     omotač = 2*sqrt(I^2 + Q^2) = b*(1 + mu*x_mod)
                     x_mod = (omotač / b - 1) / mu

Kvadraturna demodulacija ne zavisi od faze nosioca, pa radi i kad je snimak
pušten analogno (takt računara i ploče nije isti, faza nosioca "klizi").

Poravnanje: modulisani put prolazi kroz PO i NF filtar, osnovni samo kroz NF.
Osnovni put se zato dodatno kasni za kašnjenje PO filtra, pa oba puta imaju
isto ukupno kašnjenje D = kašnjenje(NF) + kašnjenje(PO). Svaka razlika bi se
pogrešno protumačila kao razlika vremena dolaska (1 odmjerak = 7,15 mm).
"""
from __future__ import annotations

import numpy as np
from scipy import signal

from .fdm import PODRAZUMIJEVANI, ParametriFDM
from .filtri import kasnjenje, projektuj_nf, projektuj_po


def ukupno_kasnjenje(h_nf: np.ndarray, h_po: np.ndarray) -> int:
    """Kašnjenje oba puta obrade u odmjerncima (jednako za osnovni i modulisani put)."""
    return kasnjenje(h_nf) + kasnjenje(h_po)

def razdvoji_kanal(
        kanal: np.ndarray,
        par: ParametriFDM = PODRAZUMIJEVANI,
        h_nf: np.ndarray | None = None,
        h_po: np.ndarray | None = None,
        n0: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Razdvaja jedan kanal na mikrofon iz osnovnog i mikrofon iz modulisanog opsega.

    Obrada je kauzalna (kao na ploči): izlaz kasni za ``ukupno_kasnjenje`` odmjeraka.

    Args:
        kanal: lijevi ili desni kanal, od početka korisnog dijela.
        par: parametri multipleksa (a, b, mu, fc, fs).
        h_nf, h_po: koeficijenti filtara; podrazumijevano iz modula ``filtri``.
        n0: redni broj prvog odmjerka, za fazu lokalnog nosioca.

    Returns:
        (x_osnovni, x_modulisani), iste dužine kao ulaz.
    """
    h_nf = projektuj_nf() if h_nf is None else h_nf
    h_po = projektuj_po() if h_po is None else h_po
    kanal = np.asarray(kanal, dtype=np.float64)

    # osnovni opseg: NF + kasnjenje PO filtra
    osnovni = signal.lfilter(h_nf, 1.0, kanal)
    d_po = kasnjenje(h_po)
    osnovni = np.concatenate([np.zeros(d_po), osnovni[: osnovni.size - d_po]])

    # modulisani opseg: PO + kvadraturna modulacija
    po = signal.lfilter(h_po, 1.0, kanal)
    w_n = 2.0 * np.pi * par.fc / par.fs * (n0 + np.arange(kanal.size))
    i_komp = signal.lfilter(h_nf, 1.0, po * np.cos(w_n))
    q_komp = signal.lfilter(h_nf, 1.0, po * np.sin(w_n))
    omotac = 2.0 * np.sqrt(i_komp**2 + q_komp**2)

    return osnovni / par.a, (omotac / par.b - 1.0) / par.mu

def razdvoji_mikrofone(
        lijevi: np.ndarray,
        desni: np.ndarray,
        par: ParametriFDM = PODRAZUMIJEVANI,
        h_nf: np.ndarray | None = None,
        h_po: np.ndarray | None = None,
        poravnaj: bool = True,
) -> np.ndarray:
    """Četiri mikrofona x0, x1, x2, x3 kao niz oblika (N, 4).

    Sa ``poravnaj=True`` uklanja se kašnjenje obrade, pa odmjerak n izlaza odgovara
    odmjerku n ulaza (kao u ``ground_truth.csv``); posljednjih D odmjeraka su nule.
    """
    h_nf = projektuj_nf(fs=par.fs) if h_nf is None else h_nf
    h_po = projektuj_po(fs=par.fs) if h_po is None else h_po
    x0, x1 = razdvoji_kanal(lijevi, par, h_nf, h_po)
    x2, x3 = razdvoji_kanal(desni, par, h_nf, h_po)
    x = np.stack([x0, x1, x2, x3], axis=1)
    if poravnaj:
        d = ukupno_kasnjenje(h_nf, h_po)
        x = np.concatenate([x[d:], np.zeros((d, 4))])
    return x
