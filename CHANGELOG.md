# Istorija promjena

Format prati [Keep a Changelog](https://keepachangelog.com/hr/1.1.0/), a verzije
[semantičko verzionisanje](https://semver.org/).

## [Neobjavljeno]

### Dodato
- Struktura repozitorija, CI (ruff, pytest, C testovi), šabloni za issue i pull request,
  labele i milestone-ovi definisani kao kod.
- Provjera potpisa commit-ova (DCO, `Signed-off-by`) u pull request-ovima.
- Geometrija: razlike vremena dolaska (TDOA) i fizička granica, u Pythonu i u C jezgru.
- Model FDM multipleksa (modulator) za sintetičke testove.
- Učitavanje snimaka: `scenario.json` (uključujući raspored grupa mreže), korisni dio `fdm.wav`, `microphones.wav` i `ground_truth.csv`.
- FIR filtri linearne faze za razdvajanje opsega (NF do 2,5 kHz, PO 7,5–12,5 kHz, gušenje oko 90 dB).
- Razdvajanje četiri mikrofona: kvadraturna demodulacija i poravnanje kašnjenja osnovnog i modulisanog puta.
- Procjena kašnjenja međukorelacijom (FFT) sa interpolacijom vrha parabolom.
- Kalibracija na snimku `01_calibration`: poređenje sa `microphones.wav` i izmjerena kašnjenja 13,500 / −8,249 / 25,751 odmjeraka.
