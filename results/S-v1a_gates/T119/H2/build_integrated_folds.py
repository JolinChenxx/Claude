from pathlib import Path
import json
import shutil
import difflib
from fixture_build_helpers import tools, gcc, compile, digest

hook = r"""
static void h2_observe(const char *site, const double *sums, int lanes)
{
  if (prank != 0 || !getenv("LIP_H2_AUDIT")) return;
  static FILE *trace;
  const char *names[] = {"PE-m_gas", "drop_W", "par_W", "par_ev"};
  int32_t id = 0;
  while (id < 4 && strcmp(site, names[id])) ++id;
  if (!trace) trace = fopen("h2_terms.bin", "wb");
  int64_t step = g_stepNumber;
  int32_t header[] = {g_intStage, id, h2.total, h2.width, lanes};
  size_t slots = (size_t)h2.total * h2.width;
  if (!trace || id == 4 || fwrite(&step, 8, 1, trace) != 1 ||
      fwrite(header, 4, 5, trace) != 5 ||
      fwrite(h2.all, H2_SLOT, slots, trace) != slots ||
      fwrite(sums, 8, lanes, trace) != (size_t)lanes ||
      fflush(trace)) {
    fprintf(stderr, "H.2 observation write failed at %s step %ld\n", site, g_stepNumber);
    QUIT_PLUTO(1);
  }
}
"""
manifest = json.loads((tools / "build.json").read_text())
for layout in ("serial", "mpi"):
    base = tools / f"combined_{layout}"
    dest = tools / f"combined_fold_obs_{layout}"
    assert digest(base / "pluto.exe") == manifest["builds"]["combined"][layout]["sha256"]
    shutil.copytree(base, dest, copy_function=shutil.copy2)
    header = dest / "lip_h2_sum.h"
    original = header.read_text()
    start = "static void h2_fold(const char *site, double *sums, int lanes)"
    tail = "  h2_stop(site,h2.bad);\n}\n#endif"
    assert original.count(start) == original.count(tail) == 1
    updated = original.replace(start, hook + start).replace(
        tail, "  h2_stop(site,h2.bad);\n  h2_observe(site,sums,lanes);\n}\n#endif")
    header.write_text(updated)
    (dest / "lip_glue.c").touch()
    patch = dest / "fold_observer.diff"
    patch.write_text("".join(difflib.unified_diff(original.splitlines(True), updated.splitlines(True),
                                                 "combined/lip_h2_sum.h", "fixture/lip_h2_sum.h")))
    record = compile([gcc / "mingw32-make.exe", "-j", "1"], dest, "fold_observer")
    record.update(diff_sha256=digest(patch), parent=manifest["builds"]["combined"][layout]["sha256"])
    (dest / "build.json").write_text(json.dumps(record, indent=2))
    print(json.dumps(record), flush=True)
