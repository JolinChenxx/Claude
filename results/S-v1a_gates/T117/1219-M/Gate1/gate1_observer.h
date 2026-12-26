#ifndef T117_GATE1_H
#define T117_GATE1_H
typedef struct { long double sum, correction; } GateSum;
static inline void gate_add(GateSum *a, long double term)
{
  const long double adjusted=term-a->correction;
  const long double next=a->sum+adjusted;
  a->correction=(next-a->sum)-adjusted;
  a->sum=next;
}
extern GateSum gate_hydro[5], gate_tc_rhs[2], gate_tc_accepted[2];
extern unsigned long gate_solid_tc_nonzero;
extern void gate_snapshot(const char *, const Data *, Grid *);
#endif
