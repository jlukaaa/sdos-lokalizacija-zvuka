/*
 * geometrija.h - razlike vremena dolaska (TDOA) za mrezu mikrofona
 *
 * Prenosivo C jezgro: isti kod se prevodi na racunaru (gcc, testovi u CI)
 * i na razvojnoj platformi (CCES, ADSP-21489). Bez dinamicke memorije.
 */
#ifndef GEOMETRIJA_H
#define GEOMETRIJA_H

#define BRZINA_ZVUKA 343.0f  /* m/s, vrijednost usvojena u projektnom zadatku */

typedef struct {
    float x;
    float y;
} tacka_t;

/* dt[i-1] = (||p - m_i|| - ||p - m_0||) / c, za i = 1 .. broj_mikrofona-1 */
void geometrija_tdoa(tacka_t p, const tacka_t *mikrofoni, int broj_mikrofona,
                     float c, float *dt);

/* fizicka granica |dt_i0| <= ||m_i - m_0|| / c */
float geometrija_najveci_tdoa(tacka_t m0, tacka_t mi, float c);

#endif /* GEOMETRIJA_H */
