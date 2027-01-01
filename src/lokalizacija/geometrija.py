"""Geometrija: rastojanja, vremena putovanja i razlike vremena dolaska (TDOA).

Oznake prate tekst projektnog zadatka:
    d_i  = ||p - m_i||
    tau_i = d_i / c
    dt_i0 = tau_i - tau_0
"""

from __future__ import annotations

import numpy as np

BRZINA_ZVUKA = 343.0  # m/s, vrijednost usvojena u projektnom zadatku


def tdoa(p: np.ndarray, mikrofoni: np.ndarray, c: float = BRZINA_ZVUKA) -> np.ndarray:
    """Razlike vremena dolaska u odnosu na mikrofon 0.

    Args:
        p: položaj izvora, oblika (2,) ili (K, 2) za K položaja.
        mikrofoni: položaji mikrofona, oblika (M, 2); mikrofon 0 je referentni.
        c: brzina zvuka u m/s.

    Returns:
        Niz oblika (M - 1,) ili (K, M - 1) sa vrijednostima dt_i0 u sekundama,
        za i = 1, ..., M - 1. Pozitivna vrijednost znači da je zvuk do
        mikrofona i stigao kasnije nego do mikrofona 0.
    """
    p = np.asarray(p, dtype=float)
    mikrofoni = np.asarray(mikrofoni, dtype=float)
    d = np.linalg.norm(p[..., None, :] - mikrofoni, axis=-1)
    return (d[..., 1:] - d[..., :1]) / c


def najveci_tdoa(mikrofoni: np.ndarray, c: float = BRZINA_ZVUKA) -> np.ndarray:
    """Fizička granica |dt_i0| <= ||m_i - m_0|| / c za svaki mikrofon i >= 1."""
    mikrofoni = np.asarray(mikrofoni, dtype=float)
    return np.linalg.norm(mikrofoni[1:] - mikrofoni[0], axis=-1) / c


def u_odmjercima(t: np.ndarray, fs: float) -> np.ndarray:
    """Pretvara vrijeme u sekundama u (necjelobrojni) broj odmjeraka."""
    return np.asarray(t, dtype=float) * fs
