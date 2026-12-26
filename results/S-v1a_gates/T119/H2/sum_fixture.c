#include <fenv.h>
#include <inttypes.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef PARALLEL
#include <mpi.h>
#endif

#define IDIR 0
#define JDIR 1
#define IBEG 3
typedef struct { int beg[2], gbeg[2], gend[2], np_int[2], nproc[2]; } Grid;
static long g_stepNumber;
static int prank;
static void lip_g_summary(void) {}
static void quit(int code)
{
#ifdef PARALLEL
    MPI_Abort(MPI_COMM_WORLD,code);
#endif
    exit(code);
}
#define QUIT_PLUTO quit
#include "lip_h2_sum.h"

static uint64_t word(double value)
{
    uint64_t result;
    memcpy(&result,&value,sizeof result);
    return result;
}

int main(int argc, char **argv)
{
    int size=1;
#ifdef PARALLEL
    MPI_Init(&argc,&argv);
    MPI_Comm_rank(MPI_COMM_WORLD,&prank);
    MPI_Comm_size(MPI_COMM_WORLD,&size);
#endif
    if (argc!=2 || fegetround()!=FE_TONEAREST) quit(2);
    int mode=atoi(argv[1]);
    int pos=mode==1 ? size-1-prank : prank;
    int lo=size==2 && mode>=2 && mode<=4 ? (pos ? 11+mode : 0) : 188*pos/size;
    int hi=size==2 && mode>=2 && mode<=4 ? (pos ? 188 : 11+mode) : 188*(pos+1)/size;
    if (mode==5 && prank==0) --hi;
    if (mode==6 && prank==0) ++hi;
    if (mode==7 && prank==0) --lo;
    Grid grid={ {3+lo,3}, {3,3}, {190,8}, {hi-lo,6}, {size,1} };
    h2_plan(&grid);
    int metadata=(mode==10 ? prank : 42);
    h2_agree("fixture-metadata", &metadata, sizeof metadata);
    const uint64_t input[]={UINT64_C(0x3e22d7fdcf5d3390),UINT64_C(0x3e355bb97a58340c),
                            UINT64_C(0x3e362c11d5cc7e7f),UINT64_C(0x3e25f951a543dbdc)};
    double totals[5];
    h2_begin("fixture-lanes",5);
    for (int i=lo;i<hi;++i) {
        int local=i-lo+IBEG;
        if (i>=12 && i<=15) {
            double term;
            memcpy(&term,&input[i-12],sizeof term);
            h2_put("fixture-lanes",local,0,term);
        }
        h2_put("fixture-lanes",local,1,0.0);
        if (i==85) h2_put("fixture-lanes",local,2,0x1p-600);
        h2_put("fixture-lanes",local,4,(i%3==0) ? 0x1p+59 : (i%3==1 ? -0x1p+59 : 1.0));
    }
    if (mode==8) h2_put("fixture-lanes",IBEG,1,0.);
    if (mode==9) h2_put("fixture-lanes",IBEG,3,INFINITY);
    h2_fold("fixture-lanes",totals,5);
    h2_begin("fixture-IJ",3);
    for (int i=lo;i<hi;++i) {
        int local=i-lo+IBEG;
        h2_put("fixture-IJ",local,0,0x1p+59);
        h2_put("fixture-IJ",local,1,-0x1p+59);
        h2_put("fixture-IJ",local,2,1.);
    }
    double multi;
    h2_fold("fixture-IJ",&multi,1);
    if (prank==0) {
        for (int k=0;k<5;++k) printf("%016" PRIx64 " ",word(totals[k]));
        printf("%016" PRIx64 "\n",word(multi));
    }
#ifdef PARALLEL
    MPI_Finalize();
#endif
    return 0;
}
