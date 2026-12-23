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
#include <stdlib.h>
#include <string.h>
#include "lip_sync_io.h"

#define SYNC_TIMEOUT_S 600
static sock_t sock = INVALID_SOCKET;
enum { SYNC_OK, SYNC_CONNECT, SYNC_LINK, SYNC_MAGIC, SYNC_STATUS, SYNC_INDEX, SYNC_VALUE, SYNC_INPUT };

const char *lip_sync_error(int code)
{
  static const char *text[] = {"ok", "cannot connect to the target server", "connection lost or timed out", "bad reply header",
    "the target server reported an error (see its output)", "row index or table shape mismatch", "non-finite value in a reply",
    "non-finite or negative feedback"};
  return code >= 0 && code <= SYNC_INPUT ? text[code] : "unknown error";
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

int lip_sync_hello(int port, int rows, double dt, int flags, LipSrcTable *s, double *p_block, double *D, double *R)
{
  struct sockaddr_in addr;
  int32_t m[3] = {SYNC_HELLO, rows, flags}, h[4];
  int one = 1, rc;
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
