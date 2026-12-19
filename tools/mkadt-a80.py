#!/usr/bin/env python3
"""Build the minimal Apple Device Tree for the Galaxy A80 (SM-A805F, r1q).

Same SM7150 peripherals as sweet (GIC, architected timer, UFS, framebuffer,
geni SE7), but the A80's live FDT describes 8 GiB of RAM as two adjacent
entries covering 0x80000000..0x27ba00000, with Samsung carve-outs below 4 GiB
and sec_debug_rdx_bootdev at 0x100000000..0x105900000.  XNU gets the
contiguous tail above all of them:
    dram-base = 0x106000000 (32 MiB aligned)
    dram-size = 0x175900000 (after carving the 1 MiB panic log at the top)
Source of addresses: dtb/live.dts memory + reserved-memory, logs/stage0/iomem.txt.

Usage: mkadt-a80.py OUT.adt [--dump]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import adt  # noqa: E402
import mkadt  # noqa: E402

A80_PHYS_BASE = 0x106000000
A80_MEM_SIZE = 0x175a00000  # ends at live RAM top 0x27ba00000

mkadt.PHYS_BASE = A80_PHYS_BASE
mkadt.MEM_SIZE = A80_MEM_SIZE


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    root = mkadt.build()
    blob = adt.serialize(root)
    with open(sys.argv[1], 'wb') as f:
        f.write(blob)
    if '--dump' in sys.argv:
        adt.dump(adt.parse(blob)[0])
    print(f'{sys.argv[1]}: {len(blob)} bytes, dram {A80_PHYS_BASE:#x} '
          f'{(A80_MEM_SIZE - mkadt.PANIC_LOG_SIZE):#x}', file=sys.stderr)
