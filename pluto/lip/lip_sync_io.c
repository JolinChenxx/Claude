/* lip_sync_io.c -- see lip_sync_io.h. Kept apart from pluto.h, whose macros clash with the socket headers. */
#ifdef _WIN32
#include <winsock2.h>
#include <windows.h>
typedef SOCKET sock_t;
#define SEND_FLAGS 0
#else
#ifndef _DEFAULT_SOURCE
#define _DEFAULT_SOURCE
#endif
#include <arpa/inet.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>
typedef int sock_t;
#define INVALID_SOCKET (-1)
#define SEND_FLAGS MSG_NOSIGNAL
#endif
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "lip_sync_io.h"

#define SYNC_TIMEOUT_S 600
static sock_t sock = INVALID_SOCKET;
enum { SYNC_OK, SYNC_CONNECT, SYNC_LINK, SYNC_MAGIC, SYNC_STATUS, SYNC_INDEX, SYNC_VALUE, SYNC_INPUT, SYNC_TABLE, SYNC_FILE };

const char *lip_sync_error(int code)
{
  static const char *text[] = {"ok", "cannot connect to the target server", "connection lost or timed out", "bad reply header",
    "the target server reported an error (see its output)", "row index or table shape mismatch", "non-finite value in a reply",
    "non-finite or negative feedback", "EOS tables of the two sides differ", "cannot read or write an E1 record file"};
  return code >= 0 && code <= SYNC_FILE ? text[code] : "unknown error";
}

static int put(const void *data, size_t n)
{
  const char *p = data;
  while (n > 0) {
    int k = (int)send(sock, p, n > 1 << 20 ? 1 << 20 : (int)n, SEND_FLAGS);
    if (k <= 0) return SYNC_LINK;
    p += k; n -= (size_t)k;
  }
  return SYNC_OK;
}

static int get(void *data, size_t n)
{
  char *p = data;
  while (n > 0) {
    int k = (int)recv(sock, p, n > 1 << 20 ? 1 << 20 : (int)n, 0);
    if (k <= 0) return SYNC_LINK;
    p += k; n -= (size_t)k;
  }
  return SYNC_OK;
}

static int finite_all(const double *v, size_t n)
{
  for (size_t k = 0; k < n; k++) if (!isfinite(v[k])) return 0;
  return 1;
}

void lip_sync_alloc(LipSrcTable *s, int nt, int nr, int nf)
{
  s->nt = nt; s->nr = nr; s->nf = nf;
  s->t = malloc(sizeof(double) * nt); s->r = malloc(sizeof(double) * nr);
  for (int k = 0; k < nf; k++) {
    s->f[k] = malloc(sizeof(double) * nt * nr);
    for (long m = 0; m < (long)nt * nr; m++) s->f[k][m] = NAN;
  }
}

static int read_head(int32_t h[4])
{
  char magic[8];
  int rc = get(magic, 8);
  if (rc) return rc;
  if (memcmp(magic, "LIPSYNC1", 8)) return SYNC_MAGIC;
  if ((rc = get(h, 16))) return rc;
  return h[0] ? SYNC_STATUS : SYNC_OK;
}

static int read_row(int n, LipSrcTable *s, double *D, double *R)
{
  double geo[2], row[s->nr];
  int rc = get(geo, sizeof geo);
  if (rc) return rc;
  if (!finite_all(geo, 2)) return SYNC_VALUE;
  for (int k = 0; k < s->nf; k++) {
    if ((rc = get(row, sizeof row))) return rc;
    if (!finite_all(row, s->nr)) return SYNC_VALUE;
    memcpy(s->f[k] + (size_t)n * s->nr, row, sizeof row);
  }
  *D = geo[0]; *R = geo[1];
  return SYNC_OK;
}

static int open_link(int port)
{
  struct sockaddr_in addr;
  int one = 1;
#ifdef _WIN32
  WSADATA wsa;
  DWORD wait = SYNC_TIMEOUT_S * 1000;
  if (WSAStartup(MAKEWORD(2, 2), &wsa)) return SYNC_CONNECT;
#else
  struct timeval wait = {SYNC_TIMEOUT_S, 0};
#endif
  sock = socket(AF_INET, SOCK_STREAM, 0);
  if (sock == INVALID_SOCKET) return SYNC_CONNECT;
  memset(&addr, 0, sizeof addr);
  addr.sin_family = AF_INET; addr.sin_port = htons((unsigned short)port); addr.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
  if (connect(sock, (struct sockaddr *)&addr, sizeof addr)) return SYNC_CONNECT;
  setsockopt(sock, IPPROTO_TCP, TCP_NODELAY, (const char *)&one, sizeof one);
  setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, (const char *)&wait, sizeof wait);
  setsockopt(sock, SOL_SOCKET, SO_SNDTIMEO, (const char *)&wait, sizeof wait);
  return SYNC_OK;
}

int lip_sync_hello(int port, int rows, double dt, int flags, LipSrcTable *s, double *p_block, double *D, double *R)
{
  int32_t m[3] = {SYNC_HELLO, rows, flags}, h[4];
  int rc = open_link(port);
  if (rc) return rc;
  if ((rc = put("LIPSYNC1", 8)) || (rc = put(m, sizeof m)) || (rc = put(&dt, 8)) || (rc = read_head(h))) return rc;
  if (h[1] != rows || h[2] < 2 || h[3] < 1 || h[3] > 16) return SYNC_INDEX;
  if ((rc = get(p_block, 8))) return rc;
  memset(s, 0, sizeof *s);
  lip_sync_alloc(s, rows, h[2], h[3]);
  if ((rc = get(s->t, sizeof(double) * s->nt)) || (rc = get(s->r, sizeof(double) * s->nr))) return rc;
  for (int k = 0; k < s->nf; k++) { if ((rc = get(s->name[k], 16))) return rc; s->name[k][16] = '\0'; }
  if (!finite_all(s->t, s->nt) || !finite_all(s->r, s->nr)) return SYNC_VALUE;
  return read_row(0, s, D, R);
}

int lip_sync_send(int type, int n, int nc, int steps, int held, const double t[3], const double *rc_, const double *v,
                  LipSrcTable *s, double *D, double *R)
{
  int32_t m[5] = {type, n, nc, steps, held}, h[4];
  int rc;
  if (n < 1 || n >= s->nt) return SYNC_INDEX;
  if (!finite_all(t, 3) || !finite_all(rc_, nc) || !finite_all(v, (size_t)SYNC_NV * nc)) return SYNC_INPUT;
  for (int k = 0; k < nc; k++) if (v[SYNC_TRANS * nc + k] < 0.0 || v[SYNC_PWALL * nc + k] < 0.0) return SYNC_INPUT;
  if ((rc = put("LIPSYNC1", 8)) || (rc = put(m, sizeof m)) || (rc = put(t, 24)) || (rc = put(rc_, sizeof(double) * nc)) ||
      (rc = put(v, sizeof(double) * SYNC_NV * nc)) || (rc = read_head(h))) return rc;
  if (h[1] != n || h[2] != s->nr || h[3] != s->nf) return SYNC_INDEX;
  return type == SYNC_FINAL ? SYNC_OK : read_row(n, s, D, R);
}

/* ------------------------------------------------------------- E1 */
static FILE *sent, *served;   /* records; served is the source of the replies in a replay */
static int replaying;

static int e1_put(const void *data, size_t n)
{
  if (fwrite(data, 1, n, sent) != n) return SYNC_FILE;
  return replaying ? SYNC_OK : put(data, n);
}

static int e1_get(void *data, size_t n)
{
  int rc;
  if (replaying) return fread(data, 1, n, served) == n ? SYNC_OK : SYNC_LINK;
  if ((rc = get(data, n))) return rc;
  return fwrite(data, 1, n, served) == n ? SYNC_OK : SYNC_FILE;
}

static int e1_head(int type, int n, int count)
{
  int32_t m[4] = {type, n, count, E1_VERSION};
  int rc = e1_put("LIPSYNE1", 8);
  return rc ? rc : e1_put(m, sizeof m);
}

static int e1_reply(int n, int32_t h[4])
{
  char magic[8];
  int rc = fflush(sent) ? SYNC_FILE : e1_get(magic, 8);
  if (rc) return rc;
  if (memcmp(magic, "LIPSYNE1", 8)) return SYNC_MAGIC;
  if ((rc = e1_get(h, 16))) return rc;
  return h[0] ? SYNC_STATUS : h[1] != n ? SYNC_INDEX : SYNC_OK;
}

#define ROT(x, n) (((x) >> (n)) | ((x) << (32 - (n))))
static void sha_block(uint32_t h[8], const unsigned char *p)
{
  static const uint32_t K[64] = {
    0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,
    0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
    0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,
    0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,
    0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
  uint32_t w[64], v[8];
  for (int i = 0; i < 16; i++) w[i] = (uint32_t)p[4*i] << 24 | (uint32_t)p[4*i+1] << 16 | (uint32_t)p[4*i+2] << 8 | p[4*i+3];
  for (int i = 16; i < 64; i++)
    w[i] = w[i-16] + w[i-7] + (ROT(w[i-15], 7) ^ ROT(w[i-15], 18) ^ w[i-15] >> 3) + (ROT(w[i-2], 17) ^ ROT(w[i-2], 19) ^ w[i-2] >> 10);
  memcpy(v, h, sizeof v);
  for (int i = 0; i < 64; i++) {
    uint32_t a = v[7] + (ROT(v[4], 6) ^ ROT(v[4], 11) ^ ROT(v[4], 25)) + ((v[4] & v[5]) ^ (~v[4] & v[6])) + K[i] + w[i];
    uint32_t b = (ROT(v[0], 2) ^ ROT(v[0], 13) ^ ROT(v[0], 22)) + ((v[0] & v[1]) ^ (v[0] & v[2]) ^ (v[1] & v[2]));
    memmove(v + 1, v, 7 * sizeof *v);
    v[4] += a; v[0] = a + b;
  }
  for (int i = 0; i < 8; i++) h[i] += v[i];
}

static int file_sha256(const char *path, unsigned char out[32])
{
  uint32_t h[8] = {0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
  unsigned char b[128];
  uint64_t bits = 0;
  size_t n;
  FILE *fp = fopen(path, "rb");
  if (!fp) return SYNC_FILE;
  while ((n = fread(b, 1, 64, fp)) == 64) { sha_block(h, b); bits += 512; }
  if (ferror(fp)) { fclose(fp); return SYNC_FILE; }
  fclose(fp);
  bits += 8 * n;
  size_t end = n < 56 ? 64 : 128;
  b[n] = 0x80;
  memset(b + n + 1, 0, end - n - 1);
  for (int i = 0; i < 8; i++) b[end - 1 - i] = (unsigned char)(bits >> 8 * i);
  for (size_t k = 0; k < end; k += 64) sha_block(h, b + k);
  for (int i = 0; i < 32; i++) out[i] = (unsigned char)(h[i / 4] >> (24 - 8 * (i % 4)));
  return SYNC_OK;
}

int lip_e1_hello(int port, int replay, int intervals, double dt, const LipSat *sat, int *nr, double **r, double *s, double *p_b)
{
  const double c[5] = {dt, sat->p0, sat->Lv, sat->Tb, sat->R};
  unsigned char sha[64], theirs[32];
  double head[2];
  int32_t h[4];
  int rc;
  if ((rc = file_sha256("lip_tables/eos.bin", sha)) || (rc = file_sha256("lip_tables/opt.bin", sha + 32))) return rc;
  replaying = replay;
  sent = fopen("e1_receipts.bin", "wb");
  served = replay ? fopen("lip_tables/e1_served.bin", "rb") : fopen("e1_served.bin", "wb");
  if (!sent || !served) return SYNC_FILE;
  if (!replay && (rc = open_link(port))) return rc;
  if ((rc = e1_head(SYNC_HELLO, intervals, 0)) || (rc = e1_put(c, sizeof c)) || (rc = e1_put(sha, 64)) || (rc = e1_reply(intervals, h))) return rc;
  if (h[2] < 2 || h[2] > 4096 || h[3] != E1_NF) return SYNC_INDEX;
  *nr = h[2];
  *r = malloc(sizeof(double) * *nr);
  if ((rc = e1_get(head, sizeof head)) || (rc = e1_get(*r, sizeof(double) * *nr)) || (rc = e1_get(theirs, 32))) return rc;
  if (!finite_all(head, 2) || !finite_all(*r, *nr)) return SYNC_VALUE;
  if (memcmp(sha, theirs, 32)) return SYNC_TABLE;
  *s = head[0]; *p_b = head[1];
  return SYNC_OK;
}

int lip_e1_settle(int n, int last, int nr, const LipE1Span *span, const double *receipt, const double *open, double *packet,
                  double *D, double *R)
{
  const int64_t id[3] = {span->first, span->count, span->steps};
  const double t[3] = {span->from, span->to, span->covered};
  double geo[2];
  int32_t h[4];
  int rc;
  if (!finite_all(t, 3) || !finite_all(receipt, (size_t)E1_NQ * nr) || !finite_all(open, nr)) return SYNC_INPUT;
  if ((rc = e1_head(SYNC_ROW, n, nr)) || (rc = e1_put(id, sizeof id)) || (rc = e1_put(t, sizeof t)) ||
      (rc = e1_put(receipt, sizeof(double) * E1_NQ * nr)) || (rc = e1_put(open, sizeof(double) * nr)) || (rc = e1_reply(n + 1, h))) return rc;
  if (h[2] != nr || h[3] != (last ? 0 : E1_NF)) return SYNC_INDEX;
  if ((rc = e1_get(geo, sizeof geo))) return rc;
  if (!last && (rc = e1_get(packet, sizeof(double) * E1_NF * nr))) return rc;
  if (!finite_all(geo, 2) || (!last && !finite_all(packet, (size_t)E1_NF * nr))) return SYNC_VALUE;
  *D = geo[0]; *R = geo[1];
  return SYNC_OK;
}

int lip_e1_terminal(int n, double t, int count, const double *totals)
{
  int32_t h[4];
  int rc;
  if (!isfinite(t) || !finite_all(totals, count)) return SYNC_INPUT;
  if ((rc = e1_head(SYNC_FINAL, n, count)) || (rc = e1_put(&t, 8)) || (rc = e1_put(totals, sizeof(double) * count)) ||
      (rc = e1_reply(n, h))) return rc;
  return fclose(sent) || fclose(served) ? SYNC_FILE : SYNC_OK;
}

void lip_e1_send_failure(void)
{
  if (sent && !replaying && sock != INVALID_SOCKET) (void)e1_head(3, 0, 0);
}
