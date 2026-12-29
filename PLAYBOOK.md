# Poińt playbook (from 2026-12-22; reviewed 2026-12-29, next review 2027-01-05)

Every task reads this first. It overrides older notes.

## Schedule: 3 a day at most
- 12:00 PM ET: Short 1 · about 2-3 PM ET: story · 8:00 PM ET: Short 2.
- Count what is already scheduled in ready/<date>/CAPTIONS.md and only make what is missing.

## What the data says (YouTube analytics through Dec 19)
- Views come in one burst: most Shorts get 1,000-1,300 views within a day, then stop. Volume does not fix that; holding viewers does.
- Stories lose people at seconds 5-10. Viewers still watching at 5s -> 10s: sleep 96% -> 58%, grandma 104% -> 64%, jingle 105% -> 69%, phones 112% -> 86%, elf 116% -> 86% (over 100% = replays). That is exactly where the town rules and examples start.
- Every story so far opened the same way: "In this town, everybody X, except me" -> rule -> mailman -> teacher -> mayor. Stop doing that.
- Share of views that got past the first seconds: stories mostly about 60%, ring escape and ball split 50%, Read the Eyes 47%, crowd build 39% (but 87% average viewed), find-the-odd-one / twins / memory 25-35%.

## Rules
1. No find-the-odd-one, find-the-twins, memory, "Level 3 is EVIL" or fact-list Shorts.
2. Stories: 35-50 seconds, 130-175 words, 16-22 lines. The problem is in line 1, someone acts against the hero by second 5, and something changes at least every 5 seconds. No rule list. At most one town example. No mailman/teacher/mayor/goldfish run.
3. Every Short: the action is already moving on frame 1. No title card, no intro, no countdown before it starts. The question is on screen in the first second.
4. Length 18-35 seconds for the two non-story Shorts. End on the payoff, no long end card (one short line, 1.5 s at most).
5. Formats to use: physics with a clear goal (escape, fill, split), a crowd reacting to a third-try success, character comedy, Read the Eyes. Rotate; never the same format on two days running unless a follow-up was promised.

## Weekly check
Compare Shorts made from 2026-12-22 on with the older ones: views, engaged views / views, average viewed, and the 5s -> 10s drop. Keep what improved, drop what did not. Judge a Short only once it is at least 3 days old.

## Weekly review 2026-12-29 (data through Dec 26; Shorts at least 3 days old)
- Reach fell: Shorts from Dec 22-26 (14 with data) have a median of 581 views vs 1,112 for the 35 older ones; engaged/views 0.33 vs 0.40; average viewed 50.5% vs 56.6%. Several Dec 22-24 uploads never got a first burst (11-83 views), so part of the drop is distribution, not the videos.
- Improved, keep: 35-50 s stories (Secret Santa #043 68% avg viewed, 42% at the end, vs 36-50% for the 95-115 s stories); character with a visible goal meter, robot #047 (115% at 5 s → 78% at 10 s, 77% avg viewed, best daily Short of the week).
- Did not improve, change: dropping the title card did not fix the 5-10 s cliff (Boss finale 98% → 52% vs Day 1 96% → 51%); milestone badges every ~2 s did not fix physics (box escape 88% → 49%, billiard 96% → 43%); the cat third-try copy of the robot format held worse (90% → 40%), so the robot's hold came from the character + the mess meter emptying, not from the 3-try structure alone.
- Next week's test: give every Short a "behind / in danger" state that starts before 5 s and is still unresolved at 10 s (two counters racing each other, a stall such as ONE LEFT, a visible deadline), and keep the payoff in the last 2 s. Judge #058 clock and #059 grapes on Jan 1 against #049/#050.

## Log
- 2026-12-22: story #041 used the new opening but ran 76 s (old length rule was still active). From 2026-12-23 stories must be 35-50 s. #040 was trimmed from 29.0 to 23.2 s: it had 2 s of empty screen at the start and a 5 s end card.
- 2026-12-23: story #043 is the first in the 35-50 s format (43.3 s, 152 words, 21 lines, no town-rule opener). Judge its 5 s -> 10 s hold on Dec 26+ against #041 and older stories.
- 2026-12-24: Boss vs New Guy Day 1 lost half its viewers between 4.6 s and 9.3 s (it opened on a 2.2 s title card). Day 4 finale (#044) drops the title card: hook question, racing clock and spirit meter are on frame 0. Compare its 5 s -> 10 s hold with Days 1-3 on the 29th.
- 2026-12-24: story #045 (44.3 s, 150 words, 21 lines, snowman mystery, sleepwalk twist; first story with a CCTV shot). Note for in-this-town: in shots.json the practice/porch and bedroom-window spots often put the camera inside walls; street porchL/sidewalk spots and bedroom "sleep" film cleanly.
- 2026-12-25: views fell to 907 on Dec 22 and the Dec 21-22 Shorts stalled at 85-274 views (check on the 29th whether this is lag or reach). #046 billiard elimination puts a sinking ball every ~2 s and a FINAL 2 duel at the end (Galton's flat mid-hold suggests a 'wait for the result' payoff holds people); #047 robot comedy uses a 1.3x camera zoom so characters read on a phone.
- 2026-12-26: glass break #042 lost 104% → 58% between 2.6 s and 7.7 s (same physics cliff); story #043 (35-50 s format) held flat ~55% from 9 s and 42% at the end, the best end-hold yet — keep the short story format. #049 physics: first escape at 0.27 s, a milestone badge every 2-3 s, and a closing-flaps meter that makes growth stall near 500 (judge its 5→10 s hold on the 29th). #050 cat comedy runs 20 s with a 1.6x camera so characters fill the frame.
- 2026-12-26: story #051 (48.2 s, 172 words, 20 lines, Wi-Fi whodunit, mostly indoor living room). in-this-town notes: a big piece in the living room needs cam.frame piece + variant 15 (the street piece shot came out empty); people walking together with dx/dz still overlap; shots took ~9 min and make ~20 min on CPU.
- 2026-12-27: reach dropped hard for everything published Dec 22-24 (19-83 views each except glass break 905; Dec 24 = 517 channel views). Check on the 29th whether Dec 25-27 Shorts recover. #052 weapon-ball duel (first hit 1.2 s, a hit or clash every <2.4 s, 7 lead changes, slow-mo KO) and #053 guess-the-unfold reveal (lock-in 3-2-1 at 8 s, three staged unfolds over 9.7-15 s) both put a 'wait for the result' payoff across the 5-10 s window.
- 2026-12-27: story #054 (49.9 s, 175 words, 20 lines, bet shape; first story staged almost entirely in the living room at night). in-this-town notes: a big piece at livingroom spot 'window' with cam.frame piece films cleanly (spot 'center' puts it inside the coffee table); 'floor' spot + sleep hides the actor (use a couch spot); 'group' frame on hero + dog cut the hero (use full + dx for the dog); shots ~8 min, each look ~2.5 min, make ~16 min on CPU.
- 2026-12-28: robot vs wrapping paper #047 is the best-held daily Short so far (78% still watching at 9.5 s vs 43-58% for physics); billiard #046 lost 96% → 56% between 5.1 s and 7.7 s. #056 brings Zoomy back (card tower, 3 escalating tries, LEFT counter + WOBBLE meter, camera push-in on try 3); #055 physics races a 21 s clock with a milestone badge about every 2 s through the 5-10 s window. Compare both on Dec 31.
- 2026-12-28: chess story #048 lost ~40 points between 5 and 10 s (101% at 4.9 s → 64% at 10 s), right where its brother conflict paused for backstory. Story #057 (46.0 s, 159 words, 22 lines, thank-you-note shortcut) keeps the conflict moving through 5-15 s (taunt, crayon, shortcut). in-this-town notes: in the bedroom, desk + `medium`/`low` cut the hero's head (use `close` side -1, `top`, or `wide`); a big piece at livingroom `window` with `piece` frame works; `group` on two people with one at couchR and one at center, side -1, films cleanly; make ~13 min on CPU.
- 2026-12-29: weekly review done (above). #058 clock physics lights marks instead of escaping (1 → 13 balls, ONE LEFT stall for 4.6 s, 0.4 s to spare); #059 12-grapes hamster race uses two racing counters (GRAPES vs CHIMES) with a red BEHIND state from 7.5 s to 12.5 s. Compare both on Jan 1.
- 2026-12-29: Wi-Fi story #051 (148 views only) held 140% at 4.8 s → 90% at 10 s and 60% at the end (best end-hold yet): the short story format holds; reach is the problem. Story #060 (47.6 s, 163 words, 20 lines, resolution-jar bet, 0-9 BEHIND scoreboard then comeback to 10-9). in-this-town notes: livingroom `group` on Cass (center) + hero (couchR) side -1 cut both faces, and Mom `group` with Cass on the couch was blocked: use one person per shot (`medium`/`full` side 1 at center works); practice `window` spot puts the camera in a wall (use street `porchL` for "from the window"); make ~15 min on CPU.
