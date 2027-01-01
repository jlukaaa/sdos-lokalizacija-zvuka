#include "geometrija.h"

#include <math.h>

static float rastojanje(tacka_t a, tacka_t b)
{
    float dx = a.x - b.x;
    float dy = a.y - b.y;
    return sqrtf(dx * dx + dy * dy);
}

void geometrija_tdoa(tacka_t p, const tacka_t *mikrofoni, int broj_mikrofona,
                     float c, float *dt)
{
    int i;
    float d0 = rastojanje(p, mikrofoni[0]);

    for (i = 1; i < broj_mikrofona; i++)
        dt[i - 1] = (rastojanje(p, mikrofoni[i]) - d0) / c;
}

float geometrija_najveci_tdoa(tacka_t m0, tacka_t mi, float c)
{
    return rastojanje(m0, mi) / c;
}
