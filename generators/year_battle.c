// 2026 vs 2027 territory battle. Each ball lives in its own colour, bounces off enemy
// tiles and flips them. Deterministic. Escalation: +1 ball each at T_ADD1/T_ADD2, speed-ups.
// usage: ./yb sim SEED            -> one stats line (lead changes, behind window, final margin)
//        ./yb dump SEED out.bin   -> per-frame state for year_battle.py
// gcc -O3 -march=native -ffast-math year_battle.c -o yb -lm
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define G 22
#define CELL 40.0
#define FPS 30
#define SUB 16
#define MAXB 8
#define T_END 26.0
#define R 15.0

static unsigned char grid[G][G];   // 0 = 2026 (left), 1 = 2027 (right)
typedef struct { double x, y, vx, vy; int team, pc; } Ball;
static Ball b[MAXB]; static int nb;
static unsigned long long rs;
static double rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (rs >> 11) * (1.0 / 9007199254740992.0); }

static int pierce_at(double t) { return t < 4.0 ? 1 : (t < 13.0 ? 2 : 3); }
static double speed_at(double t) { return t < 4.0 ? 600.0 : (t < 13.0 ? 720.0 : 880.0); }

static void add_ball(int team) {
  Ball *p = &b[nb++];
  // spawn deep in own territory at a random free spot
  for (int tries = 0; tries < 500; tries++) {
    int cx = (int)(rnd() * G), cy = (int)(rnd() * G);
    if (grid[cy][cx] != team) continue;
    int ok = 1;
    for (int dy = -1; dy <= 1 && ok; dy++) for (int dx = -1; dx <= 1; dx++) {
      int xx = cx + dx, yy = cy + dy;
      if (xx < 0 || yy < 0 || xx >= G || yy >= G || grid[yy][xx] != team) { ok = 0; break; }
    }
    if (!ok) continue;
    p->x = (cx + 0.5) * CELL; p->y = (cy + 0.5) * CELL; break;
  }
  double a = rnd() * 2 * M_PI;
  p->vx = cos(a); p->vy = sin(a); p->team = team; p->pc = 0;
}

int main(int argc, char **argv) {
  if (argc < 3) return 1;
  int dump = !strcmp(argv[1], "dump");
  rs = 88172645463325252ULL ^ (unsigned long long)atoll(argv[2]) * 2654435761ULL;
  for (int i = 0; i < 20; i++) rnd();
  FILE *f = dump ? fopen(argv[3], "wb") : NULL;
  for (int y = 0; y < G; y++) for (int x = 0; x < G; x++) grid[y][x] = x >= G / 2;
  nb = 0; add_ball(0); add_ball(1);
  int nf = (int)(T_END * FPS) + 1, lead = 0, changes = 0;
  double behind_from = -1, behind_to = -1, lastchange = 0;
  int add1 = 0, add2 = 0;
  for (int fr = 0; fr < nf; fr++) {
    double t = fr / (double)FPS;
    if (!add1 && t >= 4.0) { add_ball(0); add_ball(1); add1 = 1; }
    if (!add2 && t >= 13.0) { add_ball(0); add_ball(1); add2 = 1; }
    int flips[2] = {0, 0}, walls = 0;
    double sp = speed_at(t), dt = 1.0 / FPS / SUB;
    for (int s = 0; s < SUB; s++) {
      for (int i = 0; i < nb; i++) {
        Ball *p = &b[i];
        p->x += p->vx * sp * dt; p->y += p->vy * sp * dt;
        double L = G * CELL;
        if (p->x < R) { p->x = R; p->vx = fabs(p->vx); walls++; }
        if (p->x > L - R) { p->x = L - R; p->vx = -fabs(p->vx); walls++; }
        if (p->y < R) { p->y = R; p->vy = fabs(p->vy); walls++; }
        if (p->y > L - R) { p->y = L - R; p->vy = -fabs(p->vy); walls++; }
        int x0 = (int)((p->x - R) / CELL), x1 = (int)((p->x + R) / CELL);
        int y0 = (int)((p->y - R) / CELL), y1 = (int)((p->y + R) / CELL);
        double best = 1e9; int bx = -1, by = -1; double nx = 0, ny = 0;
        for (int cy = y0; cy <= y1; cy++) for (int cx = x0; cx <= x1; cx++) {
          if (cx < 0 || cy < 0 || cx >= G || cy >= G) continue;
          if (grid[cy][cx] == p->team) continue;
          double qx = fmax(cx * CELL, fmin(p->x, (cx + 1) * CELL));
          double qy = fmax(cy * CELL, fmin(p->y, (cy + 1) * CELL));
          double dx = p->x - qx, dy = p->y - qy, d = sqrt(dx * dx + dy * dy);
          if (d < R && d < best) { best = d; bx = cx; by = cy; if (d > 1e-6) { nx = dx / d; ny = dy / d; } else { nx = -p->vx; ny = -p->vy; } }
        }
        if (bx >= 0) {
          grid[by][bx] = p->team; flips[p->team]++;
          if (++p->pc < pierce_at(t)) continue;
          p->pc = 0;
          double vn = p->vx * nx + p->vy * ny;
          if (vn < 0) { p->vx -= 2 * vn * nx; p->vy -= 2 * vn * ny; }
          double j = (rnd() - 0.5) * 0.12, c = cos(j), sn = sin(j);
          double vx = p->vx * c - p->vy * sn, vy = p->vx * sn + p->vy * c;
          double m = sqrt(vx * vx + vy * vy); p->vx = vx / m; p->vy = vy / m;
          p->x += nx * (R - best + 0.5); p->y += ny * (R - best + 0.5);
        }
      }
    }
    int c27 = 0; for (int y = 0; y < G; y++) for (int x = 0; x < G; x++) c27 += grid[y][x];
    int c26 = G * G - c27, nl = c27 > c26 ? 1 : (c26 > c27 ? -1 : lead);
    if (nl != lead && lead != 0 && t > 0.5) { changes++; lastchange = t; }
    lead = nl;
    if (c27 < c26 - 4) { if (behind_from < 0) behind_from = t; behind_to = t; }
    if (f) {
      fwrite(&t, sizeof t, 1, f);
      fwrite(grid, 1, G * G, f);
      fwrite(&nb, sizeof nb, 1, f);
      for (int i = 0; i < MAXB; i++) { double v[3] = {b[i].x, b[i].y, (double)b[i].team}; fwrite(v, sizeof v, 1, f); }
      fwrite(flips, sizeof flips, 1, f); fwrite(&walls, sizeof walls, 1, f);
    }
    if (fr == nf - 1)
      printf("seed %s changes %d last %.1f behind %.1f-%.1f final 26:%d 27:%d margin %d\n",
             argv[2], changes, lastchange, behind_from, behind_to, c26, c27, c27 - c26);
  }
  if (f) fclose(f);
  return 0;
}
