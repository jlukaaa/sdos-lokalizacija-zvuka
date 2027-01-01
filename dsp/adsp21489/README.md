# ADSP-21489 (CrossCore Embedded Studio)

Ovdje je CCES projekat za ADSP-21489 EZ-KIT. Polazna osnova je projekat iz Laboratorijske
vježbe 5 (audio kodek AD1939, obrada po odmjerku / bloku).

Pravila:
- putanja do projekta ne smije sadržati Č, Ć, Š, Đ, Ž ni razmake,
- workspace je folder **iznad** projekta, nikad sam folder projekta,
- `Debug/`, `Release/` i `.metadata/` se ne commit-uju (vidi `.gitignore`),
- prenosivi algoritmi su u `dsp/core/` i testiraju se na računaru (`make -C dsp test`).
