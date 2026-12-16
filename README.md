# MarcosCivics&Origins (MCO)

A Stellaris mod project for a new planet class, an origin, events, and possible custom civic icons.

## Playtest 0.1.0 · Stellaris 4.6.1

Run `python3 tools/build.py` to validate file structure and build the ZIP. Extract its two entries directly into the Stellaris user mod directory, usually `Documents\Paradox Interactive\Stellaris\mod` on Windows. Check that `mod/MCO.mod` and `mod/MCO/descriptor.mod` exist. Enable MarcosCivics&Origins (MCO) by itself in a fresh playset. No ACOT dependency.

1. Start a non-Ironman game as an ordinary biological empire with The Librarium origin and matching starting system. Check jobs, housing and production after the first month. Look for size 20, two custom blockers and 2 heat against 5 cooling. Wait two days for the introduction.
2. Select the size-3 asteroid and choose Decisions → Start Digitization → Random. Expect a single 100 Energy charge. Check the size-5 asteroid stays locked until Larger Asteroids. Check a foreign system never offers the decision.
3. At 90, 180 and 270 days expect capital sizes 21, 22 and 23 and heat 3, 4 and 5. Check one new orbital yield per cycle. Save and reload after the first cycle. The last cycle leaves a size-1 Digital Echo with no repeat decision.
4. Check station income against the deposits, especially if research and basic resources appear together. Research Larger Asteroids and start the size-5 target. With no repairs or new towers, its first tick should cause a 10% station penalty. Build Cooling Towers to add 5 cooling and remove the penalty. Verify demolition and blocker clearance too.
5. Try the console command `script_documentation`. Keep the generated script logs and this run's `error.log` from the Stellaris logs folder. If a step fails, note the first failed step and any other mods or DLC enabled.

This build tests one slot and asteroid targets only. Losing control at a tick ends the project and preserves completed cycles. Keep the original capital. The prototype uses a flat overheating penalty and a modifier for echoes. See [design notes](docs/librarium.md) for planned features. Static checks do not execute the game.
