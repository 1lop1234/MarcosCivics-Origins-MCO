# The Librarium

Design notes for Stellaris 4.6.1. The most recent available game source reference is 4.6.1. Gameplay testing is pending.

## What the player sees

**Start Digitization** is the only project decision. Show eligible bodies in owned, controlled systems. The opening event offers unlocked deposit choices and previews cost, duration, heat per cycle and total heat before commitment. Start with Random and one concurrent project. Technology unlocks additional slots and more precise choices. No manual pause, resume or cancellation. No archive or heat decisions. Introduce each feature through a story entry when it becomes relevant. Expansion and colonization remain unrestricted.

Every three months, check that the original empire still owns and controls the system before changing either world. Each successful cycle adds one orbital deposit, removes one target size, adds one Librarium size and adds permanent heat based on the chosen mode. Give the final cycle its full reward and leave a Digital Echo with the deposits intact. Prevent repeat starts. Release the slot exactly once.

Proposed control rule to test: skip cycles during occupation with no catch-up. On permanent transfer release the slot, preserve completed changes and stop scheduling work. Recheck eligibility at selection time to prevent overlapping projects.

Random rolls each cycle. Split 65% research and 35% resources, equally within each group. Award 6 research or 4 basic resources. For machines and lithoids award 2 food or 6 energy or minerals. Advanced choices add more heat even when the resulting yield matches a random roll.

## A working homeworld in need of repair

The economy must support the first asteroid without clearing any blockers. Technology unlocks manual clearance. These penalties are initial playtest proposals.

| Blocker | Penalty until cleared | Suggested unlock |
|---|---|---|
| Collapsed Stacks | Two fewer available districts | First asteroid upgrade |
| Damaged Cooling Towers | Two extra heat | First cooling upgrade |
| Faulty Relays | 5% less mining and research station output | First deposit selection upgrade |

Give starting cooling enough headroom for the damaged towers and the first asteroid. Show one persistent planet modifier for spare cooling, balanced load or overheating. Its tooltip should show heat, cooling, excess and station penalty. Refresh after cycles, blocker clearance, district construction, demolition and specialization changes. Apply the actual empire penalty once. Keep the status icon informational.

## Implementation references and tests

- [Machine & Robot Expansion cooling effect](https://github.com/openly-retro/stellaris-machine-robot-expansion/blob/HEAD/common/scripted_effects/rikk_mdlc_scripted_effects_world_machine_cooling.txt) swaps persistent planet modifiers based on the sign of the cooling balance. Use original MCO icons and text.
- [Game documentation](https://github.com/1lop1234/Stellaris-Workshop/tree/b175e1e054a0680ea61cf1fc77b01c679591443d/Stellaris/common) covers blocker prerequisites, planet and country modifiers and clearance effects in deposits/99_README_DEPOSITS.txt. Districts expose on_built and on_destroy in districts/00_DOCUMENTATION.txt. Review on_actions, technology and governments/civics documentation alongside the target patch.
- [CWTools decisions](https://github.com/cwtools/cwtools-stellaris-config/blob/HEAD/config/common/decisions.cwt) exposes owned_planets_only and country FROM. Test visibility on an uncolonized asteroid and check system control separately. [Events](https://github.com/cwtools/cwtools-stellaris-config/blob/HEAD/config/events.cwt) support triggered-only events. Prefer scheduling work only for active projects.
- ACOT Workshop 1419304439 declares v4.6.*. Gate optional research behind tech_mine_dark_matter and tech_mine_dark_energy respectively. Dark Energy uses acot_sr_dark_energy. Verify the Stellarite production gate for acot_sr_stellarite. No separate Runic Energy resource identified in the uploaded strategic resources. Check add-ons before implementing. Test with ACOT absent.
- First in-game test should use a size-2 asteroid. Verify two payouts, one echo, one freed slot, heat updates and persistence across save/load. Test mixed research and mineral collection with one station, including after conversion. Then test occupation, ownership transfer and two concurrent projects before expanding to stars.

## Districts for the first playtest

Retain ordinary housing, basic production and industrial options so a bad sequence of random deposits cannot stall the opening. Give the capital 5 passive cooling. Damaged Cooling Towers consume 2, leaving room for three random cycles. Guarantee a size-3 asteroid and room to build a cooling district despite the blockers.

| District | Construction in minerals | Monthly energy | Heat | Benefit per district |
|---|---:|---:|---:|---|
| Residential Arcology | 800 | 5 | 0 | 1,500 housing and access to ordinary service zones |
| Cooling Towers | 400 | 2 | −5 | Automated cooling, upgrade to 10 then 20 for 4 then 8 energy |
| Server Halls | 600 | 3 | 1 | 100 Astral Server Optimizer jobs with the optimizer specialization |
| Automated Archives | 600 | 4 | 2 | Choose a culture or commerce specialization for 4 unity or 6 trade per district |
| Simulation Chambers | 900 | 6 | 3 | Choose one strategic specialization for this district type |

Treat specializations as shared choices for a district type. For empires without a use for trade, hide commerce. Military simulations grant 4 naval capacity per district, diplomatic simulations grant 1% diplomatic weight per district, and encryption or codebreaking grants one level per three districts. Limit Simulation Chambers to six total. Show progress to the next intelligence level in the tooltip.

Each fully staffed Server Hall adds 1 percentage point to both mining and research station output, scaled by staffing. Test an empire-wide cap of 20 points. ACOT upgrades raise the rate to 1.5 then 2 points and the cap to 30 then 40. Charge 0.5 Dark Matter then 0.5 Dark Energy per upgraded hall per month. Keep cooling and optimizer research separate.

Test 1 heat per random cycle, 2 for a category, 3 for a specific basic resource or science, 4 for industrial goods. Each point above cooling cuts both station bonuses by 1 percentage point up to a penalty of 60 points. Show the penalty separately from optimizer bonuses. Keep cooling available during shortages and never erase stored progress.

### Playtest arithmetic

With towers repaired, no other heat and 5 passive cooling, a size-20 archive adds 20 size over five years. Random needs three basic towers, specific physics needs eleven and alloys need fifteen. At ten cooling per tower these fall to two, six and eight. Test whether a player still chooses Random after unlocking precision. If the opening is too slow, reduce construction costs before raising station bonuses.

### Evidence and remaining tests

The 4.6.1 [arcology definitions](https://github.com/1lop1234/Stellaris-Workshop/blob/b175e1e054a0680ea61cf1fc77b01c679591443d/Stellaris/common/districts/01_arcology_districts.txt) supply the housing and upkeep baseline. [Vanilla zones](https://github.com/1lop1234/Stellaris-Workshop/blob/b175e1e054a0680ea61cf1fc77b01c679591443d/Stellaris/common/zones/00_zones.txt) illustrate job grants. Check staffed scaling, empire caps and specialization behavior in game.

[Dreamscaping](https://github.com/1lop1234/Stellaris-Workshop/blob/b175e1e054a0680ea61cf1fc77b01c679591443d/Stellaris/common/decisions/14_shroud_decisions.txt#L106-L142) uses owned_planets_only = no on a shrouded world. Probe decision visibility on an owned-system asteroid, barren planet and star, plus a foreign control case. If any class lacks the button, test a system selection event listing eligible targets. Avoid rerolling deposits on conversion.

For patch verification, compare the installed common folders for decisions, districts, zones, deposits, planet_classes and pop_jobs against the pinned reference. Keep game files outside the mod. For engine behavior, review the MCO lines in game.log alongside error.log from a clean MCO test. Check actual station income before and after each cycle, including a mixed deposit and a save/reload.

## 0.1.1 diagnostic pass

The first playtest confirmed progression, shrinking, heat and completion. A missing yield in the UI leaves two possibilities to isolate first. Compare the number of deposits before and after each roll. If unchanged, inspect effect errors and deposit definitions. If increased, inspect survey visibility, station type and actual income. A station collects all MCO yields using the station type selected on the first cycle. Check each type separately because the station category also determines which bonuses apply.

Machine & Robot Expansion provides a class picture, a dedicated district set and explicit specialization slots. For this experiment keep the standard set so existing urban and resource jobs survive. Test a dedicated pump slot and an urban archive alternative. If the extra district cannot be reached, test a custom set with explicit conversions for biological, machine and hive capitals.

For a later visual test compare an asteroid class with a vanilla shield overlay against an ambient hologram effect. Check readability at size 1, persistence after reload, and income before and after. Avoid replacing the body or clearing existing deposits.
