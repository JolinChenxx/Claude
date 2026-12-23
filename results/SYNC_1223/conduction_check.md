# Conduction return-ABI check

Checked 2026-12-23 against `D:\sim_tools\pluto_lip\build_v1x9\mpi` and frozen source `91561f303b63a2399aac9665ebacfe71a0d03278`.

## Compile path and declaration visibility

The retained original v1x9 directory has `parabolic_update.o` and `pluto.exe`, but no compile/build log. Its `makefile` selects `Windows.mpi8.gcc.defs`; `local_make` overrides the link flags to `-lm D:/sim_tools/pluto_ref/msmpi/lib/libmsmpi.a`. The config records:

```text
gcc -c -O3 -std=c11 -Wno-implicit-function-declaration -DMSMPI_NO_SAL -include windows_compat.h -ID:/sim_tools/pluto_ref/msmpi/include -ID:/sim_tools/pluto_ref/msmpi/include/x64 [PLUTO parallel/include flags] -I. -I[PLUTO]/Src [HD/EOS flags] parabolic_update.c
```

A fresh compile trace from the isolated 91561 scratch directory records the expanded command with `-I.../Src/Parallel -DPARALLEL -I.../Src/HD -I.../Src/EOS/PVTE`. Compiler found in the current toolchain is MSYS2 GCC 16.2.0. Original-build compiler identity and warnings are unchecked because its build log is absent. The configured `-Wno-implicit-function-declaration` suppresses the diagnostic at issue.

The frozen `parabolic_update.c` includes only `pluto.h`. `pluto.h` includes `definitions.h`, and the build adds `windows_compat.h` with `-include`. Neither declares `lip_T_from_prim`. Its declaration is in project header `pluto/lip/lip_glue.h`, which this translation unit does not include. The retained original build copy of `parabolic_update.c` has the same include and call.

## Existing object disassembly

`D:\sim_tools\pluto_lip\build_v1x9\mpi\parabolic_update.o`, in `ParabolicRHS`:

```text
     96d: 4a 8b 04 38           mov    (%rax,%r15,1),%rax
     971: 48 8b 04 38           mov    (%rax,%rdi,1),%rax
     975: f2 0f 10 04 30        movsd  (%rax,%rsi,1),%xmm0
     97a: 49 8b 45 40           mov    0x40(%r13),%rax
     97e: 48 83 c6 08           add    $0x8,%rsi
     982: f2 0f 11 84 24 a0 00  movsd  %xmm0,0xa0(%rsp)
     989: 00 00
     98b: 4a 8b 04 38           mov    (%rax,%r15,1),%rax
     98f: 48 03 2c 38           add    (%rax,%rdi,1),%rbp
     993: e8 00 00 00 00        call   998 <ParabolicRHS+0x278>
          994: IMAGE_REL_AMD64_REL32 lip_T_from_prim
     998: 66 0f ef c0           pxor   %xmm0,%xmm0
     99c: f2 0f 2a c0           cvtsi2sd %eax,%xmm0
     9a0: 8b 03                 mov    (%rbx),%eax
     9a2: 44 39 f0              cmp    %r14d,%eax
     9a5: f2 0f 11 45 00        movsd  %xmm0,0x0(%rbp)
     9aa: 0f 8f 10 ff ff ff     jg     8c0 <ParabolicRHS+0x1a0>
```

This is an integer-return call site. The callee `lip_T_from_prim` computes its temperature into a local `double T`, calls `lip_eos_T_from_p(..., &T)`, then returns `T` as a `double` in `xmm0`. It does not set an integer return in `eax` after that call. `lip_eos_T_from_p` returns the inversion status from `invert_T`: 0 for an interior inversion, 1 for the table floor, 2 for the table ceiling, and 3 for invalid/non-positive input. Therefore the caller stores the stale integer status in `d->Tc`, converted to double. For interior cells this is 0 K, so this is a conduction-disabled/corrupted temperature field, not an arbitrary pointer fragment. Boundary/failure statuses can become 1–3 K.

The requested 15-line caller excerpt is above. The callee disassembly confirms `lip_T_from_prim` loads local `T` into `xmm0` before return, while the status remains in `eax` from `lip_eos_T_from_p`.

## Scope status

The source-level defect and existing v1x9 object behavior are confirmed. I have not modified an archived build/run or launched any production run. OLD/FIX scratch builds, paper-executable inventory, diagnostic temperature min/max, and restart budget comparison remain pending.

## Callee return detail

The normal `lip_T_from_prim` path calls `lip_eos_T_from_p`, then loads its local `double T` into `xmm0` and returns. It does not overwrite `eax` after the table-inversion call. `lip_eos_T_from_p` returns `invert_T`'s status. For ordinary in-range EOS inversions that status is 0, so the old call site stores `0.0` in `d->Tc`. Floor, ceiling and invalid-input statuses yield 1, 2 and 3 K respectively. The effect is a near-uniform zero-temperature conduction field over interior table cells, with small status values at exceptional cells.
