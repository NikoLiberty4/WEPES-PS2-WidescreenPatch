# Known issues

These apply to v0.6 Hotfix 1.

## Real consoles: radar missing or broken

On real PlayStation 2 consoles, testers reported a radar that was missing (PES 6, French) or drawn as a blotch in the middle of the pitch (PES 2008 and Winning Eleven 9 Liveware Evolution). It does not happen in emulators.

- **Likely cause:** the code that moves the side radar of the vertical cameras outwards.
- **Workaround:** build the boot file with `mkhw_all.py --no-cond`, which leaves that code out. The side radar then stays at its original place. This still has to be confirmed on real consoles.
- **Planned:** move the radar while it is being drawn, without changing the game's own table.

## Not played with the patch yet

The Italian versions of PES 3, PES 4 and PES 5, and the French, German and Italian/Polish versions of PES 6. Their patches are carried over from tested versions of the same games. Reports are welcome.
