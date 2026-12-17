# MarcosCivics&Origins (MCO)

A Stellaris mod project for a new planet class, an origin, events, and possible custom civic icons.

## Playtest 0.1.3 · Stellaris 4.6.1

Run `python3 tools/build.py` to validate file structure and build the ZIP. Extract its two entries directly into the Stellaris user mod directory, usually `Documents\Paradox Interactive\Stellaris\mod` on Windows. Check that `mod/MCO_013.mod` and `mod/MCO_013/descriptor.mod` exist. Enable MarcosCivics&Origins (MCO) 0.1.3 by itself in a fresh playset. No ACOT dependency.

If The Librarium is absent, start a temporary non-Ironman game with a vanilla origin and run `event mcoload.1`. The version popup confirms the package loaded. An unknown event means the probe was not registered. Keep error.log and dlc_load.json from this run.

Use a fresh game for this build. The starter Situation Log entry is added during empire initialization.

1. Start a non-Ironman game as an ordinary biological empire with The Librarium origin and matching starting system. Check jobs, housing and production after the first month. Look for size 20, two custom blockers and 2 heat against 5 cooling. Wait two days for the introduction.
2. Select the size-3 asteroid and choose Decisions → Start Digitization → Random. Expect a single 100 Energy charge. Check the size-5 asteroid stays locked until Larger Asteroids. Check a foreign system never offers the decision.
3. At 90, 180 and 270 days expect capital sizes 21, 22 and 23 and heat 3, 4 and 5. Check one new orbital yield per cycle. Save and reload after the first cycle. The last cycle leaves a size-1 Digital Echo with no repeat decision.
4. Check station income against the deposits, especially if research and basic resources appear together. Research Larger Asteroids and start the size-5 target. With no repairs or new towers, its first tick should cause a 10% station penalty. Build Cooling Towers to add 5 cooling and remove the penalty. Verify demolition and blocker clearance too.
5. Check the Situation Log under Developments at game start and after researching Larger Asteroids. Check the capital panorama, the event illustrations and the technology card. Look for Cooling Towers below the standard districts and Cultural Archive in the urban specialization picker.
6. Before restarting, save game.log and error.log from Documents/Paradox Interactive/Stellaris/logs. Search game.log for MCO. Each cycle should log the target and deposit count before and after, plus station type and yield. If the count increases but no orbital yield appears, record the station type and its production tooltip. Test a save/reload and note whether anything changes.

This prototype keeps the original asteroid at size 1 with a Digital Echo modifier. It uses one slot, one asteroid technology and a flat 10% overheating penalty. See [design notes](docs/librarium.md) for planned features. Static checks do not execute the game.

### Checking 0.1.3

Open an editable urban specialization slot in Central Nexuses (machine capital) or the equivalent city district. Look for Cultural Archive, Cooling Annex, Server Halls, Commercial Archive, Diplomatic Simulation, Fleet Simulation, Encryption and Codebreaking. These are prototype flat bonuses. Cooling Annex reconciles on the monthly pulse. Coolant Pumps is the default for the separate Cooling Towers district.

Use a fresh asteroid. The cycle log should show the deposit count increasing by one each quarter. A failed count check ends the project, releases the slot and refunds 100 energy without charging heat or shrinking the asteroid for that tick. Previous echoes are unchanged.
