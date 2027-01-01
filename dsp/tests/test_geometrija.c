/*
 * Testovi prenosivog C jezgra. Pokrecu se na racunaru: make -C dsp test
 * Iste vrijednosti provjerava i Python prototip (tests/test_geometrija.py).
 */
#include <math.h>
#include <stdio.h>

#include "geometrija.h"

static int greske = 0;

#define PROVJERI_BLIZU(stvarno, ocekivano, tol)                                   \
    do {                                                                          \
        double s_ = (stvarno), o_ = (ocekivano);                                  \
        if (fabs(s_ - o_) > (tol)) {                                              \
            printf("GRESKA %s:%d: %s = %.9g, ocekivano %.9g\n", __FILE__,       \
                   __LINE__, #stvarno, s_, o_);                                   \
            greske++;                                                             \
        }                                                                         \
    } while (0)

static const tacka_t MIKROFONI[4] = {{0.0f, 0.0f}, {3.0f, 0.0f}, {3.0f, 3.0f}, {0.0f, 3.0f}};

static void test_centar(void)
{
    float dt[3];
    tacka_t p = {1.5f, 1.5f};
    geometrija_tdoa(p, MIKROFONI, 4, BRZINA_ZVUKA, dt);
    PROVJERI_BLIZU(dt[0], 0.0, 1e-7);
    PROVJERI_BLIZU(dt[1], 0.0, 1e-7);
    PROVJERI_BLIZU(dt[2], 0.0, 1e-7);
}

static void test_izvor_na_mikrofonu_0(void)
{
    float dt[3];
    tacka_t p = {0.0f, 0.0f};
    geometrija_tdoa(p, MIKROFONI, 4, BRZINA_ZVUKA, dt);
    PROVJERI_BLIZU(dt[0], 3.0 / 343.0, 1e-7);
    PROVJERI_BLIZU(dt[1], 3.0 * sqrt(2.0) / 343.0, 1e-7);
    PROVJERI_BLIZU(dt[2], 3.0 / 343.0, 1e-7);
}

static void test_granica_dijagonale(void)
{
    float t = geometrija_najveci_tdoa(MIKROFONI[0], MIKROFONI[2], BRZINA_ZVUKA);
    PROVJERI_BLIZU(t * 48000.0, 593.7, 0.1); /* oko 594 odmjerka pri 48 kHz */
}

int main(void)
{
    test_centar();
    test_izvor_na_mikrofonu_0();
    test_granica_dijagonale();

    if (greske) {
        printf("%d provjera nije prosla\n", greske);
        return 1;
    }
    printf("Svi C testovi su prosli\n");
    return 0;
}
