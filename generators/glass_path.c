// Poińt Physics #16 "Every bounce, its path turns to glass": one ball in a round window. Each time it
// bounces, the straight path it just flew (plus a short stub to the surface it hit) becomes a solid
// lead line. Every line cuts the window, the ball's pocket shrinks, pockets it leaves behind seal.
// Deterministic. gcc -O3 -march=native -ffast-math -o glass_path glass_path.c -lm
// usage: glass_path <seed> <speed> <radius> <angle_deg> <accel_per_bounce> <outdir> [simonly]
// out: <outdir>/frames.bin  float32 x,y per frame (30 fps)
//      <outdir>/pieces.txt  x1 y1 x2 y2 t_made t_active kind(0 path,1 stub)
//      <outdir>/bounces.txt t x y surface(0 ring,1 line) nbounce
//      <outdir>/acts.txt    k t frac           (activation k: region fraction after)
//      <outdir>/seal.bin    int16 GxG: activation index when a cell left the ball's pocket
//                           (-1 still in pocket at end, -2 wall / outside)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define CX 500.0
#define CY 900.0
#define RR 430.0
#define G 880           // grid 1 px, origin at (CX-440, CY-440)
#define GO 440.0
#define WHALF 2.5       // half line width for collisions
#define MAXP 20000
#define TRAPK 5.0

typedef struct { double x1, y1, x2, y2, tm, ta; int kind, act; } Piece;
static Piece P[MAXP]; static int NP = 0;
static short seal[G * G];
static unsigned char wall[G * G];
static int *stack, *inreg_list; static int nreg = 0; static unsigned char inreg[G * G];
static int region0 = 0;

static double segdist(double px, double py, const Piece *s, double *qx, double *qy) {
    double dx = s->x2 - s->x1, dy = s->y2 - s->y1, L = dx * dx + dy * dy, u = 0;
    if (L > 1e-9) { u = ((px - s->x1) * dx + (py - s->y1) * dy) / L; if (u < 0) u = 0; if (u > 1) u = 1; }
    *qx = s->x1 + u * dx; *qy = s->y1 + u * dy;
    return hypot(px - *qx, py - *qy);
}
static void stamp(double x1, double y1, double x2, double y2) {
    double L = hypot(x2 - x1, y2 - y1); int n = (int)(L / 0.4) + 1;
    for (int i = 0; i <= n; i++) {
        double x = x1 + (x2 - x1) * i / n - (CX - GO), y = y1 + (y2 - y1) * i / n - (CY - GO);
        for (int yy = (int)floor(y - 1.7); yy <= (int)ceil(y + 1.7); yy++)
            for (int xx = (int)floor(x - 1.7); xx <= (int)ceil(x + 1.7); xx++) {
                if (xx < 0 || yy < 0 || xx >= G || yy >= G) continue;
                if ((xx + 0.5 - x) * (xx + 0.5 - x) + (yy + 0.5 - y) * (yy + 0.5 - y) <= 1.6 * 1.6) wall[yy * G + xx] = 1;
            }
    }
}
// flood from ball cell over non-wall cells that are currently in the region; cells that drop out get seal=k
static int reflood(double bx, double by, int k) {
    int sx = (int)(bx - (CX - GO)), sy = (int)(by - (CY - GO));
    static unsigned char mark[G * G]; int sp = 0, cnt = 0;
    // find a free start cell near the ball
    int found = 0;
    for (int r = 0; r < 6 && !found; r++)
        for (int dy = -r; dy <= r && !found; dy++) for (int dx = -r; dx <= r && !found; dx++) {
            int c = (sy + dy) * G + sx + dx; if (inreg[c] && !wall[c]) { sx += dx; sy += dy; found = 1; }
        }
    if (!found) return -1;
    stack[sp++] = sy * G + sx; mark[sy * G + sx] = 1;
    while (sp) {
        int c = stack[--sp]; cnt++;
        int nb[4] = { c - 1, c + 1, c - G, c + G };
        for (int j = 0; j < 4; j++) { int d = nb[j]; if (d < 0 || d >= G * G) continue;
            if (!mark[d] && inreg[d] && !wall[d]) { mark[d] = 1; stack[sp++] = d; } }
    }
    int n2 = 0;
    for (int i = 0; i < nreg; i++) { int c = inreg_list[i];
        if (mark[c]) { inreg_list[n2++] = c; mark[c] = 0; }
        else { inreg[c] = 0; seal[c] = wall[c] ? -2 : (short)k; } }
    nreg = n2; return cnt;
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage\n"); return 1; }
    unsigned seed = atoi(argv[1]); double v = atof(argv[2]), r = atof(argv[3]), ang = atof(argv[4]) * M_PI / 180;
    double acc = atof(argv[5]); const char *od = argv[6]; int simonly = argc > 7;
    stack = malloc(sizeof(int) * G * G * 4); inreg_list = malloc(sizeof(int) * G * G);
    for (int y = 0; y < G; y++) for (int x = 0; x < G; x++) {
        int c = y * G + x; double dx = x + 0.5 - GO, dy = y + 0.5 - GO;
        if (dx * dx + dy * dy < RR * RR) { inreg[c] = 1; inreg_list[nreg++] = c; seal[c] = -1; } else seal[c] = -2;
    }
    region0 = nreg;
    srand(seed);
    // start: ball resting on the ring at angle ang, launched inward with a seeded tilt
    double nx = cos(ang), ny = sin(ang);
    double x = CX + (RR - r) * nx, y = CY + (RR - r) * ny;
    double tilt = ((rand() % 1000) / 1000.0 - 0.5) * 1.4;
    double vx = -nx * cos(tilt) + ny * sin(tilt), vy = -ny * cos(tilt) - nx * sin(tilt);
    vx *= v; vy *= v;
    double pvx = x, pvy = y;
    P[NP++] = (Piece){ x, y, CX + RR * nx, CY + RR * ny, 0, -1, 1, 0 };
    char fn[512];
    sprintf(fn, "%s/frames.bin", od); FILE *ff = simonly ? NULL : fopen(fn, "wb");
    sprintf(fn, "%s/bounces.txt", od); FILE *fb = fopen(fn, "w");
    sprintf(fn, "%s/acts.txt", od); FILE *fa = fopen(fn, "w");
    const int SUB = 80; double dt = 1.0 / (30 * SUB), t = 0; int nb = 0, nact = 0, done = 0;
    double frac = 1.0; int f;
    int maxf = 30 * 40;
    for (f = 0; f < maxf && !done; f++) {
        if (ff) { float o[2] = { (float)x, (float)y }; fwrite(o, 4, 2, ff); }
        for (int s = 0; s < SUB && !done; s++) {
            x += vx * dt; y += vy * dt; t += dt;
            // collisions: ring
            double hx = 0, hy = 0, best = 0; int surf = -1; double cx_ = 0, cy_ = 0;
            double dx = x - CX, dy = y - CY, d = hypot(dx, dy);
            if (d > RR - r) { double pen = d - (RR - r); if (pen > best) { best = pen; surf = 0; hx = -dx / d; hy = -dy / d;
                cx_ = CX + dx / d * RR; cy_ = CY + dy / d * RR; } }
            for (int i = 0; i < NP; i++) { if (!P[i].act) continue; double qx, qy;
                double dd = segdist(x, y, &P[i], &qx, &qy);
                if (dd < r + WHALF) { double pen = r + WHALF - dd; if (pen > best && dd > 1e-6) { best = pen; surf = 1;
                    hx = (x - qx) / dd; hy = (y - qy) / dd; cx_ = qx + hx * WHALF; cy_ = qy + hy * WHALF; } } }
            if (surf >= 0) {
                double vn = vx * hx + vy * hy;
                x += hx * best; y += hy * best;
                if (vn < 0) {
                    vx -= 2 * vn * hx; vy -= 2 * vn * hy;
                    double sp = hypot(vx, vy) * (1 + acc); double a2 = atan2(vy, vx);
                    vx = cos(a2) * sp; vy = sin(a2) * sp;
                    nb++;
                    if (NP + 2 < MAXP) {
                        P[NP++] = (Piece){ pvx, pvy, x, y, t, -1, 0, 0 };
                        P[NP++] = (Piece){ x, y, cx_, cy_, t, -1, 1, 0 };
                    }
                    pvx = x; pvy = y;
                    fprintf(fb, "%.5f %.2f %.2f %d %d\n", t, x, y, surf, nb);
                }
            }
            // activations
            for (int i = 0; i < NP; i++) { if (P[i].act) continue; double qx, qy;
                if (segdist(x, y, &P[i], &qx, &qy) > r + WHALF + 0.6) {
                    P[i].act = 1; P[i].ta = t; stamp(P[i].x1, P[i].y1, P[i].x2, P[i].y2);
                    int cnt = reflood(x, y, nact); frac = cnt < 0 ? 0 : (double)nreg / region0;
                    fprintf(fa, "%d %.5f %.6f\n", nact, t, frac); nact++;
                    // trapped: pocket no longer fits a ball comfortably
                    if (nreg < M_PI * r * r * TRAPK) done = 1;
                } }
        }
    }
    if (ff) { float o[2] = { (float)x, (float)y }; fwrite(o, 4, 2, ff); fclose(ff); }
    fclose(fb); fclose(fa);
    if (!simonly) {
        sprintf(fn, "%s/pieces.txt", od); FILE *fp = fopen(fn, "w");
        for (int i = 0; i < NP; i++) fprintf(fp, "%.2f %.2f %.2f %.2f %.5f %.5f %d\n", P[i].x1, P[i].y1, P[i].x2, P[i].y2, P[i].tm, P[i].ta, P[i].kind);
        fclose(fp);
        sprintf(fn, "%s/seal.bin", od); FILE *fs = fopen(fn, "wb"); fwrite(seal, 2, G * G, fs); fclose(fs);
    }
    printf("seed %u: end t=%.2f bounces=%d acts=%d frac=%.5f done=%d\n", seed, t, nb, nact, frac, done);
    return 0;
}
