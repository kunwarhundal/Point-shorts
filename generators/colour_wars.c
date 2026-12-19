// Colour Wars: 4 colour teams, each ball paints enemy tiles it hits and bounces off them.
// Deterministic. usage: ./cw sim [seed]  -> stats to stderr
//                       ./cw render [seed] > raw.bgra   (events -> cw_events.txt)
//                       ./cw still SEED t1 t2 ...  -> cw_still_<t>.png
// Look: warm paper background, candy tiles with gaps, ink title in Archivo Black.
#include <cairo.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 1080
#define H 1920
#define FPS 30
#define SUB 12
#define G 22            // grid cells per side
#define CELL 40.0
#define AX 60.0         // arena left
#define AY 430.0        // arena top
#define NT 4
#define MAXB 64

static const double TEAM[NT][3] = {
  {0.13, 0.80, 0.62},  // MINT
  {1.00, 0.33, 0.42},  // CORAL
  {1.00, 0.74, 0.16},  // GOLD
  {0.48, 0.38, 1.00}}; // VIOLET
static const char *TNAME[NT] = {"MINT", "CORAL", "GOLD", "VIOLET"};

static unsigned char grid[G][G];
typedef struct { double x, y, vx, vy; int team, alive; double born; } Ball;
static Ball b[MAXB]; static int nb = 0;
static int cnt[NT];
static int flips[NT];      // this frame
static int alive_team[NT];
static double elimT[NT];

static double T_START = 1.3;   // battle starts
static double T_X2 = 999.0;      // double balls
static double T_FAST = 17.0;   // speed up
static double T_END = 27.0;    // battle ends
static double DUR = 33.5;
static double BR = 11.0;
static double SPEED = 520.0;
static unsigned rs = 1;
static double rnd() { rs = rs * 1103515245u + 12345u; return ((rs >> 8) & 0xFFFFFF) / 16777216.0; }

static void recount() {
  for (int t = 0; t < NT; t++) cnt[t] = 0;
  for (int i = 0; i < G; i++) for (int j = 0; j < G; j++) cnt[grid[i][j]]++;
}

static void addBall(double x, double y, double ang, int team, double now) {
  if (nb >= MAXB) return;
  b[nb].x = x; b[nb].y = y; b[nb].vx = cos(ang) * SPEED; b[nb].vy = sin(ang) * SPEED;
  b[nb].team = team; b[nb].alive = 1; b[nb].born = now; nb++;
}

static void init(int seed) {
  rs = seed * 2654435761u + 7;
  for (int i = 0; i < G; i++) for (int j = 0; j < G; j++) {
    int top = i < G / 2, left = j < G / 2;
    grid[i][j] = top ? (left ? 0 : 1) : (left ? 3 : 2);
  }
  double q = G * CELL / 4;
  double cx[NT] = {AX + q, AX + 3 * q, AX + 3 * q, AX + q};
  double cy[NT] = {AY + q, AY + q, AY + 3 * q, AY + 3 * q};
  for (int t = 0; t < NT; t++) {
    addBall(cx[t], cy[t], rnd() * 2 * M_PI, t, 0);
    alive_team[t] = 1; elimT[t] = -1;
  }
  recount();
}

static int cellAt(double x, double y, int *ci, int *cj) {
  int j = (int)floor((x - AX) / CELL), i = (int)floor((y - AY) / CELL);
  if (i < 0 || j < 0 || i >= G || j >= G) return 0;
  *ci = i; *cj = j; return 1;
}

static int x2done = 0, fastdone = 0;
static double BONUS_EVERY = 1.5, nextBonus = 4.0; static double bonusT[32]; static int bonusTeam[32], nBonus = 0;
static void step(double now, double dt) {
  if (now < T_START || now > T_END) return;
  if (!x2done && now >= T_X2) {
    x2done = 1; int n0 = nb;
    for (int k = 0; k < n0; k++) if (b[k].alive) {
      double a = atan2(b[k].vy, b[k].vx) + 2.1 + rnd();
      addBall(b[k].x, b[k].y, a, b[k].team, now);
    }
  }
  // reinforcements: every BONUS_EVERY s the current leader gets a new ball
  if (now >= nextBonus && now < T_END - 1.0) {
    int lead = -1; for (int t = 0; t < NT; t++) if (alive_team[t] && (lead < 0 || cnt[t] > cnt[lead])) lead = t;
    { do { lead = (int)(rnd() * NT); } while (!alive_team[lead]); }
    for (int k = 0; k < nb; k++) if (b[k].alive && b[k].team == lead) {
      double a = atan2(b[k].vy, b[k].vx) + 1.9 + rnd(); double sp = hypot(b[k].vx, b[k].vy);
      addBall(b[k].x, b[k].y, a, lead, now); b[nb-1].vx = cos(a) * sp; b[nb-1].vy = sin(a) * sp;
      if (nBonus < 32) { bonusT[nBonus] = now; bonusTeam[nBonus] = lead; nBonus++; }
      break;
    }
    nextBonus += BONUS_EVERY;
  }
  if (!fastdone && now >= T_FAST) {
    fastdone = 1;
    for (int k = 0; k < nb; k++) { b[k].vx *= 1.45; b[k].vy *= 1.45; }
  }
  for (int k = 0; k < nb; k++) {
    Ball *p = &b[k]; if (!p->alive) continue;
    p->x += p->vx * dt; p->y += p->vy * dt;
    double L = AX + BR, R = AX + G * CELL - BR, Tp = AY + BR, Bt = AY + G * CELL - BR;
    if (p->x < L) { p->x = L; p->vx = fabs(p->vx); }
    if (p->x > R) { p->x = R; p->vx = -fabs(p->vx); }
    if (p->y < Tp) { p->y = Tp; p->vy = fabs(p->vy); }
    if (p->y > Bt) { p->y = Bt; p->vy = -fabs(p->vy); }
    int i, j;
    // x leading edge
    double sx = p->vx > 0 ? 1 : -1, sy = p->vy > 0 ? 1 : -1;
    if (cellAt(p->x + sx * BR, p->y, &i, &j) && grid[i][j] != p->team) {
      cnt[grid[i][j]]--; grid[i][j] = p->team; cnt[p->team]++; flips[p->team]++;
      p->vx = -p->vx;
    }
    if (cellAt(p->x, p->y + sy * BR, &i, &j) && grid[i][j] != p->team) {
      cnt[grid[i][j]]--; grid[i][j] = p->team; cnt[p->team]++; flips[p->team]++;
      p->vy = -p->vy;
    }
    // ball stuck inside an enemy cell (its territory vanished): it dies
    if (cellAt(p->x, p->y, &i, &j) && grid[i][j] != p->team) {
      int own = 0;
      for (int di = -1; di <= 1; di++) for (int dj = -1; dj <= 1; dj++) {
        int a = i + di, c = j + dj;
        if (a >= 0 && c >= 0 && a < G && c < G && grid[a][c] == p->team) own = 1;
      }
      if (!own) { cnt[grid[i][j]]--; grid[i][j] = p->team; cnt[p->team]++; }
    }
  }
  for (int t = 0; t < NT; t++) if (alive_team[t] && cnt[t] == 0) {
    alive_team[t] = 0; elimT[t] = now;
    for (int k = 0; k < nb; k++) if (b[k].team == t) b[k].alive = 0;
  }
}

// ------------------------------------------------------------------ drawing
static cairo_t *c; static cairo_surface_t *surf;
static void setc(const double *col, double a) { cairo_set_source_rgba(c, col[0], col[1], col[2], a); }
static void rrect(double x, double y, double w, double h, double r) {
  cairo_new_sub_path(c);
  cairo_arc(c, x + w - r, y + r, r, -M_PI / 2, 0); cairo_arc(c, x + w - r, y + h - r, r, 0, M_PI / 2);
  cairo_arc(c, x + r, y + h - r, r, M_PI / 2, M_PI); cairo_arc(c, x + r, y + r, r, M_PI, 1.5 * M_PI);
  cairo_close_path(c);
}
static void font(const char *f, double s) {
  cairo_select_font_face(c, f, CAIRO_FONT_SLANT_NORMAL, CAIRO_FONT_WEIGHT_NORMAL); cairo_set_font_size(c, s);
}
static void ctext(const char *s, double x, double y, double size, const char *f, double r, double g, double bl, double a) {
  font(f, size); cairo_text_extents_t e; cairo_text_extents(c, s, &e);
  cairo_move_to(c, x - e.width / 2 - e.x_bearing, y - e.height / 2 - e.y_bearing);
  cairo_set_source_rgba(c, r, g, bl, a); cairo_show_text(c, s);
}
static double clamp01(double x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static double eob(double t) { t = clamp01(t); double c1 = 1.70158, c3 = 2.70158; return 1 + c3 * pow(t - 1, 3) + c1 * pow(t - 1, 2); }

static unsigned char prevg[G][G]; static float flash[G][G];
static double banner(const char *s, double t0, double now, double y, const double *col) {
  double u = now - t0; if (u < 0 || u > 1.6) return 0;
  double sc = eob(u / 0.25), a = u > 1.3 ? (1.6 - u) / 0.3 : 1;
  cairo_save(c); cairo_translate(c, 500, y); cairo_scale(c, sc, sc); cairo_rotate(c, -0.05);
  font("Archivo Black", 92); cairo_text_extents_t e; cairo_text_extents(c, s, &e);
  rrect(-e.width / 2 - 34, -70, e.width + 68, 140, 26); cairo_set_source_rgba(c, 0.09, 0.08, 0.12, 0.92 * a); cairo_fill(c);
  ctext(s, 0, 0, 92, "Archivo Black", col[0], col[1], col[2], a);
  cairo_restore(c); return 1;
}

static void draw(double now, int frame) {
  // paper background with soft dot grid
  cairo_set_source_rgb(c, 0.965, 0.937, 0.890); cairo_paint(c);
  cairo_set_source_rgba(c, 0.55, 0.45, 0.35, 0.10);
  for (int y = 30; y < H; y += 46) for (int x = 30 + ((y / 46) % 2) * 23; x < W; x += 46) { cairo_arc(c, x, y, 2.4, 0, 2 * M_PI); cairo_fill(c); }
  // title
  double ink[3] = {0.10, 0.09, 0.13};
  ctext("COLOUR WARS #1", 500, 170, 40, "Archivo Black", 0.10, 0.09, 0.13, 0.55);
  if (now < T_END + 0.4) {
    double pulse = 1 + 0.04 * sin(now * 6);
    cairo_save(c); cairo_translate(c, 500, 270); cairo_scale(c, pulse, pulse);
    ctext("WHICH COLOUR WINS?", 0, 0, 68, "Archivo Black", ink[0], ink[1], ink[2], 1);
    cairo_restore(c);
    ctext("pick one before it ends", 500, 355, 40, "DM Sans", 0.25, 0.22, 0.28, 0.9);
  }
  // timer chip
  if (now >= T_START && now <= T_END) {
    char tb[16]; int left = (int)ceil(T_END - now); sprintf(tb, "0:%02d", left);
    rrect(840 - 70, 140 - 32, 140, 64, 32); cairo_set_source_rgba(c, 0.10, 0.09, 0.13, 1); cairo_fill(c);
    ctext(tb, 840, 140, 38, "Archivo Black", 1, 1, 1, 1);
  }
  // arena shadow + frame
  rrect(AX - 14, AY - 14 + 10, G * CELL + 28, G * CELL + 28, 28); cairo_set_source_rgba(c, 0.3, 0.2, 0.1, 0.18); cairo_fill(c);
  rrect(AX - 14, AY - 14, G * CELL + 28, G * CELL + 28, 28); cairo_set_source_rgb(c, 0.10, 0.09, 0.13); cairo_fill(c);
  // tiles
  for (int i = 0; i < G; i++) for (int j = 0; j < G; j++) {
    if (grid[i][j] != prevg[i][j]) { flash[i][j] = 1; prevg[i][j] = grid[i][j]; }
    const double *col = TEAM[grid[i][j]];
    double x = AX + j * CELL, y = AY + i * CELL, f = flash[i][j];
    double inset = 2.5 - 2.5 * f;
    rrect(x + inset, y + inset, CELL - 2 * inset, CELL - 2 * inset, 8);
    cairo_set_source_rgb(c, col[0] + (1 - col[0]) * 0.55 * f, col[1] + (1 - col[1]) * 0.55 * f, col[2] + (1 - col[2]) * 0.55 * f);
    cairo_fill(c);
    // glossy top
    rrect(x + 6, y + 5, CELL - 12, 8, 4); cairo_set_source_rgba(c, 1, 1, 1, 0.22); cairo_fill(c);
    flash[i][j] *= 0.80;
  }
  // balls: white rim, team core
  for (int k = 0; k < nb; k++) if (b[k].alive) {
    double s = clamp01((now - b[k].born) / 0.25); if (b[k].born == 0) s = 1;
    double r = BR * (0.3 + 0.7 * eob(s)) * 1.25;
    cairo_arc(c, b[k].x, b[k].y + 3, r + 4, 0, 2 * M_PI); cairo_set_source_rgba(c, 0, 0, 0, 0.25); cairo_fill(c);
    cairo_arc(c, b[k].x, b[k].y, r + 4, 0, 2 * M_PI); cairo_set_source_rgb(c, 1, 1, 1); cairo_fill(c);
    cairo_arc(c, b[k].x, b[k].y, r, 0, 2 * M_PI); setc(TEAM[b[k].team], 1); cairo_fill(c);
    cairo_arc(c, b[k].x, b[k].y, r * 0.55, 0, 2 * M_PI); cairo_set_source_rgba(c, 0.10, 0.09, 0.13, 0.85); cairo_fill(c);
  }
  // live score bars (stacked share bar) + numbers
  double by = 1375, bw = 880, tot = G * G, xx = AX;
  int lead = 0; for (int t = 1; t < NT; t++) if (cnt[t] > cnt[lead]) lead = t;
  rrect(AX, by - 30, bw, 60, 30); cairo_set_source_rgb(c, 0.10, 0.09, 0.13); cairo_fill(c);
  cairo_save(c); rrect(AX + 5, by - 25, bw - 10, 50, 25); cairo_clip(c);
  for (int t = 0; t < NT; t++) { double w = (bw - 10) * cnt[t] / tot; cairo_rectangle(c, xx + 5, by - 25, w + 0.5, 50); setc(TEAM[t], 1); cairo_fill(c); xx += w; }
  cairo_restore(c);
  for (int t = 0; t < NT; t++) {
    double cx = AX + 110 + t * 220, cy = 1460; char s[32];
    sprintf(s, "%d%%", (int)lround(100.0 * cnt[t] / tot));
    double big = (t == lead && now > T_START) ? 1.0 : 0.0;
    rrect(cx - 96, cy - 40, 192, 80, 20); setc(TEAM[t], alive_team[t] ? 1 : 0.25); cairo_fill(c);
    if (big > 0) { rrect(cx - 96, cy - 40, 192, 80, 20); cairo_set_line_width(c, 6); cairo_set_source_rgb(c, 0.10, 0.09, 0.13); cairo_stroke(c); }
    ctext(alive_team[t] ? s : "OUT", cx, cy - 8, 40, "Archivo Black", 0.10, 0.09, 0.13, 1);
    ctext(TNAME[t], cx, cy + 25, 20, "DM Sans", 0.10, 0.09, 0.13, 0.85);
  }
  // event banners
  double yel[3] = {1, 0.85, 0.25}, wht[3] = {1, 1, 1};
  banner("GO!", T_START - 0.05, now, AY + G * CELL / 2, wht);
  banner("x2 BALLS!", T_X2, now, AY + G * CELL / 2, yel);
  banner("SPEED UP!", T_FAST, now, AY + G * CELL / 2, yel);
  banner("LAST 5 SECONDS!", T_END - 5, now, AY + G * CELL / 2, yel);
  for (int n = 0; n < nBonus; n++) {
    double u = now - bonusT[n]; if (u < 0 || u > 0.9) continue;
    double cx = AX + 110 + bonusTeam[n] * 220, cy = 1400 - 70 * u;
    ctext("+1 BALL", cx, cy, 30, "Archivo Black", 0.10, 0.09, 0.13, 1 - u / 0.9);
  }
  for (int t = 0; t < NT; t++) if (elimT[t] > 0) { char s[32]; sprintf(s, "%s IS OUT!", TNAME[t]); banner(s, elimT[t], now, AY + G * CELL / 2 - 160, TEAM[t]); }
  // ending: winner reveal
  if (now > T_END) {
    double u = now - T_END;
    double a = clamp01(u / 0.4);
    cairo_set_source_rgba(c, 0.965, 0.937, 0.890, 0.55 * a); cairo_rectangle(c, 0, 0, W, 400); cairo_fill(c);
    char s[48]; sprintf(s, "%s WINS!", TNAME[lead]);
    double sc = eob(clamp01((u - 0.2) / 0.35));
    cairo_save(c); cairo_translate(c, 500, 270); cairo_scale(c, sc, sc);
    font("Archivo Black", 120); cairo_text_extents_t e; cairo_text_extents(c, s, &e);
    double fs = e.width > 860 ? 120 * 860 / e.width : 120;
    ctext(s, 4, 6, fs, "Archivo Black", 0.10, 0.09, 0.13, 1);
    ctext(s, 0, 0, fs, "Archivo Black", TEAM[lead][0], TEAM[lead][1], TEAM[lead][2], 1);
    cairo_restore(c);
    // crown over winner chip
    double cx = AX + 110 + lead * 220, cy = 1385 - 0 - 30 * eob(clamp01((u - 0.3) / 0.3));
    if (u > 0.3) {
      cairo_move_to(c, cx - 40, cy); cairo_line_to(c, cx - 46, cy - 46); cairo_line_to(c, cx - 20, cy - 22);
      cairo_line_to(c, cx, cy - 56); cairo_line_to(c, cx + 20, cy - 22); cairo_line_to(c, cx + 46, cy - 46);
      cairo_line_to(c, cx + 40, cy); cairo_close_path(c);
      cairo_set_source_rgb(c, 1, 0.80, 0.15); cairo_fill_preserve(c); cairo_set_line_width(c, 5); cairo_set_source_rgb(c, 0.1, 0.09, 0.13); cairo_stroke(c);
    }
    // confetti in winner colour
    unsigned s2 = 99;
    for (int n = 0; n < 120 && u > 0.2; n++) {
      s2 = s2 * 1103515245u + 12345u; double rx = ((s2 >> 8) & 0xFFFF) / 65536.0;
      s2 = s2 * 1103515245u + 12345u; double ry = ((s2 >> 8) & 0xFFFF) / 65536.0;
      double x = rx * W + 40 * sin(u * 3 + n), y = -40 + (u - 0.2) * (380 + 300 * ry) + ry * 300 - 300;
      if (y < -20 || y > H) continue;
      cairo_save(c); cairo_translate(c, x, y); cairo_rotate(c, u * 5 + n);
      cairo_rectangle(c, -9, -5, 18, 10);
      if (n % 3 == 0) cairo_set_source_rgb(c, 0.10, 0.09, 0.13); else setc(TEAM[lead], 1);
      cairo_fill(c); cairo_restore(c);
    }
    if (u > 1.6) {
      double a2 = clamp01((u - 1.6) / 0.4);
      // CTA card over arena centre
      rrect(120, AY + 250, 760, 330, 36); cairo_set_source_rgba(c, 0.10, 0.09, 0.13, 0.93 * a2); cairo_fill(c);
      ctext("Did your colour win?", 500, AY + 330, 54, "Archivo Black", 1, 1, 1, a2);
      ctext("Comment it below", 500, AY + 405, 44, "DM Sans", 1, 0.85, 0.3, a2);
      ctext("FOLLOW for daily physics", 500, AY + 500, 46, "Archivo Black", TEAM[0][0], TEAM[0][1], TEAM[0][2], a2);
    }
  }
  (void)frame;
}

int main(int argc, char **argv) {
  const char *mode = argc > 1 ? argv[1] : "sim";
  int seed = argc > 2 ? atoi(argv[2]) : 1;
  if (getenv("BE")) BONUS_EVERY = atof(getenv("BE"));
  if (getenv("X2")) T_X2 = atof(getenv("X2"));
  if (getenv("SP")) SPEED = atof(getenv("SP"));
  init(seed);
  int render = !strcmp(mode, "render"), still = !strcmp(mode, "still");
  FILE *ev = NULL;
  if (render || still) {
    surf = cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H); c = cairo_create(surf);
    for (int i = 0; i < G; i++) for (int j = 0; j < G; j++) prevg[i][j] = grid[i][j];
    if (render) ev = fopen("cw_events.txt", "w");
  }
  int nf = (int)(DUR * FPS);
  int leadHist[64]; int lc = 0, prevLead = -1;
  for (int f = 0; f < nf; f++) {
    double now = (double)f / FPS;
    for (int t = 0; t < NT; t++) flips[t] = 0;
    for (int s = 0; s < SUB; s++) step(now + (double)s / (FPS * SUB), 1.0 / (FPS * SUB));
    int lead = 0; for (int t = 1; t < NT; t++) if (cnt[t] > cnt[lead]) lead = t;
    if (now > T_START && now < T_END && lead != prevLead) { if (lc < 64) leadHist[lc++] = lead; prevLead = lead; }
    if (!render && !still && f % FPS == 0) fprintf(stderr, "t=%2d %3d %3d %3d %3d lead=%s\n", f / FPS, cnt[0], cnt[1], cnt[2], cnt[3], TNAME[lead]);
    if (render) {
      fprintf(ev, "%d %d %d %d %d %d\n", f, flips[0], flips[1], flips[2], flips[3], lead);
      draw(now, f); cairo_surface_flush(surf);
      fwrite(cairo_image_surface_get_data(surf), 1, W * H * 4, stdout);
    }
    if (still) {
      for (int a = 3; a < argc; a++) if ((int)(atof(argv[a]) * FPS) == f) {
        draw(now, f); char fn[64]; sprintf(fn, "cw_still_%s.png", argv[a]); cairo_surface_write_to_png(surf, fn);
      }
    }
  }
  if (!render && !still) {
    fprintf(stderr, "lead changes: %d (", lc - 1);
    for (int i = 0; i < lc; i++) fprintf(stderr, "%s ", TNAME[leadHist[i]]);
    fprintf(stderr, ") elim: %.1f %.1f %.1f %.1f\n", elimT[0], elimT[1], elimT[2], elimT[3]);
  }
  if (ev) fclose(ev);
  return 0;
}
