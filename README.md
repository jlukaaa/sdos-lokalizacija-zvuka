# Lokalizacija izvora zvuka pomoću mreže mikrofona

[![CI](https://github.com/jlukaaa/sdos-lokalizacija-zvuka/actions/workflows/ci.yml/badge.svg?branch=dev)](https://github.com/jlukaaa/sdos-lokalizacija-zvuka/actions/workflows/ci.yml)

Projektni zadatak iz predmeta **Sistemi za digitalnu obradu signala** (SDOS 2026),
Elektrotehnički fakultet Univerziteta u Banjoj Luci.

Sistem iz stereo snimka u kojem su frekvencijskim multipleksiranjem (FDM) sadržana četiri
mikrofona određuje položaj izvora zvuka: razdvaja mikrofone, procjenjuje razlike vremena
dolaska zvuka (TDOA) korelacijom i iz njih računa položaj. Izvor može da miruje ili da se
kreće, a kao izvor se koriste širokopojasni signal i snimak zvuka drona.

| | |
|---|---|
| Student | Luka Jovetić, 1214/23 |
| Platforma | ADSP-21489 EZ-KIT Lite, CrossCore Embedded Studio 2.12.1 |
| Prototip i analiza | Python 3.10+ (NumPy, SciPy, Matplotlib) |
| Rok | 29. 1. 2027. |

## Lanac obrade

```
stereo ulaz 48 kHz (L, R)
   │
   ├─ NF filtar ───────────────────────────────┐   x0 (iz L), x2 (iz R)
   └─ PO filtar oko 10 kHz → demodulacija → NF ─┤   x1 (iz L), x3 (iz R)
                                               │   (jednako ukupno kašnjenje!)
                                               ▼
                           korelacija parova → TDOA (ispod jednog odmjerka)
                                               ▼
                              položaj izvora + oznaka pouzdanosti
                                               ▼
                        serijska veza → računar → CSV → analiza u Pythonu
```

## Struktura repozitorija

| Folder | Sadržaj |
|---|---|
| `src/lokalizacija/` | Python prototip svih koraka obrade |
| `tests/` | testovi Python prototipa (pytest) |
| `dsp/core/` | prenosivo C jezgro algoritama (isti kod za računar i ploču) |
| `dsp/tests/` | testovi C jezgra na računaru |
| `dsp/adsp21489/` | CCES projekat za ADSP-21489 |
| `tools/` | slanje snimaka i prijem rezultata sa ploče |
| `analysis/` | poređenje sa tačnim položajem i grafici za izvještaj |
| `data/` | mjesto za dostavljene snimke (ne commit-uju se) |
| `results/` | rezultati u CSV formatu |
| `docs/izvjestaj/` | izvještaj (PDF) |

## Pokretanje

### Python prototip i testovi

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
pytest
ruff check .
```

### C jezgro na računaru

```bash
make -C dsp test
```

Na Windowsu je potreban `gcc` i `make` (npr. MSYS2 ili WSL); isto se automatski pokreće u CI.

### Razvojna platforma (ADSP-21489)

Uputstvo za prevođenje i pokretanje je u [`dsp/adsp21489/README.md`](dsp/adsp21489/README.md).

## Format rezultata

Za svaki snimak sistem čuva CSV sa kolonama `receive_sample, x, y, pouzdano`
(vidi [`results/README.md`](results/README.md)).

## Način rada

Rad se vodi kroz GitHub Issues, milestone-ove i pull request-ove; grana `main` sadrži samo
provjerene verzije, a razvoj ide preko grane `dev`. Detalji su u
[`CONTRIBUTING.md`](CONTRIBUTING.md), a istorija promjena u [`CHANGELOG.md`](CHANGELOG.md).

## Korišćenje AI alata

Pri izradi je korišćen AI asistent Claude (Anthropic). Za koje dijelove rada i kako je
dobijeno provjereno, navodi se u izvještaju, kako projektni zadatak zahtijeva.

## Porijeklo snimaka

Zvuk drona: *Drone noises from AVQ dataset* (L. Wang, R. Sanchez-Matilla, A. Cavallaro),
doi:[10.5281/zenodo.4553667](https://doi.org/10.5281/zenodo.4553667), CC BY 4.0.
Snimak je obrađen, a prostiranje zvuka, položaji mikrofona i kretanje izvora su simulirani.
