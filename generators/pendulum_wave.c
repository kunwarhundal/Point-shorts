/* Pendulum wave sim (Physics #5). 16 pendulums whose lengths are chosen so pendulum k
   makes (N0+k) full swings in exactly T seconds -> they drift into snakes, 2/3/4 lines,
   chaos, then line up again at T. Integrates theta'' = -(g/L) theta (small angle) with
   velocity Verlet, 200 substeps per frame. Deterministic.
   Output (stdout, text): first line "N F"; then F lines of N normalised positions;
   then lines "E t k" for every right-hand turnaround (sound cue).
   build: gcc -O3 -march=native -ffast-math pendulum_wave.c -o pw -lm
   usage: ./pw T N0 SECONDS */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define N 16
int main(int argc, char **argv) {
    double T = argc > 1 ? atof(argv[1]) : 30.0;
    int N0 = argc > 2 ? atoi(argv[2]) : 24;
    double secs = argc > 3 ? atof(argv[3]) : 33.0;
    const double g = 9.81, th0 = 0.12, fps = 30.0;
    const int sub = 200;
    double L[N], w2[N], th[N], om[N], prev_om[N];
    for (int k = 0; k < N; k++) {
        double w = 2 * M_PI * (N0 + k) / T;
        w2[k] = w * w; L[k] = g / w2[k];
        th[k] = th0; om[k] = 0; prev_om[k] = 0;
    }
    int F = (int)(secs * fps + 0.5);
    double dt = 1.0 / fps / sub;
    printf("%d %d\n", N, F);
    fprintf(stderr, "lengths: longest %.3f m shortest %.3f m\n", L[0], L[N - 1]);
    double *pos = malloc(sizeof(double) * N * F);
    char *ev = malloc(1 << 22); int evn = 0;
    double t = 0;
    for (int f = 0; f < F; f++) {
        for (int k = 0; k < N; k++) pos[f * N + k] = th[k] / th0;
        for (int s = 0; s < sub; s++) {
            for (int k = 0; k < N; k++) {
                double a = -w2[k] * th[k];
                om[k] += 0.5 * a * dt;
                th[k] += om[k] * dt;
                double a2 = -w2[k] * th[k];
                om[k] += 0.5 * a2 * dt;
                /* omega crosses + -> - is impossible at right extreme; right extreme = omega goes - to + ...
                   theta max happens when omega goes from + to -. */
                if (prev_om[k] > 0 && om[k] <= 0 && th[k] > 0 && evn < (1 << 22) - 64)
                    evn += sprintf(ev + evn, "E %.5f %d\n", t + (s + 1) * dt, k);
                prev_om[k] = om[k];
            }
        }
        t += 1.0 / fps;
    }
    for (int f = 0; f < F; f++) {
        for (int k = 0; k < N; k++) printf("%.5f ", pos[f * N + k]);
        printf("\n");
    }
    fwrite(ev, 1, evn, stdout);
    return 0;
}
