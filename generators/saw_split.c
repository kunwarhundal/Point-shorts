// Ball-split overflow sim. usage: split sim | split render > raw.bgra  (events -> events.txt)
#include <cairo.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define W 1080
#define H 1920
#define FPS 30
#define SUB 8
#define MAXB 6000
#define MAXP 6000
#define NHUE 36

static double CX = 540, CY = 840, R = 470;   // arena
static double SR = 88;
static double SX = 540, SY = 840 + 470 - 125;                         // saw tip radius
static double BR = 10;                         // ball radius
static int CAP = 5200;
static int burst = 0;
static double GRAV = 1300;
static double PULL = 0;
static double VMIN = 420;

typedef struct { double x, y, vx, vy; float cool; int hue; float born; } Ball;
typedef struct { double x, y, vx, vy; float life; int hue; } Part;
static Ball b[MAXB]; static int nb = 0;
static Part p[MAXP]; static int np = 0;
static double sawAng = 0, sawSpin = 3.2; // rad/s
static unsigned rs = 12345;
static double rnd() { rs = rs * 1103515245u + 12345u; return ((rs >> 8) & 0xFFFFFF) / 16777216.0; }

static const double PAL[6][3] = {
  {1.00, 0.25, 0.55}, {1.00, 0.55, 0.15}, {1.00, 0.85, 0.20},
  {0.65, 0.30, 1.00}, {0.20, 0.80, 1.00}, {0.30, 1.00, 0.55}};
static void hueRGB(int h, double *r, double *g, double *bl) {
  double t = (double)(h % NHUE) / NHUE * 6.0; int i = (int)t; double f = t - i;
  const double *a = PAL[i % 6], *c = PAL[(i + 1) % 6];
  *r = a[0] + (c[0] - a[0]) * f; *g = a[1] + (c[1] - a[1]) * f; *bl = a[2] + (c[2] - a[2]) * f;
}

// grid
#define GC 20
#define GN 52
static int gcount[GN * GN + 1], gidx[MAXB], gstart[GN * GN + 1];
static int splitsThisFrame = 0;
static double simT = 0;

static void setVel(Ball *q, double vx, double vy, double dt) { (void)dt; q->vx = vx; q->vy = vy; }

static void addParts(double x, double y, int hue, int n) {
  for (int k = 0; k < n && np < MAXP; k++) {
    double a = rnd() * 6.2832, s = 80 + rnd() * 260;
    p[np++] = (Part){x, y, cos(a) * s, sin(a) * s, 0.35f + (float)rnd() * 0.35f, hue};
  }
}

static void step(double dt) {
  // integrate
  for (int i = 0; i < nb; i++) {
    Ball *q = &b[i];
    { double dx = CX - q->x, dy = CY - q->y, d = sqrt(dx*dx+dy*dy) + 1e-6;
      q->vx += dx / d * PULL * dt; q->vy += dy / d * PULL * dt + GRAV * dt; }
    double sp = sqrt(q->vx*q->vx + q->vy*q->vy);
    if (sp > 1800) { q->vx *= 1800/sp; q->vy *= 1800/sp; }
    q->x += q->vx * dt; q->y += q->vy * dt;
    if (q->cool > 0) q->cool -= dt;
  }
  // ball-ball via grid
  memset(gcount, 0, sizeof gcount);
  int *cell = malloc(sizeof(int) * nb);
  for (int i = 0; i < nb; i++) {
    int gx = (int)((b[i].x - (CX - R)) / GC), gy = (int)((b[i].y - (CY - R)) / GC);
    if (gx < 0) gx = 0; if (gy < 0) gy = 0; if (gx >= GN) gx = GN - 1; if (gy >= GN) gy = GN - 1;
    cell[i] = gy * GN + gx; gcount[cell[i]]++;
  }
  gstart[0] = 0; for (int c = 0; c < GN * GN; c++) gstart[c + 1] = gstart[c] + gcount[c];
  int fill[GN * GN]; memcpy(fill, gstart, sizeof(int) * GN * GN);
  for (int i = 0; i < nb; i++) gidx[fill[cell[i]]++] = i;
  double d2min = 4 * BR * BR;
  for (int i = 0; i < nb; i++) {
    int c = cell[i], gx = c % GN, gy = c / GN;
    for (int oy = -1; oy <= 1; oy++) for (int ox = -1; ox <= 1; ox++) {
      int nx = gx + ox, ny = gy + oy; if (nx < 0 || ny < 0 || nx >= GN || ny >= GN) continue;
      int cc = ny * GN + nx;
      for (int k = gstart[cc]; k < gstart[cc + 1]; k++) {
        int j = gidx[k]; if (j <= i) continue;
        double dx = b[j].x - b[i].x, dy = b[j].y - b[i].y, d2 = dx * dx + dy * dy;
        if (d2 < d2min && d2 > 1e-9) {
          double d = sqrt(d2), o = (2 * BR - d) * 0.5 / d;
          b[i].x -= dx * o; b[i].y -= dy * o; b[j].x += dx * o; b[j].y += dy * o;
          double nx = dx / d, ny = dy / d;
          double rv = (b[j].vx - b[i].vx) * nx + (b[j].vy - b[i].vy) * ny;
          if (rv < 0) { double im = -0.75 * rv; b[i].vx -= im*nx; b[i].vy -= im*ny; b[j].vx += im*nx; b[j].vy += im*ny; }
        }
      }
    }
  }
  free(cell);
  // saw + walls
  int n0 = nb;
  for (int i = 0; i < n0; i++) {
    Ball *q = &b[i];
    double dx = q->x - SX, dy = q->y - SY, d = sqrt(dx * dx + dy * dy);
    // saw
    if (!burst && d < SR + BR) {
      double nx = dx / d, ny = dy / d;
      q->x = SX + nx * (SR + BR + 0.5); q->y = SY + ny * (SR + BR + 0.5);
      double tx = -ny, ty = nx; // spin tangent
      if (q->cool <= 0 && nb < CAP) {
        double s = 900 + rnd() * 500, spread = 0.25 + rnd() * 0.35;
        double c1 = cos(spread), s1 = sin(spread);
        double ax = nx * c1 - ny * s1, ay = nx * s1 + ny * c1;
        double bx = nx * c1 + ny * s1, by = -nx * s1 + ny * c1;
        double spinv = sawSpin * SR * 0.3;
        Ball nbb = *q;
        nbb.hue = (q->hue + 2 + (int)(rnd() * 4)) % NHUE;
        nbb.x += bx * 2; nbb.y += by * 2;
        setVel(q, ax * s + tx * spinv, ay * s + ty * spinv, dt);
        setVel(&nbb, bx * s + tx * spinv, by * s + ty * spinv, dt);
        q->cool = nbb.cool = 0.30f; nbb.born = (float)simT;
        b[nb++] = nbb;
        splitsThisFrame++;
        addParts(q->x, q->y, q->hue, np < 2500 ? 6 : 1);
      } else {
        double vn = q->vx * nx + q->vy * ny;
        if (vn < 0) { q->vx -= 1.8 * vn * nx; q->vy -= 1.8 * vn * ny; }
      }
    }
    // wall
    dx = q->x - CX; dy = q->y - CY; d = sqrt(dx * dx + dy * dy);
    if (!burst && d > R - BR) {
      double nx = dx / d, ny = dy / d;
      q->x = CX + nx * (R - BR); q->y = CY + ny * (R - BR);
      double vn = q->vx * nx + q->vy * ny;
      if (vn > 0) {
        q->vx -= 2 * vn * nx; q->vy -= 2 * vn * ny;
        q->vx += 0.12 * vn * nx; q->vy += 0.12 * vn * ny; // restitution ~0.88
        double j = (rnd() - 0.5) * 0.25, cj = cos(j), sj = sin(j);
        double vx = q->vx * cj - q->vy * sj, vy = q->vx * sj + q->vy * cj; q->vx = vx; q->vy = vy;
      }
    }
  }
  sawAng += sawSpin * dt;
  simT += dt;
}

static void stepParts(double dt) {
  int w = 0;
  for (int i = 0; i < np; i++) {
    Part *q = &p[i]; q->life -= dt; if (q->life <= 0) continue;
    q->vy += GRAV * 0.5 * dt; q->vx *= 0.97; q->vy *= 0.97;
    q->x += q->vx * dt; q->y += q->vy * dt;
    p[w++] = *q;
  }
  np = w;
}

// ---------- render ----------
static cairo_surface_t *sprite[NHUE];
static void makeSprites() {
  int S = (int)(BR * 2 + 4);
  for (int h = 0; h < NHUE; h++) {
    sprite[h] = cairo_image_surface_create(CAIRO_FORMAT_ARGB32, S, S);
    cairo_t *c = cairo_create(sprite[h]);
    double r, g, bl; hueRGB(h, &r, &g, &bl);
    double m = S / 2.0;
    cairo_pattern_t *pt = cairo_pattern_create_radial(m - 3, m - 3, 1, m, m, BR);
    cairo_pattern_add_color_stop_rgb(pt, 0, fmin(1, r + 0.45), fmin(1, g + 0.45), fmin(1, bl + 0.45));
    cairo_pattern_add_color_stop_rgb(pt, 0.55, r, g, bl);
    cairo_pattern_add_color_stop_rgb(pt, 1, r * 0.45, g * 0.45, bl * 0.45);
    cairo_arc(c, m, m, BR, 0, 6.2832); cairo_set_source(c, pt); cairo_fill(c);
    cairo_arc(c, m - 3.5, m - 3.5, 2.4, 0, 6.2832); cairo_set_source_rgba(c, 1, 1, 1, 0.85); cairo_fill(c);
    cairo_pattern_destroy(pt); cairo_destroy(c);
  }
}

static cairo_surface_t *bg;
static void makeBG() {
  bg = cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H);
  cairo_t *c = cairo_create(bg);
  cairo_pattern_t *pt = cairo_pattern_create_linear(0, 0, 0, H);
  cairo_pattern_add_color_stop_rgb(pt, 0, 0.07, 0.06, 0.14);
  cairo_pattern_add_color_stop_rgb(pt, 1, 0.02, 0.02, 0.05);
  cairo_set_source(c, pt); cairo_paint(c); cairo_pattern_destroy(pt);
  // arena glow + floor
  for (int k = 6; k >= 1; k--) {
    cairo_arc(c, CX, CY, R + k * 5, 0, 6.2832);
    cairo_set_source_rgba(c, 0.2, 0.9, 1.0, 0.035 * (7 - k)); cairo_set_line_width(c, 6); cairo_stroke(c);
  }
  cairo_arc(c, CX, CY, R, 0, 6.2832); cairo_set_source_rgb(c, 0.05, 0.05, 0.10); cairo_fill(c);
  cairo_arc(c, CX, CY, R + 4, 0, 6.2832); cairo_set_source_rgb(c, 0.35, 0.95, 1.0); cairo_set_line_width(c, 8); cairo_stroke(c);
  // hook text
  cairo_select_font_face(c, "Poppins", CAIRO_FONT_SLANT_NORMAL, CAIRO_FONT_WEIGHT_BOLD);
  const char *l1 = "EVERY HIT = 2 BALLS";
  cairo_set_font_size(c, 62); cairo_text_extents_t e; cairo_text_extents(c, l1, &e);
  cairo_move_to(c, W / 2 - e.width / 2 - e.x_bearing, 250);
  cairo_set_source_rgb(c, 1, 1, 1); cairo_show_text(c, l1);
  const char *l2 = "WILL IT OVERFLOW?";
  cairo_set_font_size(c, 54); cairo_text_extents(c, l2, &e);
  cairo_move_to(c, W / 2 - e.width / 2 - e.x_bearing, 325);
  cairo_set_source_rgb(c, 1.0, 0.82, 0.2); cairo_show_text(c, l2);
  cairo_destroy(c);
}

static void drawSaw(cairo_t *c) {
  int T = 14; double rin = SR - 16, rout = SR;
  cairo_save(c); cairo_translate(c, SX, SY); cairo_rotate(c, sawAng);
  cairo_new_path(c);
  for (int k = 0; k < T; k++) {
    double a0 = k * 6.2832 / T, a1 = (k + 0.85) * 6.2832 / T, a2 = (k + 1) * 6.2832 / T;
    if (k == 0) cairo_move_to(c, cos(a0) * rin, sin(a0) * rin);
    cairo_line_to(c, cos(a1) * rout, sin(a1) * rout);
    cairo_line_to(c, cos(a2) * rin, sin(a2) * rin);
  }
  cairo_close_path(c);
  cairo_pattern_t *pt = cairo_pattern_create_linear(-SR, -SR, SR, SR);
  cairo_pattern_add_color_stop_rgb(pt, 0, 0.95, 0.96, 1.0);
  cairo_pattern_add_color_stop_rgb(pt, 0.5, 0.55, 0.58, 0.65);
  cairo_pattern_add_color_stop_rgb(pt, 1, 0.85, 0.87, 0.92);
  cairo_set_source(c, pt); cairo_fill_preserve(c); cairo_pattern_destroy(pt);
  cairo_set_source_rgb(c, 0.25, 0.27, 0.32); cairo_set_line_width(c, 2.5); cairo_stroke(c);
  cairo_arc(c, 0, 0, 30, 0, 6.2832); cairo_set_source_rgb(c, 0.3, 0.32, 0.38); cairo_fill(c);
  for (int k = 0; k < 5; k++) { double a = k * 1.2566; cairo_arc(c, cos(a) * 18, sin(a) * 18, 4, 0, 6.2832); cairo_set_source_rgb(c, 0.8, 0.82, 0.88); cairo_fill(c); }
  cairo_arc(c, 0, 0, 7, 0, 6.2832); cairo_set_source_rgb(c, 0.15, 0.95, 1.0); cairo_fill(c);
  cairo_restore(c);
}

static void fmtNum(int n, char *o) {
  if (n >= 1000) sprintf(o, "%d,%03d", n / 1000, n % 1000); else sprintf(o, "%d", n);
}

static void drawFrame(cairo_t *c, int frame, double pulse, int done, double doneT) {
  cairo_set_source_surface(c, bg, 0, 0); cairo_paint(c);
  cairo_save(c); if (!burst) { cairo_arc(c, CX, CY, R, 0, 6.2832); cairo_clip(c); }
  for (int i = 0; i < np; i++) {
    double r, g, bl; hueRGB(p[i].hue, &r, &g, &bl);
    cairo_set_source_rgba(c, r, g, bl, fmin(1, p[i].life * 2.5));
    cairo_rectangle(c, p[i].x - 2.5, p[i].y - 2.5, 5, 5); cairo_fill(c);
  }
  double off = BR + 2;
  for (int i = 0; i < nb; i++) {
    cairo_set_source_surface(c, sprite[b[i].hue], b[i].x - off, b[i].y - off); cairo_paint(c);
  }
  cairo_restore(c);
  drawSaw(c);
  // counter
  char num[32], txt[48]; fmtNum(nb, num); sprintf(txt, "%s BALL%s", num, nb == 1 ? "" : "S");
  cairo_select_font_face(c, "Poppins", CAIRO_FONT_SLANT_NORMAL, CAIRO_FONT_WEIGHT_BOLD);
  double fs = 96 * (1 + 0.12 * pulse);
  cairo_set_font_size(c, fs); cairo_text_extents_t e; cairo_text_extents(c, txt, &e);
  double tx = W / 2 - e.width / 2 - e.x_bearing, ty = CY + R + 170;
  cairo_move_to(c, tx + 5, ty + 6); cairo_set_source_rgba(c, 0, 0, 0, 0.6); cairo_show_text(c, txt);
  cairo_move_to(c, tx, ty); cairo_set_source_rgb(c, 1, 1, 1); cairo_show_text(c, txt);
  if (done) {
    const char *o = "OVERFLOW!";
    double s = fmin(1.0, doneT * 4); double sz = 150 * (0.6 + 0.4 * s);
    cairo_set_font_size(c, sz); cairo_text_extents(c, o, &e);
    double ox = W / 2 - e.width / 2 - e.x_bearing, oy = CY + e.height / 2;
    cairo_move_to(c, ox, oy); cairo_text_path(c, o);
    cairo_set_source_rgb(c, 0, 0, 0); cairo_set_line_width(c, 18); cairo_stroke_preserve(c);
    int fl = ((int)(doneT * 6)) % 2; cairo_set_source_rgb(c, 1, fl ? 0.85 : 0.3, fl ? 0.2 : 0.5); cairo_fill(c);
  }
}

int main(int argc, char **argv) {
  int render = argc > 1 && !strcmp(argv[1], "render");
  int still = argc > 2 ? atoi(argv[2]) : -1; // render: only frame list via env? keep simple
  double dt = 1.0 / (FPS * SUB);
  b[0] = (Ball){CX + 6, CY - R + 60, 0, 0, 0, 0, 0}; nb = 1;
  cairo_surface_t *surf = NULL; cairo_t *c = NULL; FILE *ev = NULL;
  if (render) { makeSprites(); makeBG(); surf = cairo_image_surface_create(CAIRO_FORMAT_RGB24, W, H); c = cairo_create(surf); ev = fopen("events.txt", "w"); }
  int maxFrames = FPS * 70, doneFrame = -1, lastN = 1; double pulse = 0;
  for (int f = 0; f < maxFrames; f++) {
    splitsThisFrame = 0;
    for (int s = 0; s < SUB; s++) step(dt);
    stepParts(1.0 / FPS);
    if (nb > lastN) pulse = 1; else pulse *= 0.8; lastN = nb;
    if (nb >= CAP && doneFrame < 0) doneFrame = f;
    if (doneFrame >= 0 && f == doneFrame + 12 && !burst) {
      burst = 1;
      for (int i = 0; i < nb; i++) { double dx = b[i].x - CX, dy = b[i].y - CY, d = sqrt(dx*dx+dy*dy)+1e-6, s = 500 + rnd()*900;
        b[i].vx = dx/d*s; b[i].vy = dy/d*s - 500; }
      for (int k = 0; k < 400; k++) addParts(CX + (rnd()-0.5)*800, CY + (rnd()-0.5)*800, (int)(rnd()*NHUE), 3);
    }
    int done = doneFrame >= 0;
    if (!render) { if (f % FPS == 0) fprintf(stderr, "t=%2d n=%d\n", f / FPS, nb); }
    else {
      fprintf(ev, "%d %d %d\n", f, splitsThisFrame, nb);
      if (still < 0 || f == still || (still >= 0 && 0)) {
        drawFrame(c, f, pulse, done, done ? (f - doneFrame) / (double)FPS : 0);
        cairo_surface_flush(surf);
        if (still < 0) fwrite(cairo_image_surface_get_data(surf), 1, W * H * 4, stdout);
        else { char fn[64]; sprintf(fn, "still_%d.png", f); cairo_surface_write_to_png(surf, fn); }
      }
    }
    if (done && f - doneFrame >= 12 + 50) { if (!render) fprintf(stderr, "end frame %d\n", f); break; }
    if (still >= 0 && f >= still) break;
  }
  if (ev) fclose(ev);
  return 0;
}
