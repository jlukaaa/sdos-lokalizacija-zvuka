"""Procjena kašnjenja između dva mikrofona pomoću međukorelacije.

    R_i0[k] = sum_n x_i[n + k] * x_0[n]

Pomjeraj k za koji je R_i0 najveća je procjena kašnjenja x_i u odnosu na x_0;
pozitivna vrijednost znači da je zvuk do mikrofona i stigao kasnije.

Korelacija se računa samo za |k| <= maks_pomak (fizička granica je oko
594 odmjerka za dijagonalu kvadrata 3 m pri 48 kHz). Tačnost ispod jednog
odmjerka dobija se interpolacijom parabolom kroz vrh i dva susjedna odmjerka.
"""

from __future__ import annotations

import numpy as np


def medjukorelacija_fft(xi: np.ndarray, x0: np.ndarray, maks_pomak: int) -> np.ndarray:
    """R_i0[k] za k = -maks_pomak ... maks_pomak, preko FFT-a.

    Nizovi se dopunjavaju nulama do stepena dvojke >= len(xi) + len(x0) - 1, pa je
    rezultat linearna, a ne cirkularna korelacija.
    """
    xi = np.asarray(xi, dtype=float)
    x0 = np.asarray(x0, dtype=float)
    m = 1 << int(np.ceil(np.log2(xi.size + x0.size - 1)))
    r = np.fft.irfft(np.fft.rfft(xi, m) * np.conj(np.fft.rfft(x0, m)), m)
    # pozitivni pomaci su na početku, negativni na kraju cirkularnog niza
    return np.concatenate([r[m - maks_pomak :], r[: maks_pomak + 1]])


def interpolacija_vrha(r: np.ndarray, k: int) -> float:
    """Položaj vrha parabole kroz r[k-1], r[k], r[k+1] (u odmjercima, relativno na indeks 0)."""
    if k <= 0 or k >= r.size - 1:
        return float(k)  # vrh na ivici opsega pomaka: interpolacija nije moguća
    y0, y1, y2 = r[k - 1], r[k], r[k + 1]
    imenilac = y0 - 2.0 * y1 + y2
    if imenilac == 0.0:
        return float(k)
    return k + 0.5 * (y0 - y2) / imenilac


def procijeni_kasnjenje(xi: np.ndarray, x0: np.ndarray, maks_pomak: int) -> float:
    """Kašnjenje x_i u odnosu na x_0 u (necjelobrojnim) odmjercima."""
    r = medjukorelacija_fft(xi, x0, maks_pomak)
    k = int(np.argmax(r))
    return interpolacija_vrha(r, k) - maks_pomak
