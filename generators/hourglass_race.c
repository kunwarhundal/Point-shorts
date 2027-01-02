/* Poińt Physics #17: three hourglasses, same marbles, same neck. Only what sits above the hole differs:
   A = nothing, B = one blocker peg, C = a slow spinner. Deterministic 2D soft-sphere (DEM) sim.
   build: gcc -O3 -march=native -ffast-math -o hourglass_race hourglass_race.c -lm
   run:   ./hourglass_race out.bin events.txt N seed g tmax
   out.bin: per frame (30 fps) float32 [3][N][3] (x, y, r) then float32 spinner angle.
   events: "t glass P k" (ball k passed the neck; P = running count), "t glass E" (glass empty). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define MAXN 400
#define NG 3
static const double CXS[NG] = {200, 500, 800};
#define TOP 430.0
#define NECK 930.0
#define BOT 1440.0
#define HW 122.0        /* half width of bulbs */
static double NH = 30.0;   /* half width of neck (argv 7) */
#define NECKLEN 14.0

typedef struct { double x1, y1, x2, y2; } Seg;
static Seg segs[NG][16]; static int nseg[NG];
static double px[NG][MAXN], py[NG][MAXN], vx[NG][MAXN], vy[NG][MAXN], rr[NG][MAXN];
static int passed[NG][MAXN], npass[NG], emptyT[NG];
static int N;
static unsigned long long rs = 88172645463325252ULL;
static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }

static void addseg(int g, double a, double b, double c, double d) { Seg s = {a, b, c, d}; segs[g][nseg[g]++] = s; }

static void build(int g) {
    double cx = CXS[g]; nseg[g] = 0;
    double yA = TOP + 250, yB = NECK, yC = NECK + NECKLEN, yD = NECK + NECKLEN + 230;
    for (int s = -1; s <= 1; s += 2) {
        addseg(g, cx + s * HW, TOP - 300, cx + s * HW, yA);
        addseg(g, cx + s * HW, yA, cx + s * NH, yB);
        addseg(g, cx + s * NH, yB, cx + s * NH, yC);
        addseg(g, cx + s * NH, yC, cx + s * HW, yD);
        addseg(g, cx + s * HW, yD, cx + s * HW, BOT);
    }
    addseg(g, cx - HW, BOT, cx + HW, BOT);
}

static const double K = 4.0e5, DAMP = 60.0, MU = 0.25;   /* mass = 1 */
static double gravity;
static double spin_ang, SPIN_W = 2.6;

static void contact(int g, int i, double nx, double ny, double ov, double wvx, double wvy, double *fx, double *fy) {
    double rvx = vx[g][i] - wvx, rvy = vy[g][i] - wvy;
    double vn = rvx * nx + rvy * ny;
    double fn = K * ov - DAMP * vn; if (fn < 0) fn = 0;
    double tx = -ny, ty = nx, vt = rvx * tx + rvy * ty;
    double ft = -vt * 8.0; double lim = MU * fn; if (ft > lim) ft = lim; if (ft < -lim) ft = -lim;
    *fx += fn * nx + ft * tx; *fy += fn * ny + ft * ty;
}

static void seg_contact(int g, int i, double x1, double y1, double x2, double y2, double wx, double wy, double pivx, double pivy, double w, double *fx, double *fy) {
    double dx = x2 - x1, dy = y2 - y1, L2 = dx * dx + dy * dy;
    double u = ((px[g][i] - x1) * dx + (py[g][i] - y1) * dy) / L2; if (u < 0) u = 0; if (u > 1) u = 1;
    double cx = x1 + u * dx, cy = y1 + u * dy, ex = px[g][i] - cx, ey = py[g][i] - cy, d2 = ex * ex + ey * ey, r = rr[g][i];
    if (d2 < r * r && d2 > 1e-9) {
        double d = sqrt(d2);
        double wvx = wx, wvy = wy;
        if (w != 0) { wvx = -w * (cy - pivy); wvy = w * (cx - pivx); }
        contact(g, i, ex / d, ey / d, r - d, wvx, wvy, fx, fy);
    }
}

#define GS 22.0
#define GW 64
#define GH 110
static int head[GW * GH], nxt[MAXN];

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    FILE *fo = fopen(argv[1], "wb"), *fe = fopen(argv[2], "w");
    N = atoi(argv[3]); rs ^= (unsigned long long)atoi(argv[4]) * 2654435761ULL; gravity = atof(argv[5]); double tmax = atof(argv[6]); if (argc > 7) NH = atof(argv[7]); double kper = argc > 8 ? atof(argv[8]) : 0, kdv = argc > 9 ? atof(argv[9]) : 0; double pegY = NECK - (argc > 10 ? atof(argv[10]) : 44); int nk = 1; if (argc > 11) SPIN_W = atof(argv[11]);
    for (int k = 0; k < 20; k++) rnd();
    double pegR = 15.0;
    double spinL = 34.0, spinY = NECK - 62;
    /* initial positions (identical in all three glasses) */
    double ix[MAXN], iy[MAXN], ir[MAXN];
    for (int i = 0; i < N; i++) {
        ir[i] = 8.4 + 1.4 * rnd();
        int row = i / 11, col = i % 11;
        ix[i] = -100 + col * 20 + (row & 1) * 9 + 2 * rnd();
        iy[i] = TOP - 280 + row * 19.0;
    }
    for (int g = 0; g < NG; g++) {
        build(g);
        for (int i = 0; i < N; i++) { px[g][i] = CXS[g] + ix[i]; py[g][i] = iy[i]; vx[g][i] = vy[g][i] = 0; rr[g][i] = ir[i]; passed[g][i] = 0; }
        npass[g] = 0; emptyT[g] = 0;
    }
    double dt = 1.0 / 30.0 / 160.0;
    double settle = 2.5; /* gate closed, not recorded */
    long step = 0; long nsteps = (long)((settle + tmax) * 30 * 160);
    for (step = 0; step <= nsteps; step++) {
        double t = step * dt - settle;
        int gate = t < 0;
        spin_ang = (t > 0 ? t : 0) * SPIN_W;
        if (kper > 0 && t >= nk * kper) { /* the table gets a knock: every marble in every glass jolts up */
            for (int g = 0; g < NG; g++) for (int i = 0; i < N; i++) { vy[g][i] -= kdv; vx[g][i] += (rnd() - 0.5) * kdv * 0.3; }
            fprintf(fe, "%.4f -1 K %d\n", t, nk); nk++;
        }
        if (step % 160 == 0 && t >= -1e-9) {
            float buf[NG * MAXN * 3];
            int q = 0;
            for (int g = 0; g < NG; g++) for (int i = 0; i < N; i++) { buf[q++] = px[g][i]; buf[q++] = py[g][i]; buf[q++] = rr[g][i]; }
            fwrite(buf, sizeof(float), q, fo);
            float a = spin_ang; fwrite(&a, sizeof(float), 1, fo);
        }
        for (int g = 0; g < NG; g++) {
            double cx = CXS[g];
            memset(head, -1, sizeof(head));
            for (int i = 0; i < N; i++) {
                int gx = (int)((px[g][i] - cx + 700) / GS), gy = (int)((py[g][i] + 300) / GS);
                if (gx < 0) gx = 0; if (gx >= GW) gx = GW - 1; if (gy < 0) gy = 0; if (gy >= GH) gy = GH - 1;
                int c = gy * GW + gx; nxt[i] = head[c]; head[c] = i;
            }
            static double fx[MAXN], fy[MAXN];
            for (int i = 0; i < N; i++) { fx[i] = 0; fy[i] = gravity; }
            for (int i = 0; i < N; i++) {
                int gx = (int)((px[g][i] - cx + 700) / GS), gy = (int)((py[g][i] + 300) / GS);
                for (int oy = -1; oy <= 1; oy++) for (int ox = -1; ox <= 1; ox++) {
                    int X = gx + ox, Y = gy + oy; if (X < 0 || Y < 0 || X >= GW || Y >= GH) continue;
                    for (int j = head[Y * GW + X]; j >= 0; j = nxt[j]) {
                        if (j <= i) continue;
                        double dx = px[g][i] - px[g][j], dy = py[g][i] - py[g][j], R = rr[g][i] + rr[g][j], d2 = dx * dx + dy * dy;
                        if (d2 < R * R && d2 > 1e-9) {
                            double d = sqrt(d2), nx = dx / d, ny = dy / d, ov = R - d;
                            double rvx = vx[g][i] - vx[g][j], rvy = vy[g][i] - vy[g][j], vn = rvx * nx + rvy * ny;
                            double fn = K * ov - DAMP * vn; if (fn < 0) fn = 0;
                            double tx = -ny, ty = nx, vt = rvx * tx + rvy * ty, ft = -vt * 8.0, lim = MU * fn;
                            if (ft > lim) ft = lim; if (ft < -lim) ft = -lim;
                            double Fx = fn * nx + ft * tx, Fy = fn * ny + ft * ty;
                            fx[i] += Fx; fy[i] += Fy; fx[j] -= Fx; fy[j] -= Fy;
                        }
                    }
                }
                for (int s = 0; s < nseg[g]; s++) seg_contact(g, i, segs[g][s].x1, segs[g][s].y1, segs[g][s].x2, segs[g][s].y2, 0, 0, 0, 0, 0, &fx[i], &fy[i]);
                if (gate) seg_contact(g, i, cx - NH - 5, NECK, cx + NH + 5, NECK, 0, 0, 0, 0, 0, &fx[i], &fy[i]);
                if (g == 1) { /* blocker peg */
                    double dx = px[g][i] - cx, dy = py[g][i] - pegY, d2 = dx * dx + dy * dy, R = pegR + rr[g][i];
                    if (d2 < R * R) { double d = sqrt(d2); contact(g, i, dx / d, dy / d, R - d, 0, 0, &fx[i], &fy[i]); }
                }
                if (g == 2) { /* spinner */
                    double ca = cos(spin_ang), sa = sin(spin_ang);
                    seg_contact(g, i, cx - spinL * ca, spinY - spinL * sa, cx + spinL * ca, spinY + spinL * sa, 0, 0, cx, spinY, gate ? 0 : SPIN_W, &fx[i], &fy[i]);
                }
            }
            for (int i = 0; i < N; i++) {
                vx[g][i] += fx[i] * dt; vy[g][i] += fy[i] * dt;
                px[g][i] += vx[g][i] * dt; py[g][i] += vy[g][i] * dt;
                if (!passed[g][i] && py[g][i] > NECK + NECKLEN + 2 && t > 0) {
                    passed[g][i] = 1; npass[g]++;
                    fprintf(fe, "%.4f %d P %d %d\n", t, g, npass[g], i);
                    if (npass[g] == N && !emptyT[g]) { emptyT[g] = 1; fprintf(fe, "%.4f %d E\n", t, g); }
                }
            }
        }
    }
    for (int g = 0; g < NG; g++) fprintf(stderr, "glass %d passed %d\n", g, npass[g]);
    fclose(fo); fclose(fe);
    return 0;
}
