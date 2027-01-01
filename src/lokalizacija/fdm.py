"""Frekvencijsko multipleksiranje četiri mikrofona u dva kanala.

Model iz projektnog zadatka:
    L[n] = a*x0[n] + b*(1 + mu*x1[n]) * cos(2*pi*fc/fs*n)
    R[n] = a*x2[n] + b*(1 + mu*x3[n]) * cos(2*pi*fc/fs*n)

Modul sadrži modulator (služi za sintetičke testove i provjeru demodulatora);
sam demodulator se dodaje u okviru posebnog zadatka.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ParametriFDM:
    """Parametri multipleksa, podrazumijevane vrijednosti su iz teksta zadatka."""

    fs: float = 48_000.0  # Hz
    fc: float = 10_000.0  # Hz, noseća frekvencija
    a: float = 0.35  # pojačanje osnovnog opsega
    b: float = 0.25  # amplituda nosioca
    mu: float = 0.6  # indeks modulacije


PODRAZUMIJEVANI = ParametriFDM()


def nosilac(n: np.ndarray, par: ParametriFDM = PODRAZUMIJEVANI) -> np.ndarray:
    """cos(2*pi*fc/fs*n) za niz rednih brojeva odmjeraka n."""
    return np.cos(2.0 * np.pi * par.fc / par.fs * np.asarray(n, dtype=float))


def modulisi(
    x_osnovni: np.ndarray,
    x_modulisani: np.ndarray,
    par: ParametriFDM = PODRAZUMIJEVANI,
    n0: int = 0,
) -> np.ndarray:
    """Jedan kanal multipleksa: x_osnovni u osnovnom opsegu, x_modulisani oko fc.

    Args:
        x_osnovni: signal mikrofona u osnovnom opsegu (x0 ili x2).
        x_modulisani: signal mikrofona koji se moduliše (x1 ili x3), |mu*x| < 1.
        par: parametri multipleksa.
        n0: redni broj prvog odmjerka (faza nosioca se nastavlja između blokova).
    """
    x_osnovni = np.asarray(x_osnovni, dtype=float)
    x_modulisani = np.asarray(x_modulisani, dtype=float)
    if x_osnovni.shape != x_modulisani.shape:
        raise ValueError("signali moraju biti iste dužine")
    if np.any(np.abs(par.mu * x_modulisani) >= 1.0):
        raise ValueError("omotač mora ostati pozitivan: |mu*x| < 1")
    n = n0 + np.arange(x_osnovni.size)
    return par.a * x_osnovni + par.b * (1.0 + par.mu * x_modulisani) * nosilac(n, par)
