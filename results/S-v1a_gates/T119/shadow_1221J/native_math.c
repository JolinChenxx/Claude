#include <fenv.h>
#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    unsigned short cw;
    unsigned mxcsr;
    __asm__ volatile ("fnstcw %0" : "=m"(cw));
    __asm__ volatile ("stmxcsr %0" : "=m"(mxcsr));
    printf("%04x %08x %d\n", cw, mxcsr, fegetround());
    fflush(stdout);
    if (cw != 0x037f || (mxcsr & 0xe040) || fegetround() != FE_TONEAREST)
        return 1;
    char op;
    uint64_t left, right;
    while (scanf(" %c %" SCNx64 " %" SCNx64, &op, &left, &right) == 3) {
        double x, y, result;
        memcpy(&x, &left, sizeof x);
        memcpy(&y, &right, sizeof y);
        switch (op) {
        case 'e': result = exp(x); break;
        case 'c': result = erfc(x); break;
        case 's': result = sqrt(x); break;
        case 'l': result = log10(x); break;
        case 'p': result = pow(x, y); break;
        default: return 2;
        }
        memcpy(&left, &result, sizeof left);
        printf("%016" PRIx64 "\n", left);
        fflush(stdout);
    }
    return ferror(stdin) ? 3 : 0;
}
