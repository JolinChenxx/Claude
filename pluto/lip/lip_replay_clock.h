/* Amendment H.1 replay coordinates. All endpoints are binary64 ns. */
#ifndef LIP_REPLAY_CLOCK_H
#define LIP_REPLAY_CLOCK_H

#include <math.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
  double start, stop;
} LipReplaySpan;

typedef struct {
  uint64_t step;
  double a, b, dt, dt_si;
} LipReplayInterval;

typedef struct {
  size_t record;
  double point;
} LipReplayCursor;

static inline int lip_replay_interval_valid(LipReplaySpan span,
                                             LipReplayInterval step,
                                             uint64_t next_step, double previous_end,
                                             double time_unit)
{
  return isfinite(span.start) && isfinite(span.stop) && span.start < span.stop &&
         isfinite(step.a) && isfinite(step.b) && isfinite(step.dt) &&
         isfinite(step.dt_si) && step.dt > 0.0 && step.dt_si > 0.0 &&
         step.step == next_step && step.a == previous_end &&
         span.start <= step.a && step.a < step.b && step.b <= span.stop &&
         step.b == step.a + step.dt && step.dt_si == step.dt * time_unit;
}

/* Advance a staged cursor over one writer/reader intersection. */
static inline int lip_replay_intersection(LipReplayCursor *cursor,
                                          LipReplayInterval writer,
                                          LipReplayInterval reader,
                                          double *lo, double *hi)
{
  if (!(writer.a <= cursor->point && cursor->point < writer.b &&
        cursor->point < reader.b)) return 0;
  *lo = fmax(reader.a, writer.a);
  *hi = fmin(reader.b, writer.b);
  if (!(*lo == cursor->point && *hi > *lo)) return 0;
  cursor->point = *hi;
  if (*hi == writer.b) ++cursor->record;
  return 1;
}

static inline int lip_replay_share(LipReplayInterval writer, double lo, double hi,
                                   const double packet[3], double share[3])
{
  if (!(writer.a <= lo && lo < hi && hi <= writer.b) ||
      !(isfinite(packet[0]) && packet[0] > 0.0 &&
        isfinite(packet[1]) && packet[1] >= 0.0 && isfinite(packet[2]))) return 0;
  if (lo == writer.a && hi == writer.b) {
    for (size_t q = 0; q < 3; ++q) share[q] = packet[q];
    return 1;
  }
  const double overlap = hi - lo, width = writer.b - writer.a;
  const double weight = overlap / width;
  if (!(isfinite(weight) && weight > 0.0 && weight <= 1.0)) return 0;
  for (size_t q = 0; q < 3; ++q) {
    share[q] = packet[q] * weight;
    if (!isfinite(share[q])) return 0;
  }
  return share[0] > 0.0;
}

static inline int lip_replay_reader_end(LipReplayCursor cursor, size_t records,
                                        double reader_end, double stop)
{
  return cursor.point == reader_end && cursor.record <= records &&
         ((reader_end == stop) == (cursor.record == records));
}

#endif
