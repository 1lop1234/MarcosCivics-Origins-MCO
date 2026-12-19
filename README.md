# MarcosCivics&Origins (MCO)

## The Librarium 0.1.6 for Stellaris 4.6.1

Extract **one** built ZIP directly into the Stellaris user mod directory. Disable older MCO versions. Use the standard package alone, or enable Ancient Cache of Technologies followed by the ACOT package. The latter contains all of MCO and omits third-party assets. Start a new game for reliable tests. Old systems will lack the new moon, past research will not replay popups, and active projects from older builds are not migrated to parallel slots. Keep a backup before switching versions.

### Playtest

1. Select The Librarium. Confirm the startup guide under Developments. On the size-3 asteroid, use Start Digitization and Random. Each project costs 100 energy. Expect one new deposit and one capital size every 90 days. The final size-1 shell remains as a Digital Echo.
2. Enable auto research. Larger Asteroids costs 1,000 Engineering and makes Barren Worlds I available at 1,500. Check the popups and Situation Log. Test the size-5 barren moon of the home gas giant. Barren limits progress through 5, 10, 15, 20 and unrestricted. The original size-16 planet requires IV. Resolve anomalies first.
3. After Parallel Digitization I, run two simultaneous targets. Save and reload before they complete. Verify independent deposits, heat and slot recovery. Project capacity rises from one to 2, 3, 5, 8 and 12. The decision requires system ownership and starbase control throughout.
4. Check heat at the capital. The gap is (cooling minus heat) divided by heat, using a minimum denominator of 1. Surplus of 10/25/50% grants +2/5/10% station output. Shortfalls of 5/15/40% cost 5/15/30%. Within those thresholds the modifier is neutral. The Cooling Annex scales with completed urban districts. Cooling per district advances from 5 to 10, 20 and 40, then 80, 160 and 320 with ACOT.
5. Cruisers unlock research on category selection. Battleships unlock research on precise selection. Industrial and strategic choices follow. Heat per cycle rises from 1 for random to 2/3/4/5 respectively. ACOT options add 6/8/12/14 heat for Dark Matter, Dark Energy, Stellarite and Light Matter. Runic Energy has no verified resource in the supplied ACOT scripts.
6. Test gas giants, then stars after Mega-Engineering, neutron stars and pulsars, and finally black holes. Use a disposable save and avoid bodies hosting megastructures during this experimental test. Verify orbital stations and neighboring orbits after shrinking. No inhabited worlds are eligible.

For diagnostics run `event mcoload.1` in a non-Ironman game. Preserve game.log and error.log before restarting. Search game.log for MCO cycle. A failed deposit verification releases the slot and refunds the project fee.

### Build

Run `python3 tools/progression.py` after editing the technology catalog. Run `python3 tools/check_balance.py`, `python3 tools/build.py` and `python3 tools/build.py --acot` with Python 3.10 or later. ZIPs appear under dist. Static checks do not execute Stellaris.

[Earlier design notes](docs/librarium.md) contain historical proposals. The current playtest and generated files take precedence.

### Digitization visuals

On the system map, look for two rotating scan rings and small drifting squares immediately after confirming a choice. After each 90-day cycle the rings renew at the target's new size. A permanent wireframe globe replaces the scan when the final yield is recorded. These non-selectable ambient effects do not replace the body or occupy its station slot.

On a backed-up 0.1.5 save, wait one monthly pulse for the one-time scan of owned systems. Older Echoes lack original size data, so the retrofit uses the small projection for ordinary bodies and the large one for stars and gas giants. In-progress targets gain visuals on their next successful tick. Test persistence after saving and reloading, and check the deposit totals and station tooltip.

The original DDS masks and particle settings are included. To regenerate them and a static contact sheet, use `python3 tools/make_vfx.py` with Pillow and DejaVu Sans. The preview omits game models, camera scaling and in-engine lighting.
