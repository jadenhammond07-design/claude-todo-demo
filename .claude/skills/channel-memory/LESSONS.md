# Midnight Static: lessons from past projects

Newest rules win. Format: `- date: what happened → RULE`.

## How to work with the user
- Plain, simple English. Never ask technical questions; pick a sensible default and go.
- Every delivery: the mp4 (sent as a file), title(s) with the best one marked, description, hashtags, post time.
- "best 2" / "best one" / "2 best" → send only those.
- "send when done" → send the file the moment it is finished, no extra questions.
- Commit and push everything (a stop hook checks for untracked files).
- 2026-12: the user declined credential forms and network changes. Don't propose them again; work with what runs here.

## Story
- 2026-12-06 SHUTDOWN Part 4 v1 (4:49) was "a little bit boring… way too short". RULE: finales/long episodes at least 8 minutes; a person in real danger at the climax (pay off earlier threats); show the big night, don't tell it; no long run of slow sad scenes.
- 2026-12-06 RULE: at most TWO comment questions per video, spread out (e.g. one in the middle, one at the end).
- 2026-11 Imposters ep1: started at Day 60 with no background → user: "story is all wrong". RULE: hook first (cold open of the scariest later moment), then start from Day 1 and build the background up to the cliffhanger.
- 2026-12 AI series Part 1: "story is just flat… just like reading". RULE: jump scares, tone shifts, background details, something new every 40–60 s; never a straight read.
- Every episode: cold open ≤10 s → short recap (10–15 s) → something tense inside 30 s → 2–3 comment-debate questions → big cliffhanger → end question → "subscribe for the next part".
- Later parts must answer the previous cliffhanger, connect smoothly, and include a twist nobody expects. Near the end of a series, start solving mysteries but keep one big one open.
- Long videos: no more than 12 minutes (user's cap for Imposters).
- No real AI product names (SHUTDOWN). Real facts are fine; list them in the description.

## Picture and animation
- 2026-12-07 new series THE DAY THAT REFUSED TO END: "put some effort into the settings… the street with more definition". RULE: detailed, layered backgrounds (depth, perspective, light, shadows, small props: sidewalks, curbs, mailboxes, power lines, trees, parked cars, window details). No plain flat rooms.
- 2026-12-07 RULE: sleep-paralysis/monster scenes are FIRST PERSON (through the main character's eyes: blanket at the bottom, blurry edges, blinking, can't move). Everything else third person. The monster must be very creepy and unclear from a distance (you can't tell what it is, you just know it's scary).
- 2026-12-06 Part 4 v1: too many still shots (phone screens, faces standing, empty dark rooms). RULE: characters run/walk/react; quick cuts in action; use the cinematic-director + motion-design skills to plan shots; use the new skills every time.
- 2026-11 Imposters ep2: "only the eyes move". RULE: characters breathe, sway, lean, react with mood; body language matches the moment.
- Camera: cinematic and motivated. Shock = fast dramatic push-in + hit sound. Calm = slow. Never random or constant motion.
- 2026-11 Imposters ep3: check crawl/jump/arm poses look right in every shot.
- 2026-11 Imposters ep5: "don't have blank scenes". RULE: fill backgrounds with story details (wrecked car, flickering light), small jump scares (a car alarm out of nowhere).
- 2026-12 SHUTDOWN ep2 bugs. RULE: picture must match narration exactly:
  - someone "not seen" / gone is NOT on screen (not even darkened)
  - cars at real size next to people (scale ~1.6–2.0)
  - nobody stands on furniture (fake sitting with a low table)
  - on-screen text stays above the caption area
- 2026-12 SHUTDOWN ep3 protest: "people bunched with signs, like a debate, not a riot". RULE: crowds = two packed groups facing each other, many different signs, fists on the chant beat.
- Make a contact sheet of every shot BEFORE the full render and a frame sheet after; look at both.
- The user disliked a "different style editing" once (Imposters): keep the approved dark cinematic stick-figure look.

## Voice
- 2026-12-07 monster tip: draw its arms on the SHARP body layer, not only in the blurred smoke, or the pointing never reads. Light the wall behind it a little (cold glow) so the silhouette shows while the details stay hidden.
- 2026-12-07 Day-Loop Ep1 feedback: Lily sounded like a robot, Ethan sounded AI/raspy. Cause: rubberband pitch-shift with formant=preserved makes kid/teen voices robotic. RULE: never use rubberband to make a kid/teen. Make a voice younger by generating it slower (speed/r) and then asetrate=24000*r (pure resample, no artifacts, formants rise like a real kid). Day-Loop cast: Ethan = am_echo r1.1 (~121 Hz), Lily = af_jessica r1.25 (~261 Hz), Maya = af_aoede r1.1, Mom = af_bella, narrator = am_michael, TV = am_fenrir (radio filter), THING = am_onyx whisper.
- 2026-12-07 RULE: before sending a final, run the 3-pass voice check (reference/loop-ep1/voicecheck.py): pass 1 pitch fits age/gender + melody >= 3 semitones (flat = robotic), pass 2 no two characters too similar, pass 3 every tagged line uses the right voice.
- 2026-12-07 Headphones removed from Day-Loop completely (user: "not working"); script now says "The same messy brown hair" and "his house keys on his pillow". Avoid small worn accessories on stick figures; they float.
- 2026-12-07 RULE (sound): big reveals get a deep cinematic "duuu" hit (braam) with a light high screech on top, after a 1.3 s reverse swell: assets/sfx-duuu-braam.wav (sfx name duuu). Use on: the double appearing/disappearing, someone looking straight at the camera, any jump-scare reveal.
- 2026-12-07 Day-Loop picture: (old) headphones must rest on the collar with the band going behind the neck (never a floating U under the chin). The double ("other Ethan") stays at a distance and in shadow, never a big face close-up. A vehicle that hides someone must be taller than that person on screen.
- 2026-12-07 Day-Loop monster look (user approved concept): completely black, small lumpy head bent forward, two tiny white glowing eyes, very long narrow legs (one knee bending the wrong way), uneven hunched shoulders, almost human but not quite. No hair.
- 2026-12-07 RULE: keep series separate. No NOVA/SHUTDOWN visuals in Day-Loop. Day-Loop sign-off picture = dark red-moon forest with black creatures and glowing eyes (assets/signoff-tail-midnight.mp4), same "SEE YOU TONIGHT. AT MIDNIGHT." text and voice.
- 2026-12-07 USER LOVES the forest sign-off. RULE: EVERY long video in EVERY series ends with assets/signoff-tail-midnight.mp4 (4.2 s, 1920x1080, crf 25 / timescale 15360; re-encode to match if the main video differs). Source to remake it: reference/loop-ep1/signoff-scene.html + signoff-rec.js + tail.wav voice. Use it from now on (SHUTDOWN Part 4 was already finished/posted with the NOVA-eye tail: leave it).
- 2026-12-07 RULE: every character gets a voice that fits: girls = female voices, boys/teen boys = male voices (kids with the boy filter).
- 2026-11: narrator with pitch/echo was "wavy, I don't like it" → natural, a bit deeper voices only. User picked voice #2 (am_michael) for stories; Adam for explainers/Shorts ("more expressive").
- 2026-12 AI series: NOVA should build tension: warm → uneasy → deep robotic suspense ("oh my gosh what is that"), not a monster.
- 2026-12 SHUTDOWN ep2: "Who's the monster": regular voice first, artificial voice only on the punch line.
- 2026-12 SHUTDOWN ep3: Leo sounded like a girl (af_sky) and Eli was "not good". RULE: kids are built from a male voice with the boy filter; Eli = am_liam; keep the same character voices for every part. (Tool: voice-cast skill.)

## Sound
- 2026-12-06 Part 4 v1: "use those sound effects better… pop-up sound when something pops up… evil laugh when evil happens… so the video ain't flat". RULE: every on-screen event gets a sound: pop/whoosh when text, phones or images appear; evil laugh/sting for NOVA's evil moments; chaos layers (alarms, crashes, crowds screaming) in action scenes. Aim ~1 sound every 2–3 s.
- 2026-12 AI series: "I don't like the extra sound in the background". RULE: no ambience beds. Subtle suspense music only.
- SFX must match the story: phones going off when phones are mentioned, a little bark for dogs, doors for doors.
- 2026-12 SHUTDOWN ep2: doorbells were "tiny beeps". RULE: real ding-dongs, staggered and building, then a hard cut.
- 2026-12 SHUTDOWN ep3: wanted real chanting voices, not stomping/clapping. RULE: two groups chanting their side in call-and-response, cheer/boo under, ducked under the narrator.
- 2026-12 SHUTDOWN ep3: the static under "I heard that" was too loud. RULE: a creepy line is always the loudest thing; static/glitch ≈ −8 dB.
- Mix ≈ −16 LUFS, voice on top, music sidechained.

## Thumbnails and titles
- 2026-12 SHUTDOWN: thumbnails "look too much alike". RULE: same format (red badge "SHUTDOWN · PART N", scary background, big face), different look per part: P1 red/face left, P2 cyan/face right, P3 amber.
- Titles: standalone hooks that hint at the takeover without saying it. No "Part N" in the title.
- Title and thumbnail tell different halves of the hook. Give A and B thumbnails for Test & Compare.
- Imposters numbers: 13,000 impressions but 2.4% CTR, viewers left in 1–2 min. That is why cold opens and bigger faces became rules.

## Sign-off (every video)
- 2026-12-07 user picked the sign-off: NOVA3 says "See you tonight. At midnight." (assets/signoff-nova3-see-you-tonight.wav). Long videos: 4 s tail after the last scene, NOVA eye + white "SEE YOU TONIGHT." / red "AT MIDNIGHT.", static burst in and out. Shorts: said on the end card right after the question.

## Shorts
- ≤ 25 s. Start at the beginning of something dramatic, cut on a cliffhanger, end card "FULL EPISODE ON MY CHANNEL" + subscribe, with the question voiced by NOVA3 (SHUTDOWN). Captions on.
- The flash-forward caption must match the line you hear; the hook text must not claim anything the story doesn't (no invented "3 AM").

## What worked / what flopped
- 2026-12 Shorts that did well: "2 AM every doorbell rang", "The AI took my brother", "They tried to turn the AI off". Why: everyday object turning against you + a person in danger + payoff in the first second.
- 2026-12 Flop: "4 AM his webcam turned on". Why: the first 8 s were calm test scores before the webcam showed up; no one in danger. RULE: open on the creepy moment in the first second.
- 2026-12-06 yt-viral research (YouTube itself is blocked here, so web search only): "Day 1 to Day 365" countdown titles are the most common format for AI-takeover videos → RULE: keep the day counter on screen and put the day number in finale titles.
- A long video once got 0 views (money explainer). Shorts are the main way new viewers find the channel.

## Pre-delivery checklist
1. Hook in the first second (Shorts) / cold open ≤10 s (long). Something new every 40–60 s.
2. Long video ≥ 8 min (finale) with ≤ 2 comment questions, spread out. Every shot matches its narration: nobody on screen who is "gone", real sizes, nobody on furniture, no empty backgrounds.
3. Characters move with mood; camera moves only when the moment calls for it.
4. Voices: same cast as earlier parts; boys sound like boys; narrator natural; NOVA stage fits the line.
5. Sound: a sound on every on-screen event (pops, whooshes, evil laugh, chaos); no ambience bed; every mentioned sound is there and real-sounding; creepy lines loudest; mix ≈ −16 LUFS.
6. Captions on, colored by speaker, not covering on-screen text.
7. Ending: cliffhanger → end question → subscribe for the next part.
8. Title (no "Part N"), description, hashtags, pinned comment, post time; thumbnails A/B with this part's own colour.
9. Shorts ≤ 25 s, flash-forward caption matches the audio, no invented facts in hooks.
10. Commit and push.

## THE DAY THAT REFUSED TO END · Episode 2 notes (Jan 2027)
- Ep2 "I'VE SEEN THIS BEFORE": Lily raised to r 1.34 (≈268 Hz) so she sounds 8, not teen. All 8 voices pass the 3-pass check.
- "Closer" monster: same design, moved to the foot of the bed (scale 1.15, centred). Keep its head below y≈330 on screen or the eyelid effect hides it; don't push the camera above the head.
- New places: corner of Maple & Fifth (afternoon shops, traffic light, crosswalk) and the school lunchroom (reference/loop-ep2/plates.html).
- Handwritten notes use the Caveat font (public/loop-ep2/caveat.woff2).
- Thumbnail script writes to a fixed file name: change it per episode before running (it once overwrote Ep1's thumbnails; restored from git).
- USER FEEDBACK (Ep2 v1): "the voices are misaligned... characters not opening and closing their mouth". RULE for every video: characters' mouths must move with their own voice lines. How: run3.py writes a per-frame `mouth` map (voice loudness per speaker) into the timeline json; beats map each character look to its speaker (SPK map) and pass `talk` to stick(); stick.ts draws an open mouth sized by `talk`. Check talking frames on the contact sheet before rendering.
- USER FEEDBACK: long episodes must be at least 8 minutes. Ep2 extended to ~8:08 by adding real story beats (dog bark count, clock freeze, warning at the crash, "What's tomorrow?", the old forum post, the midnight call, three alarms), not padding.
- USER REQUEST (Ep2 Shorts): end every Short on a scary "subscribe or..." threat that fits the story, e.g. "Subscribe... or tonight... it's at the foot of YOUR bed" / "...or you'll find a note too. In your own handwriting." Voiced in the monster's whisper with the duuu braam under it, loud enough (same level as the story). Times in Short captions as digits (11:59).

## THE DAY THAT REFUSED TO END · Episode 3 notes (Jan 2027)
- Ep3 "THE WRONG WAY OUT": 8:12 of story + forest tail. New voices: DRIVER = am_adam 0.95 (man, 124 Hz), OTHER = am_echo 0.92 at Ethan's rate + hollow echo filter (same pitch as Ethan on purpose: he IS Ethan; the 3-pass check flags this pair, accepted).
- The other Ethan talks in Ep3, but only in wide / medium shots in shadow (otherMed zoom ≤ 2.1, brightness 0.45), never a face close-up. His mouth moves (stick.ts now allows talk on stare characters).
- New plates (reference/loop-ep3/plates.html): bus_station (closed depot + bench), bus_side (windows clip a live outside layer: trees, lights, rain, highway signs), bus_aisle (windshield shows corner_night), corner_night (streetlight pool, bank clock digits drawn live at 1810,400), stairs (landing left, kitchen doorway right).
- Zooming into a plate (bank clock, doorway): clamp the zoom center so the frame never shows past the plate edge (black strip). Check on the contact sheet.
- Seated characters: a solid table front (tablecloth panel) hides the legs; a thin table top alone reads as "standing behind a table".
- Fact cards start with a "REAL FACT" header so the first second is never a black screen.
- Captions: "try" lowercase mid-sentence, numbers as digits (Try 46, 9:40, 10:30, 11:00, 11:30, 17 hours, 30 seconds).

## How-I-make-my-videos explainer notes (Dec 2026)
- User asked for a ~12 min explainer in the reference Short's style (STEP badge + SCRIPT.TXT terminal), but with the Loop stick-figure style and plates.
- Built it: host = stick figure in a charcoal hoodie with a red cap, lip-synced to the narrator (am_michael 0.95); a dark navy starfield studio; Loop plates for the b-roll; real Loop clips inside a monitor frame (OffthreadVideo layer, `reference/howto-explainer/`).
- Every step shows a typed "summed-up" prompt plus a yellow sticky: "this is just the summed-up version · full prompt in the description".
- Full prompt page: https://claude.ai/artifact/E1gT6DEmKPmS3oGPfNFixy. It starts private, so remind the user to share it publicly before posting.
- Stats must be real and sourced (Shorts 200B/day, YPP 1k + 4k hours or 10M Shorts views, 55/45 split, TikTok over 1 minute). Never invent creator earnings. Hedge subscriber counts.
- The host faces away when pointing unless flipped; it is flipped automatically when it stands on the right.
- Disk fills up: delete old /tmp/claude-0/*bundle* folders before a long render.

## Channel rules update (Dec 2026)
- The user gave a full rulebook: see `CHANNEL-RULES.md`. It overrides older notes here. The main changes:
  - long episodes are 5–7 min, not 8+
  - a 10 s recap comes right after the cold open
  - a new twist every ~60 s
  - no everyday explanations
  - 3 thumbnails (A safe / B creepy detail / C experimental) in Anton/Bebas/Impact, with the bottom-right corner empty and an "EP X" badge top-left
  - Shorts loop and end on "full story on my channel"
  - titles under 60 characters with no episode number
- Applies to regular story videos. The how-to explainer (12 min) was already in progress under the old request.

## Explainer v2 (snappier rebuild, Dec 2026)
- User wanted MORE energy: "not so flat", "no boring parts", "sell some dreams". What worked:
  - Host voice am_puck at speed 1.1 (melody 4.4 vs am_michael 3.5) + presence EQ/compressor. Passed 3-pass check.
  - Tighter script (~1,470 words, 7:08) with a teaser line ending every part ("the next step could change your channel"), a "COMING UP" card before each step, and a BONUS section (5 rules) before the last step.
  - Motion: gesture + hop/squash on every sentence, jump-cut zoom per sentence, whip-slide transitions with speed lines, word slams (with a dark band behind so they never clash with titles), step progress bar on top.
  - Sound: whoosh on every cut, impact on slams, riser + boom on each step intro, typing under terminals, camera click on "Screenshot this", duuu on the reveal, upbeat "pulse" music.
- Keep hype honest: "could", real stats with sources.
- Explainers have no episode number: thumbnail badge says "FREE PROMPT" instead of "EP X".
- Thumbnails (user asked for "colors that pop, more clickable"): draw them from scratch in PIL (thumbs2.py) instead of cropping video frames.
  Opposite-color pairs (yellow/blue, teal/orange, pink/lime), sun rays, a big shocked face with eye whites + hands on cheeks + sweat drop,
  arrows + rings, the monster as a hidden creepy detail, and a mild tease number with "?" ("20M?").

## Look change (Dec 2026)
- User saw the 8 s three.js test (dark hallway, monster walk, lights popping out, eyes close-up) and said: edit all videos that way from now on, unless told otherwise.
- Weak spot to fix next time: the monster's body looks like simple tubes in close-ups. Give it a smoother, thinner body.
- Shorts feedback (Dec 2026): user did NOT like the jumpy flash-forward Shorts ("starts in the middle of a topic"). Make Shorts that start at the clear beginning of ONE interesting topic and play straight to its natural end (viral_short.py clip options: "noff": true, "speed": 1.0, "gap": 0.9), then the scary subscribe ending.
- Ep3 thumbnails were remade (Dec 9) to follow CHANNEL-RULES: drawn big scared face (Ethan: brown messy hair, blue hoodie) with glow outline, EP badge, 3 versions A/B/C. Script: reference/thumbs/thumbs_ep3.py (uses thumbbase.py). ALWAYS check thumbnails against CHANNEL-RULES section 5 before sending.
- Thumbnails feedback (Dec 9): user said the drawn bright versions were too vibrant and changed the characters. Keep the DARK theme and use REAL frames from the episode (characters exactly as in the show); only the words pop. Script: reference/thumbs/thumbs_ep3_dark.py.

## Day-Loop Ep4 "THE LAST TUESDAY" (finale, Dec 2026)
- Kept the original 2D look (user chose "Same look as Ep 1–3"). Files: reference/loop-ep4/ (run0.sh, run3.py, voicecheck.py) + engine src/long/Lp4Beats.ts / Lp4.tsx (Loop4).
- New voice THINGE = the monster speaking in Ethan's voice: am_echo at Ethan's rate, two pitch layers (0.72 + 0.5), crusher, echo, tremolo. Passed the 3-pass check (104 Hz, no too-similar pairs).
- New props: farFig() puts the POV monster anywhere in third person (bedroom, hall, under the streetlight); arm "fist" = closed hand (no fingers left); arm "door" reaches toward someone on the right (arm "me" reaches LEFT, don't use it when the target is on the right).
- Upstairs hall is drawn in code (hall4: Ethan's door, Lily's door with an eye in the crack, Mom's door). The school "hallway" plate is NOT a house hall.
- Payphone must be drawn BEFORE Ethan, or it hides him.
- Thumbnails: dark real frames, script reference/thumbs/thumbs_ep4.py. thumbbase text() x/y are in 1280x720 units (not 1920).

### Ep4 v2 rebuild (user feedback on v1, Dec 2026)
- User said v1 wasn't exciting enough. Rules from that feedback, for EVERY episode now:
  - NEVER open in the bedroom with the monster at the bed again (Ep1–3 + Ep4 v1 all did). Open on a fresh, scary place (Ep4 v2 opens on the bench + flickering streetlight, the thing closer each time it comes back on).
  - Recap is 1–2 lines max ("Twelve hours earlier. Try 47…"); viewers already saw the old episodes. Sum up build-ups fast and get back to the scary stuff.
  - Long episodes must be at least 9 minutes now (Ep4 v2 = 9:05).
  - Jump scares must be AGGRESSIVE, Insidious-style: screech + boom + scream (sfx-ep5/jumpscare.wav, jumpscare2.wav, screech_sting.wav, braam_screech.wav), with tension_rise.wav (7 s, ends abruptly) placed so it ENDS on the scare. Not soft drones.
  - Add building horror music under every approach (score "pulse" + "riser" cues).
  - A shouted line ("No, no, wait!") must be yelled and expressive but still clearly the same person: X voices (ETHANX/OTHERX/LILYX) = same Kokoro voice, faster, rubberband pitch up 1.14–1.3 with formants kept, presence boost, compressor, soft clip, light tremolo/vibrato. Align on the UNPROCESSED copy (pocketsphinx fails on shouted audio).
  - Monster moves SNAPPY and inhuman, never smooth slow sliding: stepped time in figPose (holds, then snaps), jk() staircase moves, SN() snap with overshoot, head snaps on beats.
- Faces in close jump scares: use headAt() to center the monster's head on screen (otherwise you only see its chest).
- Hiding behind a car: draw the person first, then the car, and push them down so only the head shows.

## Slider A (track & field channel)
- Kit black + orange; never "SA" as the main logo; animation original (inspired by the user's grey anatomical Short, never copied). Stay on three.js (`track-channel/character/`).
- 2026-12 user: no jumpy/shaky camera, no floating body parts, natural arm swing, real spikes, slim fit body (v6). RULE: check frame sheets 2–3 times before delivery.
- 2026-12-11 block-start explainer: built `track-channel/blockstart/` (bs.js = IK poses on fixed blocks, drive phase with planted feet; tl.py = shot timeline; ov_bs.py = captions/labels from projected joints). Reuse it for other technique explainers.

### Slider Academy corrections (Dec 2026)
- The channel is **Slider Academy**. "Slider A" is only the short form / logo mark. Say and show "Slider Academy" (logo: SLIDER / ACADEMY, button "FOLLOW SLIDER ACADEMY").
- End CTA with attitude: "Follow Slider Academy, or never PR again!" / "Follow Slider Academy, and own your race!" (vary it).
- Keep it snappy and fast-voiced, BUT every new part must feel like a new part: insert a ~0.4 s orange wipe with the part name (e.g. "PART 5 · MINDSET") + whoosh/hit between sections (`track-channel/sprint-engine/gapify.py`). Don't run sections together in one breath.

### Slider Academy feedback (Dec 11 2026)
- The channel is **SLIDER ACADEMY** ("Slider A" is only the short form). Logo, end button and voice always say "Slider Academy".
- End every video with a punchy call to action, e.g. "Follow Slider Academy, or never PR again!" / "...or get passed at the line!"
- Keep the fast, action-packed voice, BUT make every new part obvious: a spoken lead-in ("Step two!", "Type one!", "Phase two!", "Last step: the mindset!"), a short pause, a whoosh and hit, the beat dropping out, and a big orange break card with the part name. Never let a new part (like the mindset) blend into the sentence before it.
- Voice (Dec 11): the user found am_fenrir "weak". Use the pumped-up voice: Kokoro style blend 0.6 am_onyx + 0.4 am_fenrir, speed 1.32, natural finish only (NO doubler, NO pitch shift, NO short echoes: those sound robotic): light EQ, 3.5:1 compression, soft room (track-channel/sprint-engine/revoice.py).
- Music: the user prefers the block-start v2 soundtrack (140 bpm kick/hat/clap/bass, music2.py) over the pad version.
- APPROVED (Dec 11): "perfect, keep that for all Slider vids" — this natural deep hype voice + v2 soundtrack is the standard for EVERY Slider Academy video.

## Shorts per episode (user rule, Dec 2026)
- From now on make ONLY 2 Shorts per episode (the best 2), not 5–6, unless the user asks for more.
  This overrides the "5–6 Shorts" line in CHANNEL-RULES.md.

### Slider Academy retention data: Sub 22 video (Dec 19 2026, from the user's YouTube Studio) - APPLY TO EVERY FUTURE LONG VIDEO
- Stats after 1 day: 800 views (250 -> 600 -> 800, YouTube pushing it), 6K impressions, ~4% CTR, 10.5 h watch time.
- Retention: 76% at 0:30 (hook + math = good) -> 38% at 1:30 (curve science: studies, lanes, physics) -> 50% at 2:00 (the CURVE DRILL: "60-80 m on the bend at 95%, full rest") -> 38%/30% from 2:30 (reaction time + energy science, Spencer & Gastin) -> 50% at 5:20 (the end CHECKLIST recap).
- Lesson: viewers skip science/studies and jump to DRILLS and CHECKLISTS.
  1. Put the first real drill / how-to before 1:00.
  2. Science = one quick line ("studies show you're 2.3% slower on the curve"), then straight to what to do. No long study sections.
  3. Every part should end in something they can do at practice (drill, reps, cue).
  4. Keep the checklist recap at the end; it re-hooks people.
- (Dec 19 2026) User rule: every long video gets an END TEASER said early + reminded TWICE mid-video, paid off at the end. See CHANNEL-RULES.md.
- Long 3D renders: launch with the Bash tool's run_in_background (tracked job), NOT setsid/nohup. Untracked jobs die when the container restarts while the session is idle (lost 2 h on Sha'Carri, Dec 19). run.sh resumes from existing frames.
