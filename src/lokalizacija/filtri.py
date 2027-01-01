"""FIR filtri za razdvajanje osnovnog i modulisanog opsega.

Spektar jednog kanala (fs = 48 kHz):
    osnovni opseg:      0 ... 2,5 kHz         (mikrofon 0, odnosno 2)
    modulisani opseg:   7,5 ... 12,5 kHz      (mikrofon 1, odnosno 3; nosilac na 10 kHz)

Niskopropusni (NF) filtar propušta osnovni opseg i guši sve od 5 kHz naviše, pa
uklanja i nosilac i modulisani opseg. Isti NF filtar se koristi i poslije
miješanja sa nosiocem, gdje uklanja komponente oko 2*fc = 20 kHz.

Propusnik opsega (PO) propušta 7,5 ... 12,5 kHz i guši osnovni opseg prije
demodulacije.

Filtri se projektuju prozorskom metodom (idealni odziv * Kaiserov prozor), napisanom
ovdje korak po korak; SciPy se koristi samo za amplitudsku karakteristiku i u testu,
kao nezavisna provjera da su koeficijenti isti kao iz scipy.signal.firwin.

Oba filtra su neparne dužine i simetrična, pa imaju linearnu fazu i cjelobrojno
kašnjenje (M - 1) / 2 odmjeraka, što je uslov za tačno poravnanje mikrofona.
Dužina i Kaiserov parametar beta su kompromis selektivnosti, kašnjenja i broja
operacija; podrazumijevane vrijednosti daju gušenje od oko 90 dB.
"""

from __future__ import annotations

import numpy as np
from scipy import signal

FS = 48_000.0

NF_GRANICA_HZ = 3_750.0  # sredina prelazne zone 2,5 ... 5 kHz
PO_OPSEG_HZ = (5_000.0, 15_000.0)  # sredine prelaznih zona oko 7,5 ... 12,5 kHz
DUZINA = 101
BETA = 8.0


def idealni_nf(duzina: int, granica_hz: float, fs: float = FS) -> np.ndarray:
    """Impulsni odziv idealnog NF filtra, odsječen na ``duzina`` odmjeraka i centriran.

    Idealni NF filtar sa granicom f_g ima impulsni odziv
        h[n] = 2*f_g/fs * sinc(2*f_g/fs * n),   sinc(u) = sin(pi*u) / (pi*u),
    koji je beskonačno dug. Uzima se samo M odmjeraka oko centra (n = -(M-1)/2 ... (M-1)/2).
    """
    n = np.arange(duzina) - (duzina - 1) / 2
    fn = 2.0 * granica_hz / fs  # normalizovana granica, 1 = fs/2
    return fn * np.sinc(fn * n)


def projektuj_nf(duzina: int = DUZINA, beta: float = BETA, fs: float = FS) -> np.ndarray:
    """Niskopropusni FIR filtar prozorskom metodom.

    1. idealni NF odziv sa granicom 3,75 kHz, odsječen na M odmjeraka,
    2. pomnožen Kaiserovim prozorom, koji "omekšava" odsijecanje (manje talasanje,
       veće gušenje; beta bira kompromis između strmine i gušenja),
    3. normalizovan tako da je pojačanje na 0 Hz tačno 1 (zbir koeficijenata = 1).
    """
    _provjeri_duzinu(duzina)
    h = idealni_nf(duzina, NF_GRANICA_HZ, fs) * np.kaiser(duzina, beta)
    return h / np.sum(h)


def projektuj_po(duzina: int = DUZINA, beta: float = BETA, fs: float = FS) -> np.ndarray:
    """Propusnik opsega prozorskom metodom.

    Idealni PO od f1 do f2 je razlika dva idealna NF: onog sa granicom f2 i onog
    sa granicom f1. Zatim Kaiserov prozor i normalizacija tako da je pojačanje
    na sredini opsega (10 kHz, nosilac) tačno 1.
    """
    _provjeri_duzinu(duzina)
    f1, f2 = PO_OPSEG_HZ
    h = (idealni_nf(duzina, f2, fs) - idealni_nf(duzina, f1, fs)) * np.kaiser(duzina, beta)
    n = np.arange(duzina) - (duzina - 1) / 2
    sredina = (f1 + f2) / 2
    return h / np.sum(h * np.cos(2.0 * np.pi * sredina / fs * n))


def kasnjenje(h: np.ndarray) -> int:
    """Kašnjenje FIR filtra linearne faze u odmjercima: (M - 1) / 2."""
    h = np.asarray(h)
    _provjeri_duzinu(h.size)
    if not np.allclose(h, h[::-1]):
        raise ValueError("filtar nije simetričan, kašnjenje nije konstantno")
    return (h.size - 1) // 2


def pojacanje_db(h: np.ndarray, f_hz, fs: float = FS) -> np.ndarray:
    """Amplitudska karakteristika filtra u dB na zadatim frekvencijama."""
    _, odziv = signal.freqz(h, worN=np.atleast_1d(np.asarray(f_hz, dtype=float)), fs=fs)
    return 20.0 * np.log10(np.abs(odziv) + 1e-300)


def _provjeri_duzinu(duzina: int) -> None:
    if duzina < 3 or duzina % 2 == 0:
        raise ValueError("dužina FIR filtra mora biti neparna i najmanje 3")
