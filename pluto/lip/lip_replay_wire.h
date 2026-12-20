/* RPL2 wire codec. Field order and sizes are recorded in the T118 report. */
#ifndef LIP_REPLAY_WIRE_H
#define LIP_REPLAY_WIRE_H

#include "lip_replay_clock.h"
#include <stdio.h>
#include <string.h>

typedef struct {
  LipReplaySpan span;
  uint32_t rank, ranks, radial_ranks, axial_ranks, ring_first, ring_end;
  uint64_t fingerprint;
} LipReplayHeader;

static inline void lip_replay_put_le(unsigned char *dst, uint64_t bits, size_t size)
{
  for (size_t j = 0; j < size; ++j)
    dst[j] = (unsigned char)(bits >> (8*j));
}

static inline uint64_t lip_replay_get_le(const unsigned char *src, size_t size)
{
  uint64_t bits = 0;
  for (size_t j = 0; j < size; ++j)
    bits |= (uint64_t)src[j] << (8*j);
  return bits;
}

static inline void lip_replay_put_real(unsigned char *dst, double value)
{
  uint64_t bits;
  memcpy(&bits, &value, sizeof bits);
  lip_replay_put_le(dst, bits, 8);
}

static inline double lip_replay_get_real(const unsigned char *src)
{
  const uint64_t bits = lip_replay_get_le(src, 8);
  double value;
  memcpy(&value, &bits, sizeof value);
  return value;
}

static inline void lip_replay_header_bytes(unsigned char dst[60], LipReplayHeader h)
{
  memcpy(dst, "RPL2", 4);
  lip_replay_put_le(dst+4, 2, 4);
  memcpy(dst+8, "ns\0\0", 4);
  lip_replay_put_real(dst+12, h.span.start);
  lip_replay_put_real(dst+20, h.span.stop);
  const uint32_t fields[] = {
    h.rank, h.ranks, h.radial_ranks, h.axial_ranks, h.ring_first, h.ring_end
  };
  for (size_t i = 0; i < sizeof fields/sizeof fields[0]; ++i)
    lip_replay_put_le(dst+28+4*i, fields[i], 4);
  lip_replay_put_le(dst+52, h.fingerprint, 8);
}

static inline void lip_replay_interval_bytes(unsigned char dst[44],
                                              LipReplayInterval s, uint32_t count)
{
  lip_replay_put_le(dst, s.step, 8);
  lip_replay_put_real(dst+8, s.a);
  lip_replay_put_real(dst+16, s.b);
  lip_replay_put_real(dst+24, s.dt);
  lip_replay_put_real(dst+32, s.dt_si);
  lip_replay_put_le(dst+40, count, 4);
}

static inline void lip_replay_packet_bytes(unsigned char dst[28], uint32_t ring,
                                            const double packet[3])
{
  lip_replay_put_le(dst, ring, 4);
  for (size_t i = 0; i < 3; ++i)
    lip_replay_put_real(dst+4+8*i, packet[i]);
}

#endif
