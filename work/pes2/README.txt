PES2 family next version (started 2026-11-27). Tools here:
- ../tools/gen2.py      EE-side 2D squeeze + menu 16:9 rules (args: log, logsq, logall, logedge, logbig, logst, noscale, nor1..3)
- mkprod.py            rebuild + install PES2/PES2/SLES-51114_768D7B3C_widescreen.pnach (prod_head.txt + gen2 output)
- mk2.py <out> [args]  test pnach (old patch's original words + gen2 with args)
- run2.sh <slot> <pnach> <wait> <name>   install as the PES2 widescreen pnach, boot state, capture shots/<name>.png
                                         (FIXT=1 repairs states saved with the old VU-squeeze patch)
- dlog2.py / dlogb.py  read gen2 'log' / 'logbig|logsq|...' logs over PINE
- press.sh <keycode> [hold]  attended key press (unreliable); rec.sh <out.mp4> <secs> 60 fps screen recording
- tools/vudis.py (VU micro disassembler), callers.py (jal finder), find.py, st.py (gp from a savestate)
- mem/*.mem             ELF memory images of PES2, WE6, WE6FE
- bak_pre_next/         the pre-2026-11-27 PES2 pnach and savestates
After a test with run2.sh, run mkprod.py again to put the release pnach back.
