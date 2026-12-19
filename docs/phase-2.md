# The Librarium 0.2.0 combined playtest

Use Stellaris 4.6.1. Start a new empire with only MCO enabled, then repeat with ACOT followed by the ACOT edition of MCO. The capital conversion runs once on a fresh start. Never enable both packages together.

## First ten minutes

1. Start regular, machine intelligence and hive empires. Record the first month’s housing, amenities, unemployed workforce, capital building, alloy output and resource balance. Verify government, research and industry slots, particularly the foundry for gestalts. Check that the starting buildings survive the planet class change. Compare with the same authority using a vanilla origin. Check a non-Librarium colony still has its ordinary districts.
2. Expect Residential, Grid, Extraction and Cultivation Arcologies plus Cooling Towers, Server Halls, Automated Archives and Simulation Chambers. Scroll down if necessary. Check that all eight rows, building slots and tooltips are usable. Swap Civic Services to clinics, assembly or brood chambers as appropriate. Each residential level should replace 100 amenities with 50 workforce positions.
3. Check that damaged pumps contribute 2 heat and base cooling is 5. Start the size 3 asteroid for 100 energy. Check the rings immediately and after each 90-day tick. Expect three deposits, three capital sizes, three random heat and one permanent Echo. Verify orbital collection and reload the save. Repair pumps and verify only damage heat disappears.
4. Queue two towers. Confirm cooling stays unchanged while queued, then reaches 10 and 15 after completion and the next monthly refresh. With 25 basic towers expect 130. Residential levels contribute nothing.
5. Use auto research and repeat the progression, size boundaries, concurrent targets, save/load and control loss tests in the README. Check a successful cycle adds heat only once and a failed deposit adds none. Check the Situation Log and unlock popups.

## Economy and failure cases

- A Server Hall supports 100 workforce, up to 20 halls. Compare empty, half and full employment. At full employment expect +1% to each station type or +2% to one, 1 heat and 3 job energy plus 1 building upkeep. Compression instead costs 4 job energy and reduces district empire size by 0.5%. Thermal Optimization removes 5 heat, floored at zero. Check bonuses disappear after reassignment.
- Automated Archives produce 4 unity or 6 trade for 4 energy and 2 heat. Industrial Archives raises these to 6 unity or 9 trade for 6 energy and 3 heat. Check energy shortages suppress output while installed automation still generates heat.
- Simulation Chambers cost 6 energy and 3 heat per level, capped at six. Try +4 naval capacity, +0.5% fire rate, +1% diplomatic weight and -1% district empire size separately. Encryption and decryption grant one point at three and two at six. Strategic Archives unlocks combined naval capacity and fire rate for 4 extra energy and 2 extra heat per level.
- Test the first crossing of a 15% cooling shortfall. Stay below demand for several months and reload. Expect one warning and one recovery at 100% coverage. A 10-point shortfall at 10,000 heat should be neutral. Verify the 5%, 15% and 40% shortfall thresholds and the 10%, 25% and 50% surplus thresholds.
- Check tower upkeep against the table. Deplete the highest fuel and confirm the best available lower tier takes over. With an energy deficit every tower retains 5 cooling. Restore resources and check the next monthly update. Watch for repeated tier switching when fuel is scarce.
- In ACOT test Dark Matter, Dark Energy and Stellarite servers at 1.5%, 2% and 3% output to each station type per full job. Check 3, 5 and 8 heat and consumption of 0.25 of the matching resource. Verify none of those options appear in standard MCO.

| Cooling per tower | Energy | Additional monthly cost |
|---:|---:|---|
| 5 | 2 | None |
| 10 | 4 | None |
| 20 | 8 | 0.1 exotic gases |
| 40 | 16 | 0.2 rare crystals |
| 80 | 24 | 0.25 dark matter (ACOT) |
| 160 | 32 | 0.25 dark energy (ACOT) |
| 320 | 48 | 0.25 stellarite (ACOT) |

Save game.log and error.log before restarting. Include empire type, package, screenshot of the heat tooltip and the date of the first unexpected result.

## Future experiment for inhabited worlds

Explore a digitization bombardment stance alongside external server farms. Prototype a progress meter and a clear warning before irreversible conversion. Decide how pops, occupation, interrupted bombardment, ownership and diplomatic consequences work before enabling it. The intended endpoint is an uninhabitable world with a separate server benefit. Phase 2 keeps inhabited worlds ineligible.
