/* RPL2 wire codec. Field order and sizes are recorded in the T118 report. */
#ifndef LIP_REPLAY_WIRE_H
#define LIP_REPLAY_WIRE_H

#include "lip_replay_clock.h"
#include <float.h>
#include <stdio.h>
#include <string.h>

_Static_assert(sizeof(double) == 8 && FLT_RADIX == 2 && DBL_MANT_DIG == 53 &&
               DBL_MAX_EXP == 1024, "RPL2 requires binary64");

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

/* Return 1 for a complete element, 0 for clean interval EOF and -1 for a
   short or invalid element. Only record boundaries can return clean EOF. */
static inline int lip_replay_read_header(FILE *file, LipReplayHeader *h)
{
  unsigned char bytes[60];
  if (fread(bytes,1,sizeof bytes,file) != sizeof bytes ||
      memcmp(bytes,"RPL2",4) || lip_replay_get_le(bytes+4,4) != 2 ||
      memcmp(bytes+8,"ns\0\0",4)) return -1;
  h->span.start = lip_replay_get_real(bytes+12);
  h->span.stop = lip_replay_get_real(bytes+20);
  h->rank = (uint32_t)lip_replay_get_le(bytes+28,4);
  h->ranks = (uint32_t)lip_replay_get_le(bytes+32,4);
  h->radial_ranks = (uint32_t)lip_replay_get_le(bytes+36,4);
  h->axial_ranks = (uint32_t)lip_replay_get_le(bytes+40,4);
  h->ring_first = (uint32_t)lip_replay_get_le(bytes+44,4);
  h->ring_end = (uint32_t)lip_replay_get_le(bytes+48,4);
  h->fingerprint = lip_replay_get_le(bytes+52,8);
  if (!isfinite(h->span.start) || !isfinite(h->span.stop) ||
      !(h->span.start < h->span.stop) || h->rank >= h->ranks ||
      h->radial_ranks != h->ranks || h->axial_ranks != 1 ||
      h->ring_first > h->ring_end) return -1;
  return 1;
}

static inline int lip_replay_read_interval(FILE *file, LipReplayInterval *s, uint32_t *packets)
{
  unsigned char bytes[44];
  const size_t count = fread(bytes,1,sizeof bytes,file);
  if (count != sizeof bytes)
    return count == 0 && feof(file) && !ferror(file) ? 0 : -1;
  s->step = lip_replay_get_le(bytes,8);
  s->a = lip_replay_get_real(bytes+8);
  s->b = lip_replay_get_real(bytes+16);
  s->dt = lip_replay_get_real(bytes+24);
  s->dt_si = lip_replay_get_real(bytes+32);
  *packets = (uint32_t)lip_replay_get_le(bytes+40,4);
  return 1;
}

static inline int lip_replay_read_packet(FILE *file, uint32_t *ring, double packet[3])
{
  unsigned char bytes[28];
  if (fread(bytes,1,sizeof bytes,file) != sizeof bytes) return -1;
  *ring = (uint32_t)lip_replay_get_le(bytes,4);
  for (size_t i = 0; i < 3; ++i)
    packet[i] = lip_replay_get_real(bytes+4+8*i);
  if (!isfinite(packet[0]) || packet[0] <= 0.0 ||
      !isfinite(packet[1]) || packet[1] < 0.0 ||
      !isfinite(packet[2])) return -1;
  return 1;
}

typedef struct {
  int (*interval)(void *context, LipReplayInterval step, uint32_t packets);
  int (*packet)(void *context, uint32_t ring, const double values[3]);
  void *context;
} LipReplayVisitor;

/* A resume prefix keeps the original header span and must end exactly at
   the checkpoint boundary. The visitor is optional for validation alone. */
static inline int lip_replay_read_prefix(FILE *file, LipReplayHeader expected,
                                        uint64_t first_step, double time_unit,
                                        double checkpoint_boundary,
                                        LipReplayVisitor visitor, size_t *records)
{
  if (!(isfinite(expected.span.start) && isfinite(expected.span.stop) &&
        expected.span.start < expected.span.stop &&
        expected.span.start <= checkpoint_boundary &&
        checkpoint_boundary <= expected.span.stop &&
        expected.ring_first <= expected.ring_end)) return 0;
  LipReplayHeader stored;
  unsigned char actual_bytes[60], expected_bytes[60];
  if (lip_replay_read_header(file,&stored) != 1) return 0;
  lip_replay_header_bytes(actual_bytes,stored);
  lip_replay_header_bytes(expected_bytes,expected);
  if (memcmp(actual_bytes,expected_bytes,sizeof actual_bytes)) return 0;
  double boundary = expected.span.start;
  uint64_t next = first_step;
  size_t count = 0;
  for (;;) {
    LipReplayInterval step;
    uint32_t packets;
    const int read = lip_replay_read_interval(file,&step,&packets);
    if (!read) break;
    if (read < 0 || next == UINT64_MAX || count == SIZE_MAX ||
        !lip_replay_interval_valid(expected.span,step,next,boundary,time_unit) ||
        step.b > checkpoint_boundary ||
        packets > expected.ring_end - expected.ring_first) return 0;
    if (visitor.interval && !visitor.interval(visitor.context,step,packets)) return 0;
    uint32_t previous = 0;
    for (uint32_t index = 0; index < packets; ++index) {
      uint32_t ring;
      double values[3];
      if (lip_replay_read_packet(file,&ring,values) != 1 ||
          ring < expected.ring_first || ring >= expected.ring_end ||
          (index && ring <= previous) ||
          (visitor.packet && !visitor.packet(visitor.context,ring,values))) return 0;
      previous = ring;
    }
    boundary = step.b;
    ++next;
    ++count;
  }
  if (boundary != checkpoint_boundary) return 0;
  *records = count;
  return 1;
}

static inline int lip_replay_read_lane(FILE *file, LipReplayHeader expected,
                                      uint64_t first_step, double time_unit,
                                      LipReplayVisitor visitor, size_t *records)
{
  return lip_replay_read_prefix(file,expected,first_step,time_unit,
                                expected.span.stop,visitor,records);
}

#endif
