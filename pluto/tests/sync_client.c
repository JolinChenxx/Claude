/* sync_client.c -- drives the real target server through lip_sync_io.c without PLUTO.
 * usage: sync_client port rows dt wall_heat feedback.bin table.out [wrong_row]
 * feedback.bin (f8): nc, rc[nc], then for n = 1..rows-1: t[3], v[SYNC_NV][nc]. table.out: D, R, fields of every row. */
#include <stdio.h>
#include <stdlib.h>
#include "lip_sync_io.h"

static int fail(int row, int code) { printf("row %d: %s\n", row, lip_sync_error(code)); return 10 + code; }

int main(int argc, char **argv)
{
  if (argc < 7) return 1;
  int rows = atoi(argv[2]), wrong = argc > 7 ? atoi(argv[7]) : -1, code;
  double pb, D, R, x;
  LipSrcTable s;
  FILE *in = fopen(argv[5], "rb"), *out = fopen(argv[6], "wb");
  if (!in || !out || fread(&x, 8, 1, in) != 1) return 1;
  int nc = (int)x;
  double *rc = malloc(8 * nc), *v = malloc(8 * SYNC_NV * nc), t[3];
  if (fread(rc, 8, nc, in) != (size_t)nc) return 1;
  if ((code = lip_sync_hello(atoi(argv[1]), rows, atof(argv[3]), atoi(argv[4]), &s, &pb, &D, &R))) return fail(0, code);
  for (int n = 0; n < rows; n++) {
    if (n > 0) {
      if (fread(t, 8, 3, in) != 3 || fread(v, 8, SYNC_NV * nc, in) != (size_t)(SYNC_NV * nc)) return 1;
      if ((code = lip_sync_send(SYNC_ROW, n == wrong ? n + 1 : n, nc, 1, t, rc, v, &s, &D, &R))) return fail(n, code);
      if (n == wrong) return 1;
    }
    fwrite(&D, 8, 1, out); fwrite(&R, 8, 1, out);
    for (int k = 0; k < s.nf; k++) fwrite(s.f[k] + (size_t)n * s.nr, 8, s.nr, out);
    if (n == rows / 2) { printf("half\n"); fflush(stdout); }
  }
  if ((code = lip_sync_send(SYNC_FINAL, rows - 1, nc, 1, t, rc, v, &s, &D, &R))) return fail(rows, code);
  fclose(out);
  printf("ok p_block %.17g\n", pb);
  return 0;
}
