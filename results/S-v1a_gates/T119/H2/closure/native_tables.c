#include <math.h>
#include "lip_tables.h"

static LipEOS eos;
static LipTable opt;
static int kappa;

int open_tables(const char *eos_path, const char *opt_path)
{
    if (lip_eos_init(&eos, eos_path) || lip_table_read(opt_path, &opt)) return 1;
    kappa = lip_table_field(&opt, "kappa");
    return kappa < 0;
}

double native_e(double r, double t, double y) { return lip_eos_e(&eos, r, t, y); }
double native_p(double r, double t, double y) { return lip_eos_p(&eos, r, t, y); }
double native_t(double r, double p, double y)
{
    double t;
    lip_eos_T_from_p(&eos, r, p, y, &t);
    return t;
}
double native_k(double lr, double lt, double y) { return lip_interp(&opt, kappa, lr, lt, y, 1); }
double native_cbrt(double x) { return cbrt(x); }
double native_sqrt(double x) { return sqrt(x); }
double native_log10(double x) { return log10(x); }
double native_pow(double x, double y) { return pow(x,y); }
double native_exp(double x) { return exp(x); }

unsigned native_control_word(void)
{
    unsigned short cw;
    __asm__ volatile ("fnstcw %0" : "=m"(cw));
    return cw;
}
void native_set_control_word(unsigned short cw)
{
    __asm__ volatile ("fldcw %0" : : "m"(cw));
}
