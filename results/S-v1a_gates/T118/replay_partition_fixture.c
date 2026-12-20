/* Isolated H.1 ?4 replay clock and RPL2 tests. Uses production wire and share helpers. */
#include "lip_replay_wire.h"
#include <inttypes.h>
#include <stdlib.h>

typedef struct {
  LipReplayInterval steps[12];
  double amounts[12][2][3];
  uint32_t counts[12];
  size_t count;
} FixtureLane;

static void make_partition(FixtureLane *lane, const double *bounds, size_t count,
                           double stop, int decimal_clock, unsigned rank, int empty_last)
{
  lane->count = count;
  double left = 0.0;
  for (size_t i = 0; i < count; ++i) {
    const double dt = decimal_clock
      ? (i+1 < count ? 0.1 : stop-left) : bounds[i+1]-left;
    const double right = left+dt;
    lane->steps[i] = (LipReplayInterval){i,left,right,dt,dt*1.e-9};
    if (!rank && (count==1 || i!=1) && !(empty_last && i+1==count)) {
      lane->counts[i]=2;
      lane->amounts[i][0][0]=1.5+(double)i;
      lane->amounts[i][0][1]=3.0+(double)i;
      lane->amounts[i][0][2]=i%2 ? -2.0 : 2.0;
      lane->amounts[i][1][0]=2.25+(double)i;
      lane->amounts[i][1][1]=8.0+(double)i;
      lane->amounts[i][1][2]=0.0;
    }
    left=right;
  }
}

static int fixture_interval(void *context, LipReplayInterval step, uint32_t count)
{
  FixtureLane *lane=context;
  if (lane->count >= sizeof lane->steps/sizeof lane->steps[0] || count>2) return 0;
  lane->steps[lane->count]=step;
  lane->counts[lane->count++]=count;
  return 1;
}

static int fixture_packet(void *context, uint32_t ring, const double values[3])
{
  FixtureLane *lane=context;
  if (ring>=2 || !lane->count) return 0;
  memcpy(lane->amounts[lane->count-1][ring],values,3*sizeof *values);
  return 1;
}

static int wire_round_trip(const char *name, LipReplayHeader header,
                           const FixtureLane *original, FixtureLane *parsed)
{
  FILE *file=fopen(name,"w+b");
  if (!file) return 0;
  unsigned char header_bytes[60];
  lip_replay_header_bytes(header_bytes,header);
  int ok=fwrite(header_bytes,1,sizeof header_bytes,file)==sizeof header_bytes;
  for (size_t i=0; ok && i<original->count; ++i) {
    unsigned char record[44];
    lip_replay_interval_bytes(record,original->steps[i],original->counts[i]);
    ok=fwrite(record,1,sizeof record,file)==sizeof record;
    for (uint32_t j=0; ok && j<original->counts[i]; ++j) {
      unsigned char packet[28];
      lip_replay_packet_bytes(packet,j,original->amounts[i][j]);
      ok=fwrite(packet,1,sizeof packet,file)==sizeof packet;
    }
  }
  const LipReplayVisitor visitor={fixture_interval,fixture_packet,parsed};
  size_t records=0;
  ok=ok && fflush(file)==0 && fseek(file,0,SEEK_SET)==0 &&
     lip_replay_read_lane(file,header,0,1.e-9,visitor,&records) &&
     records==original->count;
  return fclose(file)==0 && ok;
}

static int consume(const FixtureLane *writer, const FixtureLane *reader,
                   unsigned rank, double stop)
{
  LipReplayCursor cursor={0,0.0};
  for (size_t j=0; j<reader->count; ++j) {
    const LipReplayInterval call=reader->steps[j];
    double receipt[2][3]={{0.0}};
    while (cursor.point < call.b) {
      const size_t q=cursor.record;
      if (q>=writer->count) return 0;
      double lo,hi;
      if (!lip_replay_intersection(&cursor,writer->steps[q],call,&lo,&hi)) return 0;
      printf("overlap,%u,%u,%u,%.17g,%.17g\n",rank,(unsigned)q,(unsigned)j,lo,hi);
      for (uint32_t ring=0; ring<writer->counts[q]; ++ring) {
        double share[3];
        if (!lip_replay_share(writer->steps[q],lo,hi,writer->amounts[q][ring],share)) return 0;
        for (size_t k=0;k<3;++k) receipt[ring][k]+=share[k];
        printf("share,%u,%u,%u,%u,%.17g,%.17g,%.17g,%.17g,%.17g\n",
               rank,(unsigned)q,(unsigned)j,(unsigned)ring,lo,hi,share[0],share[1],share[2]);
      }
    }
    if (!lip_replay_reader_end(cursor,writer->count,call.b,stop)) return 0;
    printf("call,%u,%u,%u,%.17g\n",rank,(unsigned)j,(unsigned)cursor.record,cursor.point);
    for (unsigned ring=2*rank;ring<2*rank+2;++ring) {
      const double *r=receipt[ring-2*rank];
      printf("receipt,%u,%u,%u,%.17g,%.17g,%.17g\n",rank,(unsigned)j,ring,r[0],r[1],r[2]);
    }
  }
  return 1;
}

int main(int argc, char **argv)
{
  static const double a[]={0,1,3,4,6,8}, b[]={0,.5,1,2,5,7,7.5,8};
  static const double whole[]={0,1};
  static const double tail[]={0,0x1.fffffffffffffp-1,1};
  if (argc!=4) return EXIT_FAILURE;
  const char w=argv[1][0], r=argv[2][0];
  const int empty=atoi(argv[3]);
  const double stop=w=='A' || w=='B' ? 8.0 : 1.0;
  for (unsigned rank=0; rank<2; ++rank) {
    FixtureLane original={0}, writer={0}, reader={0};
    make_partition(&original,w=='A'?a:w=='B'?b:w=='T'?tail:whole,
                   w=='A'?5:w=='B'?7:w=='D'?10:w=='T'?2:1,stop,w=='D',rank,empty);
    make_partition(&reader,r=='A'?a:r=='B'?b:r=='T'?tail:whole,
                   r=='A'?5:r=='B'?7:r=='D'?10:r=='T'?2:1,stop,r=='D',rank,empty);
    const LipReplayHeader header={{0.0,stop},rank,2,2,1,2*rank,2*rank+2,73};
    char name[64];
    snprintf(name,sizeof name,"lane_%c%c_%d_%u.bin",w,r,empty,rank);
    if (!wire_round_trip(name,header,&original,&writer) ||
        !consume(&writer,&reader,rank,stop)) return EXIT_FAILURE;
  }
  return ferror(stdout) ? EXIT_FAILURE : EXIT_SUCCESS;
}
