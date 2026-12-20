# Dafter Quest: The Paperwork Pilot
Complete build plan: game design, realistic motion engine, UI, every asset prompt, audio, data, and the repo guide.
Tagline: Paperwork, conquered.
(“Dafter” comes from daftar, the Urdu word for an office.)
This document is written so anyone (you, a teammate, or an AI builder) can create the whole project from scratch. Four parts:
• Part A: Vision, the realism approach, quests, scenarios, characters, information design, visual design and the landing page.
• Part B: The realistic motion and animation engine, UI, audio and technical architecture.
• Part C: Every asset prompt (scenes, props, characters, animation sheets, UI, audio).
• Part D: The GitHub repo guide, content and verification rules, QA, timeline, launch and handoff.
PART A: VISION AND DESIGN
1. The One-Page Pitch
Every Pakistani family knows the feeling: a passport renewal, an ID card correction, a driving license, a birth registration. You are not sure which office, which window, which documents, which photocopies, which color of pen. Nobody explains it clearly.
Dafter Quest turns those errands into guided quests inside a living, animated, isometric Paperwork City. You choose a life event (for example “I just turned 18”), answer a few questions, and the city builds your personal route: which offices to visit, in which order, with which documents, and what typically goes wrong. You walk the route in the city, face funny “boss encounters” that teach you the common mistakes, and end with a stamped Completion Certificate and a printable checklist you can actually take to the office.
It is useful first and delightful second: a real helper for “the paperwork everyone hates” (the exact idea in the hackathon brief), dressed as a game so people want to open it and share it.
2. Who It Is For and Why It Wins
For my people: Pakistan and the Pakistani diaspora. Young people doing their first ID card, parents registering a newborn, overseas Pakistanis dealing with offices at home, freelancers filing their first tax return. Everyone else (the US-based SkyCastle team) gets the jokes and the logic, because every term is explained in plain English.
How it maps to the judging criteria in the hackathon PDF:
1.  Made for its people: it solves a real, universal pain point, and the humor comes from lived experience (the token number, the missing photocopy, “come tomorrow”).
2.  It works: one self-contained page, no backend, all content in data files. The checklists work offline once loaded.
3.  Easy to use: pick a life event, answer 3 to 5 questions, follow the route. No instructions needed. Every screen has one obvious action.
4.  Clear entry: “An animated city that turns Pakistan’s paperwork errands into quests, with a personal checklist at the end.”
5.  Crowd prize: the city is mesmerizing to watch, the jokes are made for screenshots, and “send this to your cousin who needs a passport” is a natural share.
3. The Realism Promise (and What It Honestly Means)
You asked for movement and animation that feels 100 percent realistic. In a browser, within a single page, the achievable goal is believable physical realism: things move the way real things move. True photorealism (a film-quality simulation) is not possible in a static page, so this plan makes the motion, lighting, crowds, weather and sound as physically grounded as possible, and uses a semi-realistic rendered look for the art so the motion and the pictures agree.
Six Realism Pillars guide every decision:
1.  Motion: weight, inertia and easing based on real timing. Nothing teleports, nothing moves at a constant robotic speed. People accelerate, decelerate, shuffle and turn. Objects have mass: paper flutters, stamps thud, files slide and settle.
2.  Crowds: people in the city are simulated agents with personal space, queue discipline, impatience, and small human behaviors (checking a phone, fanning with a file, shifting weight).
3.  Light: a consistent light source, soft contact shadows, window light shafts with floating dust, a color temperature that changes with the time of day, and believable indoor lighting (tube lights that flicker).
4.  Weather and environment: rain that beads and runs down glass, heat shimmer, monsoon puddles, power cuts with a generator kicking in, ceiling fans that wobble.
5.  Sound: spatial audio. A stamp sounds different near and far, a hall has reverb, a closed door muffles a conversation, an announcement echoes.
6.  Time: a believable office day (opening queue, mid-morning rush, lunch break, afternoon slump) that changes how the city behaves.
Part B turns each pillar into exact numbers, formulas and timings.
4. Scope Tiers
• Tier 1, MVP (2 to 3 days): 3 quests (first ID card, passport, driving license), 1 city district per quest drawn as illustrated scenes with animated overlays, the guide character, 8 NPC types with walk and idle animation, the queue simulation, 4 boss encounters, personal checklist export, ambient audio and 15 sound effects.
• Tier 2, Full (5 to 7 days): all 8 quests with variants, the full isometric city with free roam, 20+ NPC types, 10 bosses, random daily events, weather, day cycle, Document Wallet, achievements, spatial audio.
• Tier 3, Dream: a real-time 3D version with animated 3D characters (see Part B), Urdu and regional-language mode, voiced announcements, a “live wait-time” community board if a backend ever becomes available.
Because the game is data-driven, adding a quest later is writing a JSON file, not changing code.
5. The Player Journey
1.  Landing page: the city comes alive; the player presses “Start Your Quest”.
2.  Pick a life event: large illustrated cards (First ID card, Passport, Driving license, Newborn registration, Marriage registration, First tax return, Start a business, Electricity connection).
3.  Intake interview (30 seconds): the guide asks 3 to 5 quick questions (for example: new or renewal? lost anything? province? do you have a recent photo?). Answers choose the variant of the quest.
4.  Route reveal: an animated camera swoop across the city draws a glowing path from office to office, with numbered stops and a time estimate range.
5.  Walk the route: each stop is an interactive scene (queue, counter, form, photo, payment, bureaucratic twist).
6.  Encounters: at difficult points, a boss encounter teaches the typical mistake in a playful way.
7.  Result: a stamped certificate, a score card, and a printable checklist (PNG) with documents, steps, common mistakes and tips.
8.  Keep going: the Document Wallet stores the checklist state; players can pick another quest.
6. The Quests (8 Life Events)
All process details in the final game must be verified against official sources (see Part D). The entries below describe the design role and variants, not authoritative requirements.
Quest 1: First National ID Card (turning 18)
• District: ID Center. Core steps: gather documents, book or visit the center, queue, biometrics (fingerprints and photo), receive a receipt, track and collect.
• Variants: standard first card, missing parent documents, married person changing name, data correction, lost card replacement.
• Bosses: the Missing Photocopy Boss, the Wrong Spelling Boss, the Blurry Photo Boss.
Quest 2: Passport
• District: Passport Plaza. Core steps: documents, fee payment, application, biometrics, verification, delivery or collection.
• Variants: new, renewal, lost passport, urgent, minor child.
• Bosses: the Wrong Bank Challan Boss, the Expired Document Boss, the Photo Background Boss.
Quest 3: Driving License
• District: License Lane. Core steps: learner permit, medical or eligibility requirements, test, photo and biometrics, issuance.
• Variants: learner permit, regular license, renewal, international permit.
• Bosses: the Road Signs Trivia Boss, the Parallel Parking Boss (a real animated driving mini-moment).
Quest 4: Newborn Registration
• District: Registry Row. Core steps: birth record, registration, certificate, child’s record in the national system.
• Variants: newborn, late registration, born abroad.
• Bosses: the Late Fee Dragon, the Hospital Paper Boss.
Quest 5: Marriage Registration
• District: Registry Row. Core steps: the marriage contract, registration at the right office, the certificate.
• Variants: local, overseas, name change after marriage.
• Bosses: the Witness Signature Boss, the Spelling Duel Boss.
Quest 6: First Tax Return (freelancer or employee)
• District: Tax Tower. Core steps: register for a tax number, gather income records, file online, get acknowledgment.
• Variants: salaried, freelancer, small business.
• Bosses: the Website Is Down Boss, the Wrong Form Boss.
Quest 7: Register a Business
• District: Business Bazaar. Core steps: pick a structure, register the name, bank account, tax registration.
• Variants: sole proprietor, partnership, company.
• Bosses: the Name Taken Boss, the Stamp Paper Boss.
Quest 8: Electricity Connection
• District: Utility Hub. Core steps: application, site inspection, demand notice, payment, meter installation.
• Variants: home, shop, shifting address.
• Bosses: the Meter Mystery Boss, the Inspector Appointment Boss.
7. Interaction Types (How Steps Play)
Every step in a quest uses one of these reusable interactions, so the game is varied but the code stays small:
1.  Walk: the guide and the player’s avatar walk along the route with realistic motion (path following with acceleration and turning).
2.  Queue: a realistic queue mini-game. You take a token, join a queue, and wait while the display board counts. You choose which line to join, and the NPCs around you behave like real people (shuffling, chatting, fanning themselves). Waiting speeds up with a “skip ahead” button that shows a time-lapse of the hall.
3.  Counter: a talk-to-the-clerk scene. A dialog with realistic clerk gestures (typing, looking up, stamping, sliding paper). You choose what to say and show.
4.  Documents: a drag-and-drop folder. You pick the right documents from a stack (some are decoys or wrong versions) and arrange them. Correct choices slide in with a satisfying paper sound.
5.  Form: an interactive form with a pen that writes realistically. Tooltips explain every field. Mistakes get a funny red mark that teaches the correct way.
6.  Photo and Biometrics: a photo booth (white background rule, no glasses, face centered) and a fingerprint scanner mini-moment.
7.  Payment: choose the right place or method to pay, with a receipt that prints line by line.
8.  Boss encounter: a short animated duel with a paper monster that represents a typical mistake. You answer 2 to 3 questions or make 2 to 3 choices to defeat it. Each boss teaches one lesson.
9.  Twist event: a random real-life disruption (see section 10).
10.  Outcome: a stamped result screen with the next step.
8. The Characters
All characters are fictional.
• Munshi Mehboob (the guide): a kind older clerk with an ink-stained thumb, round glasses, a cardigan and a pen behind the ear. He walks with the player, comments with dry humor, and points out pitfalls. He is the face of the game.
• Filey (the pigeon): a pigeon with a tiny paper clip on its leg who flies ahead of the route and perches at the next stop. A cute animated indicator of direction.
• The Player Avatar: customizable (young man, young woman, older man, older woman) with a backpack and a folder.
• Clerks: a patient clerk, a strict clerk, a chatty clerk, a sleepy clerk (each with different gestures and dialog styles).
• Security guard: checks tokens, waves people in lines.
• Queue people (about 20 variants): uncle with a thermos, aunty with a big folder, college student with headphones, young mother with a toddler, laborer with a weathered bag, businessman on a phone, elder with a cane, teenager recording a video, a person fanning with a paper.
• The Shortcut Guy: a smooth talker who offers a “quick way” (a comedic warning that teaches people to avoid shady shortcuts and use the proper process).
• Photocopy shop owner: the hero of every queue, with a buzzing photocopier.
• The Bosses: 10 stylized paper monsters (see Part C).
9. The Information Layer (Why It Is Useful)
Every quest produces real, practical output:
• Personal checklist: documents to bring (originals and copies), forms to fill, fees to expect (shown as “check the official site for the current amount”), photos required, and the order of visits.
• Step-by-step route: the offices, what happens at each, and what to say.
• Common mistakes: the bosses, written as a plain list too.
• Typical time ranges: shown as honest ranges (“often a morning, sometimes more”) and flagged as typical, not guaranteed.
• Glossary: every term explained for non-Pakistani readers (attested copy, affidavit, stamp paper, token, challan, biometrics, domicile, union council, and so on).
• Office etiquette tips: dress, timing, queues, what to carry (pens, photocopies, cash, a folder, water).
• “Verified on” badges: every step shows the date its info was last verified, and the official source name.
• Disclaimer: the game is educational and not an official service. Always confirm with the official source before you go.
10. Random Twist Events (Replay Value and Realism)
Each visit can trigger a twist that changes the scene physically:
• Power cut: lights flicker and die, the fan slows down gradually, a generator coughs and starts, lights return in a warm dim tone.
• System is down: the display board freezes, people groan, the clerk taps the monitor, a wait begins.
• Lunch break: the shutter drops, the clerk leaves, a “Back in 30 minutes” sign swings; the queue sits on the floor.
• Rain: water pours down the windows, people crowd under the awning, umbrellas open, puddles form, thunder.
• Token machine out of paper: a repair gag.
• Photocopy shop queue: a side quest to get copies.
• VIP road closure: traffic jam outside, horns, a delayed arrival.
• Wrong window: you have been waiting in the wrong line (a gentle lesson in asking first).
• A kind stranger: someone shares a pen or a tip.
11. Scoring and Rewards
• Four meters: Patience (drops while waiting, refills with small kindnesses), Time (the clock of the day), Cash (fees and photocopies), Paperwork Points (correct choices).
• Stars (1 to 3): for each quest.
• Stamped Certificate: a beautiful printable certificate with the quest name, stars, and funny “rank” (Rookie Applicant, Queue Survivor, Paperwork Pilot, Grand Munshi).
• Unlocks: new avatar outfits, new guide jokes, a gold stamp.
• Achievements (30): First Token, Perfect Folder, No Wrong Window, Rain Survivor, Photocopy Hero, Boss Slayer, and so on.
12. Design Language
The look is “semi-realistic isometric city”: a high-quality rendered style with soft global illumination, physically plausible materials (painted metal, worn tiles, paper, glass), and slightly stylized proportions so people are friendly. Think of a premium architectural model city that happens to be full of life.
Principles:
• Consistent lighting: the light comes from the upper left at about 45 degrees, and every object casts a matching soft shadow.
• Dense detail: notice boards, hanging wires, stacked files, stickers on windows, wall stains, plastic chairs. The clutter is the character.
• Warm and human: a warm palette with realistic imperfections, never sterile.
• UI that fits the world: menus are paper, folders, tokens and stamps, not generic buttons.
Palette:
• City base: concrete #bdb5a8, sandstone #d8c3a0, faded green paint #7a9a82, office cream #efe6d2, ink blue #1f3a5f.
• Accents: stamp red #c1272d, folder yellow #f2b632, token orange #ee7b30, approval green #2e8b57.
• Light: morning cool #cfe3ff, noon neutral #fffaf0, afternoon amber #ffd9a0, dusk violet #7b6fa8.
Typography:
• Display: a slab or typewriter-inspired face (for example Zilla Slab or Courier Prime for stamped titles).
• Body: DM Sans. Handwritten notes: Caveat. Display board digits: a seven-segment style font (for example DSEG or a CSS-drawn segment display).
13. Landing Page: Full Specification
The landing page is a living city you can almost smell.
13.1 Hero
• Scene: an isometric view of a busy office compound under warm morning light. People queue in the courtyard, a ceiling fan turns visibly in a window, a rickshaw pulls up and drops a passenger, motorbikes weave through, a pigeon lands on a sign, steam rises from a chai vendor’s pot.
• Camera: a slow cinematic drift with depth-of-field blur on the foreground and subtle parallax with the mouse.
• Headline: “Paperwork, conquered.” with a rubber-stamp animation: the words slam down one by one with a soft thud and ink spread.
• Subline: “Pick a life event. Get your personal route, your checklist, and the funniest boss fights of your life.”
• Primary button: “Start Your Quest”, styled as a token ticket that prints out when hovered.
• Secondary: “See How It Works”.
• The token display board in the corner counts up to a number and calls “Now serving: Token 47” with a soft chime.
13.2 How It Works (3 animated steps)
1.  Pick (a stack of life-event cards fans out).
2.  Route (a glowing path draws across the city).
3.  Conquer (a stamp slams on a certificate).
13.3 Pick a Quest
Eight animated cards, each with a mini-looping scene (an ID card printing, a passport being stamped, a car reversing, a baby cot, wedding bangles, a calculator, a shop sign, a light bulb). On hover a short fact appears (“Most common mistake: ...”).
13.4 Meet Munshi and Filey
The guide walks into view, tips his glasses, and the pigeon flaps in. A short speech bubble introduces them.
13.5 The Boss Gallery
A grid of 10 boss portraits with silly names and a one-line lesson each. Four reveal on hover; the rest are shadowed.
13.6 What You’ll Walk Away With
An animated preview of the printable checklist and the Completion Certificate, flipping like a page.
13.7 Why It Exists
A short, warm message: paperwork should not be a mystery. Credit to Aijaz Shaikh, VibeFlow and SkyCastle. A clear disclaimer: not an official service, always verify with the official source.
13.8 FAQ and Final CTA
Five quick questions (Is this official? Is it free? Does it save my data? Can I print the checklist? How accurate is it?). Then a large “Start Your Quest” button.
13.9 Micro-Interactions
• Cursor: a tiny rubber stamp that presses on click.
• Buttons: press-in with a paper sound.
• Idle for 20 seconds: Munshi coughs politely and says “Shall we begin?”
• A top progress bar shaped like a queue of tiny people moving as you scroll.
PART B: THE REALISTIC MOTION ENGINE, UI, AUDIO AND TECH
14. Rendering Approach (Two Paths)
Path A (recommended): 2.5D isometric renderer on HTML Canvas. Pre-rendered isometric scenes and sprite-sheet characters, drawn in depth order with real-time lighting overlays, particles, and physics-driven motion. It runs on any phone, loads fast, and the art (AI-generated renders) matches the motion exactly. This is the plan used throughout this document.
Path B (stretch): real-time 3D with Three.js. The whole city as a 3D scene (low-poly buildings with baked lighting), animated 3D characters (glTF with real walk cycles), a perspective or orthographic isometric camera, real shadows. This gives the most physically correct motion, because animations come from real motion data, but it needs 3D models (AI 3D generators plus an auto-rigging service) and a larger load. Build Path A first. Only move to Path B if time allows and the 3D assets are ready.
Honest note: whichever path you use, the realism comes from the numbers below: accurate timings, physics, light and sound. Beautiful art with robotic motion feels fake; modest art with correct motion feels real.
15. Coordinate System, Scale and Depth Sorting
• World units: 1 meter = 48 world pixels at zoom 1. A person is about 1.7 m tall (about 82 px), a door 2.1 m, a counter 0.9 m, a ceiling 3.2 m.
• Isometric projection (2:1 dimetric): screen x = (wx - wy) * 0.5 * tileW, screen y = (wx + wy) * 0.25 * tileW - wz * zScale, with tileW = 96 px. The camera looks from the south, with a 30 degree ground slope.
• Depth sorting: sort drawables by (wx + wy), then by wz. Large objects (counters, benches) are split into slices so people can walk behind and in front correctly.
• Layers: (1) pre-rendered floor and wall background, (2) depth-sorted entities, (3) light and shadow pass, (4) particle and weather pass, (5) color grade, (6) UI.
• Camera zoom: 0.75x to 1.5x. Pixel-snap sprite positions only when stationary, to avoid shimmer, and use subpixel positions while moving for smooth motion.
16. Character Motion (Human-Accurate Numbers)
16.1 Locomotion
• Walking speed: adults 1.2 to 1.5 m/s (random per person, mean 1.35). Elders 0.8 to 1.0, children 1.0 to 1.2, hurried people up to 1.8.
• Stride: about 0.7 m per step; step frequency about 1.9 steps/s at 1.35 m/s. The walk cycle (8 frames for two steps) plays at a rate proportional to speed (playbackRate = speed / 1.35) so feet never slide on the floor.
• Acceleration and deceleration: maximum 1.4 m/s squared to start, 2.0 m/s squared to stop. People ease into the first step (a 2-frame lean forward) and settle at the stop (a small rebound).
• Turning: body turn rate up to 240 degrees per second, with the head turning first and the body following by about 120 ms.
• Footfalls: emit a footstep sound at each foot-plant frame (frames 0 and 4), with volume by distance, material (tile, concrete, gravel, wet tile) and shoe type (sandals slap, shoes click).
• Path following: characters follow waypoint paths with smoothing (Catmull-Rom), cutting corners the way real people do, and avoiding others by 0.4 to 0.6 m.
16.2 Idle micro-motions (always on)
• Breathing: chest and shoulder motion, 12 to 18 breaths per minute, amplitude about 1 px; faster for someone running late.
• Blinking: every 3 to 5 seconds (random), 120 to 180 ms long, occasionally a double blink.
• Weight shifts: every 6 to 12 seconds, a 400 to 700 ms transfer between legs.
• Head looks: glances toward noises or toward the counter, 300 to 600 ms.
• Fidgeting: adjusting glasses, scratching the neck, tapping a foot, re-folding papers, with random frequency.
16.3 Action animations (timings)
• Typing (clerk): 3 to 5 key presses per second with natural bursts and pauses, glance at the paper every few keystrokes.
• Writing: pen strokes 1.2 to 2 per second, a small hand drift along the line, the page slightly moving under the hand.
• Stamping: arm raise 220 ms (ease-out), down 90 ms (ease-in, accelerating), impact hold 60 ms with a tiny recoil of the whole body (1 px), lift 180 ms.
• Sliding a paper across the counter: initial speed 1.6 m/s, exponential decay with time constant 0.25 s so it glides, slows and stops; it rotates 1 to 3 degrees randomly.
• Handing over papers: arm extends 250 ms, brief pause, recipient reaches, exchange, both retract.
• Using a phone: thumb flick every 0.7 to 1.5 seconds, head bowed 15 degrees.
• Fanning with a file: 3 Hz oscillation, 25 degree arc, for 3 to 8 seconds, triggered by heat above a threshold.
• Checking a watch or wall clock: quick head tilt and glance, more frequent as waiting time grows.
• Sitting down or standing up: 700 ms with a slight pause and a small push from the knees.
• Arguing or chatting: hand gestures in 2 to 4 beat phrases, head nods, small body leans.
• Showing documents: holds the folder toward the clerk, opens, flips to the correct page, points.
16.4 Emotion and impatience
Each waiting person has an impatience value from 0 to 1 that rises with time. At low impatience they stand calmly. At medium they shift weight more, check the clock and sigh. At high they step out of line to look at the counter, talk to neighbors, and fan harder. When their token is called, they straighten and walk with sudden purpose. This makes the queue feel alive and gives the player a visible clue about the wait.
17. Crowd and Queue Simulation
17.1 Agent model
Every NPC is an agent with: position, velocity, desired speed, radius (0.25 m body, 0.5 m personal space), state, goal, impatience, appearance id, and an animation state machine.
Steering forces (each frame):
• Arrive: velocity toward the target, scaled down within a slowing radius of 1.0 m.
• Separation: push away from neighbors closer than 0.6 m, with force proportional to 1/distance squared.
• Obstacle avoidance: push away from walls, counters, railings using signed distance fields or simple rectangles.
• Queue following: target the spot 0.55 m behind the person ahead along the queue path (queues in crowded Pakistani halls are tight).
• Reaction delay: apply steering with a 150 to 300 ms lag to simulate human reaction time.
• Noise: small random lateral jitter (up to 3 cm) so lines look organic.
function steer(a, dt){
  let f = arrive(a, a.target, 1.0);
  f = add(f, scale(separation(a, neighbors, 0.6), 1.6));
  f = add(f, scale(avoidObstacles(a, walls), 2.0));
  f = limit(f, a.maxAccel);           // 1.4 m/s^2
  a.vel = limit(add(a.vel, scale(f, dt)), a.desiredSpeed);
  a.pos = add(a.pos, scale(a.vel, dt));
  a.speedFactor = length(a.vel) / 1.35;   // drives animation playback rate
}
17.2 The token and queue system
• Token machine: printing a ticket takes 1.4 seconds (the ticket emerges line by line with a mechanical sound). The token number increments globally.
• Display board: shows the "now serving" number for each counter. It updates when a clerk presses next: the previous digits fade with a short ghosting (80 ms), the new digits appear with a soft chime.
• Service time: each customer takes a random service time from a log-normal distribution (median 3 minutes of simulated time, some very quick, some very long) and the game compresses time so the player does not actually wait that long.
• Queue formation: agents choose the shortest queue with human error (30 percent choose a wrong or longer line), and some cut ahead politely.
• Time-lapse (fast forward): a button speeds the hall 8x. Characters move in a time-lapse blur, the light slides across the floor, the display board runs through numbers. It makes waiting watchable instead of boring.
• Realistic quirks: a person leaves the queue for chai and returns, a family keeps a place for a relative, a mild argument breaks out and a guard intervenes.
17.3 Appearance variety with few assets
To get 40+ unique-looking people from about 12 base sprite sets, use recolor masks: each sprite sheet has a companion mask (red channel = shirt, green = trousers, blue = headwear or scarf). At load time the engine tints the regions with random palettes from a curated list, and caches the result on offscreen canvases.
18. Objects, Machines and Physics
Every object that moves in a real office moves here with its real behavior:
• Ceiling fan: 3 blades, about 250 rpm at full speed (too fast to see individual blades at 60 fps, so draw a translucent rotating disc with two ghost blades at an aliased slow rotation and a subtle blur). Spin-up over 6 seconds (ease-in), spin-down over 20 seconds (exponential decay), wobble of 1.5 degrees at 0.8 Hz. The shadow of the blades sweeps across the floor.
• Tube lights: on switch-on they flicker (random on-off bursts of 40 to 120 ms for 0.4 s) before stabilizing, with a faint 100 Hz shimmer at very low amplitude.
• Rubber stamp: pad, then press, with ink spreading over 120 ms (radius 0 to 6 px, with slightly irregular edges), a slightly crooked angle each time (plus or minus 3 degrees), and a paper dent shadow.
• Paper: each sheet is a thin quad that can flutter in the fan breeze (small vertex-based wobble, amplitude 2 px, 1.5 Hz), curl at the corners when slid, and settle with a tiny bounce. Stacks have visible thickness.
• Printer and receipt printer: paper advances one text line every 120 ms with a stepper-motor tick; the ticket tears off with a snap.
• Photocopier: a light bar sweeps 1.2 seconds under a glass lid with a green glow bleeding at the edge; the copy emerges 1.5 seconds later, warm.
• Fingerprint scanner: a blue light line sweeps up and down while a ridge pattern builds; a beep and green tick when done.
• Camera for photos: a flash (a 60 ms bright pulse with lingering afterimage), a shutter click, and the image slides out of a small slot.
• Shutter and sliding window: rolls down with a bounce at the bottom and a clank, with a hanging sign swinging with damped oscillation.
• Doors: swing with slight overshoot and a latch click; glass doors reflect the sky with a moving reflection.
• Clocks: the second hand ticks with a tiny overshoot and settle; a wall clock may be a few minutes wrong (a running gag).
• Hanging objects (chains, keys, lanyards, garlands): simple pendulum or verlet rope physics reacting to walking people and the fan.
• Chai vendor: a pot with rolling boil bubbles, steam particles curling upward, a ladle that lifts a stream of milk tea.
• Vehicles outside: rickshaw suspension bounce on bumps (a damped spring), motorbikes lean in turns, buses sway, exhaust puffs, horns with Doppler pitch as they pass.
• Birds: a pigeon flap cycle at 6 to 8 Hz with a glide phase, landing with wings flared; startled by a loud noise.
19. Light, Shadow and Time of Day
• Key light: from the upper left. For hard daylight use a sun elevation of 50 degrees (noon) down to 20 degrees (late afternoon).
• Shadow length: L = height / tan(elevation). The shadow is a projected, flattened, blurred copy of each sprite (alpha mask) drawn on the floor in a direction opposite the light, with opacity 0.35 to 0.5 and a 4 to 6 px blur. A contact shadow (a tight dark ellipse under feet, 60 percent opacity) makes people feel grounded.
• Time-of-day color grade (multiply and overlay):
    ◦ 8 AM: cool, rgb(207,227,255), intensity 0.18.
    ◦ 11 AM: neutral bright, rgb(255,250,240), intensity 0.05.
    ◦ 2 PM: warm white, rgb(255,236,205), intensity 0.08.
    ◦ 5 PM: amber, rgb(255,205,150), intensity 0.20.
    ◦ 7 PM: dusk violet, rgb(123,111,168), intensity 0.30 plus interior lights switched on.
• Window light shafts: additive gradient polygons that slide slowly across the floor as the day passes, with dust motes drifting inside (Brownian motion at 3 to 8 px/s, brightness twinkling).
• Interior lighting: warm tube-light pools on counters, cooler fluorescent in corridors, a slight green tint on old fluorescents.
• Screens: a gentle blue flicker on computer monitors, a color pulse when a transaction completes.
• Cloud shadows: slow-moving soft dark patches across courtyards outdoors, driven by low-frequency noise.
• Reflections: glass doors and wet floors show a vertical mirrored, blurred, low-opacity copy of nearby sprites.
20. Weather and Event Choreography (Timelines)
20.1 Rain
• Streaks: 200 to 400 particles with length proportional to speed (about 7 m/s visual), slightly angled by wind. Splash rings on the ground expand 0 to 20 px in 600 ms while fading.
• Windows: droplets bead up; larger drops slide down with random acceleration and leave a trail, merging with others.
• Awning and gutters: a sheet of drips from the awning edge with a steady rhythm.
• People: open umbrellas (a 250 ms opening snap), jump over puddles, cluster at covered areas, wipe faces.
• Light: the grade shifts to a cool grey, shadows soften and nearly disappear, wet surfaces reflect.
• Sound: rain on tin roof, a distant thunder after a 1 to 4 second delay following a soft sky flash.
20.2 Power cut (millisecond timeline)
• t = 0 ms: a short hum dip, lights flicker (3 quick drops over 300 ms).
• t = 400 ms: lights go off (120 ms fade). The display board and monitors go dark. The AC hum cuts.
• t = 400 ms onward: the fan decelerates exponentially (time constant about 6 seconds).
• t = 1 s: the crowd murmur rises, a couple of phone flashlights switch on (small warm point lights with cone shadows).
• t = 8 to 12 s: a generator coughs twice, then settles to a steady hum. Lights ramp up over 1.5 seconds with a slightly warmer tone (2700 K) and a gentle flicker. The fan spins up again over 8 seconds. The board reboots with a test pattern.
20.3 System down
• The board freezes with a tiny glitch. The clerk taps the monitor, leans in, taps again. A sign flips to "System down". The queue groans (sound), some sit on the floor, a few leave. After 6 to 12 seconds (time-lapse) the board refreshes with a crisp beep.
20.4 Lunch break
• The clerk stands, stretches, the shutter rolls down with a bounce, a sign swings. The guard flips a sign. The queue relaxes into sitting poses. When the shutter rises again, everyone stands and reforms the line.
20.5 Heat
• Heat shimmer: a subtle sine-wave distortion over distant objects, stronger at noon. People fan themselves, wipe foreheads, and sip water.
21. Camera and Transitions
• Route reveal swoop: a Catmull-Rom spline through the stops, duration 3.5 s, easeInOutCubic, with a tiny roll (plus or minus 1.5 degrees) and a gentle zoom pulse at each stop.
• Focus transitions: when entering a counter scene, the camera pushes in over 700 ms while the surrounding area blurs (fake depth-of-field with blurred copies).
• Shake: short, decaying shake for impacts (stamp slam, boss hit) with amplitude 2 to 4 px and a 250 ms decay.
• Time-lapse: easing into 8x playback over 500 ms.
22. UI Motion
• Spring physics: stiffness 170, damping 22, mass 1 for panels, cards and buttons, so they slide, overshoot slightly and settle.
• Document cards: pick up with a slight scale (1.06) and rotation, follow the pointer with lag, drop with a paper-settle bounce.
• Stamp UI: buttons depress 3 px with a shadow shift; success stamps slam down with scale 1.6 to 1.0 in 140 ms and an ink splatter.
• Counters and numbers: roll like a mechanical counter.
• Check marks: drawn with a stroke animation (250 ms).
• Reduced motion: replace big movements with fades, stop camera drift, keep essential feedback.
23. Audio Engine (Spatial and Physical)
• Buses: master, ambience, crowd, SFX, voice (announcements and narration), music. A compressor on the master.
• Spatial sound: every sound source has a world position. Use a stereo panner driven by the horizontal offset from the camera center, and a gain curve that falls with distance (inverse, with a 3 m reference distance).
• Room reverb: a convolver with a generated impulse response: big hall RT60 about 1.8 s, small office about 0.4 s, outdoor about 0.1 s. Moving between spaces crossfades the reverb.
• Occlusion: sounds behind a closed door or wall pass through a low-pass filter (cutoff 800 Hz) and lose 6 dB.
• Crowd murmur: a looped bed whose volume scales with the number of nearby agents; occasional distinct voices (a laugh, a cough, a child) triggered at random.
• Public address: announcements go through a band-pass filter (400 to 3400 Hz) and a short slap-back echo for a convincing PA effect. Example: "Token number forty-seven, please proceed to counter three."
• Variation: every repeated sound (stamp, footstep, paper) has 3 to 5 variants chosen round-robin with random pitch variation of plus or minus 4 percent, to avoid the "machine gun" effect.
• Doppler: vehicles passing change pitch by playback-rate automation.
• Music: light, comic, lo-fi jazz and acoustic loops per district, quiet by default, ducking under dialog and announcements.
• Start rule: audio begins only after the first user click. A sound toggle is always visible.
24. Technical Stack and File Structure
Stack: plain HTML, CSS and vanilla JavaScript in one page; Canvas 2D for the city; DOM for UI; Web Audio API for sound; optional GSAP for UI timelines. No backend. All content is in JSON. Assets are served from the GitHub repo.
DafterQuest/
  README.md
  index.html
  data/
    quests/               (q01_first_id.json, q02_passport.json, ...)
    glossary.json
    bosses.json
    events.json
    achievements.json
    npcs.json
    manifest.json
  assets/
    brand/
    city/                 (districts, buildings, floors, walls)
    interiors/            (halls, counters, offices)
    props/                (machines, furniture, documents)
    characters/
      guide/              (munshi, filey)
      npc/                (sprite sheets + masks)
      bosses/
    ui/
    audio/
      ambience/ music/ sfx/ voice/
Engine modules: Loader (manifest and atlas loading with progress), Clock (fixed 60 Hz update, variable render), World (entities, spatial hash grid for neighbor queries), Renderer (layers, depth sort, lights), Animator (sprite state machines with speed-synced playback), Agents (steering and queue logic), Physics (springs, verlet ropes, paper), FX (particles, weather), Audio (buses, spatial, reverb), QuestRunner (step state machine), UI (DOM panels), Save (passport code), Share (checklist and certificate canvas export).
25. Quest Data Format (With Examples)
{ "id": "q02_passport", "title": "Get a Passport", "district": "passport_plaza",
  "verifiedOn": "YYYY-MM-DD", "sources": ["official site name"],
  "intake": [
    { "id": "type", "q": "Is this a new passport or a renewal?", "options": ["new","renewal","lost","urgent"] },
    { "id": "minor", "q": "Is the applicant under 18?", "options": ["yes","no"] } ],
  "steps": [
    { "id": "s1", "type": "documents", "where": "home",
      "title": "Gather your documents",
      "docs": [ { "id": "national_id", "label": "National ID card (original and copy)", "needs": { }, "verify": true },
                { "id": "old_passport", "label": "Old passport", "needs": { "type": ["renewal"] }, "verify": true } ],
      "decoys": [ "expired_id", "school_card" ],
      "tip": "Keep originals in one folder and copies in another." },
    { "id": "s2", "type": "queue", "where": "hall_a", "tokenType": "A", "service": "median_180s" },
    { "id": "s3", "type": "counter", "clerk": "strict", "dialog": "d_passport_counter" },
    { "id": "s4", "type": "boss", "boss": "wrong_challan" },
    { "id": "s5", "type": "biometrics", "where": "booth_2" } ],
  "mistakes": [ "m_blur_photo", "m_wrong_bank" ],
  "glossary": [ "challan", "attested", "biometrics" ],
  "outcome": { "stars": [60, 80, 95], "certificate": "cert_passport" } }
Rules for this data: every fee or time is stored as an "estimate" or "checkOfficial": true field, never as a hard promise. Every quest and step carries verifiedOn and sources.
Quest runner logic: read intake answers; filter steps and documents by needs; build the route; run steps in order; each step type maps to an interaction scene (section 7); results update the four meters; at the end build the checklist and certificate.
26. Save, Share and Export
• Passport code: a compact base64 string that stores completed quests, checklist ticks, achievements and avatar choices. localStorage is tried in try/catch as a convenience only.
• Checklist export: a canvas-drawn PNG (1080 x 1920) with the quest title, documents (with checkboxes), steps, common mistakes, tips, a "verified on" line and a disclaimer.
• Certificate export: a canvas-drawn PNG (1600 x 1131) with the stamped result, stars and funny rank.
• Share: Web Share API with fallback to copy-link.
27. Performance Budget
• Initial load under 6 MB (landing scene and logo). Each district loads on demand (about 8 to 12 MB).
• Agents: max 40 active agents on desktop, 24 on phones. Beyond the view, agents are simulated at a lower rate.
• Rendering: pre-render static backgrounds to offscreen canvases. Redraw only moving objects and lights. Cap devicePixelRatio at 2.
• Sprites: use texture atlases of 2048 x 2048. WebP for images. Lazy-load decorative assets.
• Particles: max about 400, auto-reduced when frame time exceeds 20 ms.
• Frame pacing: fixed 60 Hz simulation step with interpolation; pause when the tab is hidden.
• Target: 60 fps on a mid-range phone for district scenes, 30 fps acceptable on very low-end devices with a "Lite mode" automatically enabled.
28. Responsive Design and Accessibility
• Desktop: landscape city view with a side panel for checklist and route. Phone portrait: the city scene on top, the route and dialogs on a bottom sheet; touch targets 48 px.
• Keyboard: arrow keys to move the avatar, Enter to interact, number keys for choices.
• Reading comfort: text size slider, high-contrast mode, dyslexia-friendly font option.
• Reduced motion and flashing: no strobing (the power-cut flicker uses soft dips), reduced motion option disables camera drift, weather particles and time-lapse blur.
• Screen reader: semantic buttons, ARIA live regions for dialogs and results, text alternatives for the checklist.
• Language: English first; the glossary explains Urdu terms. A bilingual mode is a Tier 3 idea.
PART C: EVERY ASSET AND EVERY PROMPT
29. How to Use This Section
• Use an image tool that accepts reference images. Generate the master city painting first and use it as the style, lighting and perspective reference for everything else.
• Prepend the STYLE BLOCK and the ISO RULES to every scene and prop prompt.
• For transparent assets: generate on plain white (or flat green), remove the background, export WebP with alpha. Keep the same pixel scale (section 15: 1 m = 48 px at zoom 1) across all assets so sizes match.
• Name every file exactly as listed (lowercase, underscores).
• Safety rule for documents: every ID card, passport, form, receipt or certificate is fictional. Do not copy any real government emblem, seal, logo, barcode, number layout or security feature, and add a diagonal “SAMPLE” mark. Use the made-up republic “Dafter” for all designs.
• All people, offices and brands are fictional. No real logos or real people.
STYLE BLOCK
Semi-realistic isometric 3D-render look, soft global illumination, physically plausible materials (painted metal, worn tile, paper, glass, concrete), subtle ambient occlusion in corners, natural imperfections (stains, scuffs, peeling paint), warm lived-in South Asian public-office atmosphere, rich small details, slightly stylized friendly proportions, crisp edges, no text, no watermark, no real logos.
ISO RULES
True 2:1 dimetric isometric projection, camera looking from the south at a 30 degree downward angle, single key light from the upper left at 45 degrees casting soft shadows to the lower right, consistent scale, orthographic view with no perspective distortion, clean edges suitable for compositing.
30. The Master City Painting (reference)
city_master_ref.webp (3072 x 1728): “[STYLE BLOCK] [ISO RULES] An isometric view of a dense, busy Pakistani government-office district in warm morning light: a large cream-and-green office building with a wide front courtyard and a queue of people, a second building with a blue awning, a bank branch, a photocopy-and-photo shop crowded with customers, a chai stall with steam, a small mosque in the background, rickshaws and motorbikes in the street, plastic chairs and benches, hanging wires, signboards without text, trees with dusty leaves, pigeons on the roof, parked bicycles, paper litter, an awning over the entrance, ceiling fans visible through windows.”
31. District Scenes (8 districts, 3072 x 1728 each, with separate foreground and background layers)
For each district generate: <district>_base.webp (the full scene without people or vehicles), <district>_front.webp (transparent: only things that must pass in front of people, such as railings, awning edges, hanging wires, tree branches) and <district>_mask.png (a walkable-area map: white = walkable, black = blocked). Prompt pattern: “[STYLE BLOCK] [ISO RULES] [DESCRIPTION], no people, no vehicles, empty streets, ready for animated characters.”
1.  id_center: “A national-ID registration center: a long single-story building with a wide covered queue area, steel railings forming a snake queue, a guard booth, a token kiosk, a notice board, a small courtyard with a tree and benches, a nearby photocopy shop.”
2.  passport_plaza: “A modern-looking passport office complex with a glass entrance, a metal detector gate, a courtyard with a flag pole (generic fictional flag), a bank counter kiosk, a photography booth, and a car park.”
3.  license_lane: “A traffic-licensing compound: a testing track with painted lines and cones, a small office block, a driving test car, a sign-board area, shaded benches, a roadside tea stall.”
4.  registry_row: “A street of registry and record offices: three old colonial-style buildings with arched verandas, ceiling fans, typewriter shops, stamp-paper vendors on the pavement, a bustling lane.”
5.  tax_tower: “A tall modern tax office tower beside a smaller old annex, a courtyard with a fountain, security barriers, people on laptops on benches, a coffee cart.”
6.  business_bazaar: “A commercial street with lawyers’ offices, accountants’ signboards (blank), a company registration office, tiny shops, auto-rickshaws, hanging cables.”
7.  utility_hub: “An electricity company customer service complex with a long counter hall, a payment bank branch, a yard with meters and transformers, workers on ladders.”
8.  city_hub (the central map): “A central plaza connecting all districts, with a fountain, a clock tower, a bus stop, a chai stall, a message board (blank), and signposts (blank) pointing in 8 directions.”
Variants (grade overlays can mostly handle these, but generate base alternates for rain and night if possible): <district>_rain.webp (wet ground, darker, puddles) and <district>_dusk.webp (warm lights on).
32. Interiors (2560 x 1440, layered)
Each interior has _floor_wall.webp (the room shell), _fixtures.webp (counters, desks, partitions; transparent), _front.webp (occluding items such as pillars, rails, hanging fans; transparent) and _mask.png (walkable area). Prompt pattern: “[STYLE BLOCK] [ISO RULES] Interior of [ROOM], no people.”
• int_hall_a: a large waiting hall with rows of plastic and steel chairs, a token machine, a high ceiling with 6 fans, a big display board on the wall, 6 service counters behind glass with slots, a water cooler, notice boards.
• int_hall_b: a smaller waiting hall with a single long bench, an old wall clock, two windows, and a corner AC unit dripping water.
• int_counter_room: a close counter scene with a clerk’s desk behind a glass window, a slot for papers, stacks of files, an old monitor, a rubber stamp pad and a calendar.
• int_photo_booth: a white backdrop, a tripod camera, a ring light, a stool, a mirror.
• int_biometrics: a desk with a fingerprint scanner, a webcam and a monitor.
• int_bank_counter: a bank teller counter with a queue rail, a cash drawer, a stamp, a counting machine.
• int_officer_room: an official’s office with a big wooden desk, a leather chair, file cabinets, a ceiling fan, framed photos (blank).
• int_exam_room: a computer-based test room with 8 desks and screens.
• int_copy_shop: a cramped photocopy shop with two copiers, a laminating machine, a cutting board, shelves of stationery.
• int_registry_office: an old registry room with huge ledgers, wooden shelves, a ceiling fan, a typewriter.
33. Props (transparent, isometric, 48 px per meter)
Template: “[STYLE BLOCK] [ISO RULES] [OBJECT], single object, transparent background, soft contact shadow.” For animated props, generate separate parts (for example the fan body and blades) or frame sequences as noted.
Machines (animated):
• prop_fan_body.webp + prop_fan_blades.webp: ceiling fan, the blades as a separate image to rotate by code.
• prop_tubelight.webp + prop_tubelight_glow.webp.
• prop_token_machine.webp (plus prop_token_ticket.webp), prop_display_board.webp (an empty seven-segment display panel; digits drawn by code).
• prop_stamp_a.webp, prop_stamp_b.webp, prop_stamp_pad.webp, prop_ink_blot.webp.
• prop_photocopier_closed.webp, prop_photocopier_open.webp, prop_copy_lightbar.webp.
• prop_printer.webp, prop_receipt_printer.webp, prop_typewriter.webp, prop_old_monitor.webp, prop_keyboard.webp.
• prop_fingerprint_scanner.webp, prop_webcam.webp, prop_camera_tripod.webp, prop_ring_light.webp.
• prop_shutter_up.webp, prop_shutter_down.webp, prop_sliding_window.webp, prop_door_open.webp, prop_door_closed.webp.
• prop_clock_face.webp + prop_clock_hands.webp.
• prop_ac_unit.webp, prop_water_cooler.webp, prop_generator.webp.
Furniture and fixtures: plastic chair (4 colors), steel bench, long wooden bench, wooden desk, steel desk, file cabinet, shelf with ledgers, partition screen, railing segment (straight, corner, gate), rope stanchion, notice board (blank), water jug, dustbin, potted plant, umbrella stand, ceiling light, wall AC vent, cabinet fan, floor mat, mat with dust footprints, bicycle stand.
Paper and office items (each with a clean cutout): stack of files (3 heights), loose papers, a folder (closed, open), a clipboard, a pen, a pen jar, a glue bottle, a stapler, a paper clip, a rubber band bundle, a tea glass on a saucer, a chai flask, a briefcase, a plastic file folder.
Street props: rickshaw (parked and moving frames), motorbike, bicycle, small bus, car, tea stall, fruit cart, signboard stand, lamp post, hanging wire bundle, billboard (blank), pigeon (flying frames 6, perched, walking 4), stray dog (sleeping, walking), banyan tree, neem tree, puddle decals, rain splash sprite, smoke and steam puff sprites.
34. Characters and Animation Sheets
34.1 Directions, frames and layout
Isometric characters need 4 facing directions: SE, SW, NE, NW. Generate SE and NE, then mirror them horizontally to make SW and NW (save half the work, and left-right differences are not noticeable).
For each character, the animation set and frame counts are:
• idle: 4 frames (breathing loop). idle_alt: 4 frames (weight shift).
• walk: 8 frames (a full two-step cycle). run (hurried): 8 frames.
• talk: 6 frames (head and hand gestures). point: 4 frames.
• hand_over: 6 frames. hold_folder: 1 frame.
• phone: 4 frames. fan_paper: 6 frames. check_watch: 4 frames.
• sit_down: 5 frames, sit_idle: 4 frames, stand_up: 5 frames.
• react_happy: 6 frames, react_angry: 6 frames, react_sigh: 6 frames.
• (Clerks) type: 6 frames, write: 6 frames, stamp: 8 frames, slide_paper: 6 frames.
Sprite size: 192 x 256 px per frame (person about 82 px of body height at 1 m = 48 px, drawn at 2x for sharpness), arranged in a single sheet per animation and direction, with a shared pivot at the feet.
File names: char_<id>_<anim>_<dir>.webp (for example char_munshi_walk_se.webp) and recolor masks char_<id>_mask.png.
34.2 Three ways to produce the animation frames (choose one)
Option 1: AI image-to-video and frame extraction (fastest, recommended for you).
1.  Generate a turnaround sheet of the character (front, three-quarter, side, back) in a neutral pose on a flat green background.
2.  Use an image-to-video tool with the isometric three-quarter image as the first frame and a prompt such as: “The same character walking in place toward the camera-right in a smooth, natural, realistic walk cycle, stationary camera, flat green background, no camera movement, loops seamlessly, 24 fps, 2 seconds.” Repeat for each action (idle, talk, type, stamp, and so on).
3.  Extract frames (a free tool such as ffmpeg, or an online frame extractor), pick the 8 frames that form a clean loop, remove the green background, align feet to the same pivot, export WebP.
4.  For NE (facing away), repeat with the back three-quarter image.
Option 2: 3D pipeline (most realistic motion).
1.  Create or generate a 3D character (an AI 3D generator, or a free character base).
2.  Auto-rig and apply real motion-capture animations (a free auto-rigging service with a library of walk, idle, talk, type and stamp-like animations).
3.  Render in Blender with an isometric orthographic camera and a single key light matching the ISO RULES; render the frames for SE and NE at 192 x 256 with a transparent background.
4.  Export as sprite sheets. This gives true human motion, because it comes from real motion data.
Option 3: Cut-out puppet animation in code (no frame generation).
1.  Generate the character, then split it into parts (head, torso, upper arms, forearms, hands, upper legs, lower legs, feet) in an image editor.
2.  In code, animate the parts with a simple skeleton and spring physics (walk cycle from sine waves, arms swinging in counter-phase, head bob). This gives smooth motion at any frame rate and tiny file sizes, but needs careful part separation and a bit more code.
Recommendation: Option 1 for the guide and the main NPCs, Option 3 for the extra crowd (smaller, simpler), and Option 2 only if you have time for a stretch upgrade.
34.3 Character prompts
Use the prompt: “[STYLE BLOCK] [ISO RULES] Character turnaround sheet (front, three-quarter, side, back) of [CHARACTER], neutral standing pose, flat green background, full body, consistent proportions.”
• munshi (guide): “Munshi Mehboob, a kind older clerk in his 60s, slightly stooped, round gold glasses, a grey cardigan over a pale shirt, brown trousers, polished old shoes, a pen behind his ear, an ink-stained thumb, a worn leather satchel, warm tired smile.”
• filey (pigeon): “A friendly grey pigeon with an iridescent neck and a tiny silver paper clip on its leg.” Animations: fly (8 frames, wings up/down), glide (1), land (6), perched idle (4), walk (6), peck (4), coo (4).
• player_young_man, player_young_woman, player_older_man, player_older_woman: casual everyday clothes, a backpack, a folder in hand, friendly faces, individual hairstyles and one signature color each.
• clerk_patient: “A calm woman clerk in a pressed cotton outfit with a lanyard, spectacles on a chain, neat hair.”
• clerk_strict: “A stern man clerk with a thick mustache, a tucked-in shirt, a sharp ruler, a tidy desk.”
• clerk_chatty: “A cheerful, round clerk in a sweater vest who talks with his hands.”
• clerk_sleepy: “A sleepy clerk with heavy eyelids, a mug, hair slightly messy, a cardigan.”
• guard: “A security guard in a plain uniform with a cap, a whistle on a lanyard, a stick tucked under the arm, a calm expression.”
• queue_uncle: “An older man in a woolen waistcoat with a thermos and a folder under the arm, a patient scowl.”
• queue_aunty: “A middle-aged woman with a large folder, a shoulder bag, a scarf, assertive posture.”
• queue_student: “A college student in a hoodie with headphones around the neck, a backpack and a phone.”
• queue_mother: “A young mother with a toddler on her hip and a diaper bag, tired but cheerful.”
• queue_laborer: “A working man in a faded shirt with a cloth bundle and weathered hands.”
• queue_businessman: “A man in a crisp shirt with a leather bag, a phone on his ear, impatient energy.”
• queue_elder: “An elderly man with a walking stick and a traditional cap, slow and dignified.”
• queue_teen: “A teenager recording a video on a phone, headphones on, sneakers.”
• shortcut_guy: “A smooth talker with slicked hair, a leather jacket, sunglasses and a toothpick, a folder labelled with nothing, slightly shady grin.”
• copy_shop_owner: “A friendly shop owner in an apron with paper dust on his sleeves and a pen behind each ear.”
• chai_vendor: “A cheerful tea vendor with a towel on the shoulder, a kettle in hand.”
• driver_examiner: “An examiner in a uniform shirt with a clipboard and a whistle.”
• officer: “A senior official in a formal suit with reading glasses on his forehead.”
Animations to produce per character (not all are needed for every one): see section 34.1. Minimum per queue extra: idle, idle_alt, walk, phone, fan_paper, check_watch, sit_idle, react_sigh.
35. The Bosses (Paper Monsters)
Each boss is a stylized monster made of office objects, shown as a large character (512 x 512 px per frame) with these animations: idle (4 frames), attack (6), hurt (4), defeat (8), plus a portrait (768 x 768) for the gallery. Prompt: “[STYLE BLOCK] A large friendly-but-silly paper monster made of [OBJECTS], big expressive eyes, a speech-bubble silhouette, standing pose, transparent background.”
1.  boss_photocopy: a stack of loose copies with arms made of folded files and glasses made of staples.
2.  boss_wrong_stamp: a giant rubber stamp with a grumpy face and ink dripping from its base.
3.  boss_blurry_photo: a smeared photo print with a pixelated face.
4.  boss_wrong_spelling: a mound of letters in a jumble wearing a dunce cap made of a ruler.
5.  boss_challan: a long paper slip with a bank-stamp face and curling edges.
6.  boss_lunch_break: a huge sandwich-shaped shutter with a “back soon” tag.
7.  boss_system_down: a dusty old monitor with a spinning wheel on its screen and cables like tentacles.
8.  boss_late_fee: a coin-and-calendar dragon with a flaming ticker tape.
9.  boss_token_dragon: a serpent made of paper tokens with glowing digits for eyes.
10.  boss_wrong_window: a many-armed clerk silhouette made of shutters with a hundred small windows.
36. Documents and Paper Assets (all fictional, with a SAMPLE mark)
Documents (1200 x 800, flat front view, transparent or white): doc_id_card (a made-up ID card of the fictional Republic of Dafter with a placeholder face silhouette), doc_passport_cover (a plain dark green booklet with a generic emblem), doc_passport_page, doc_form_blank_a, doc_form_blank_b, doc_form_blank_c (forms with empty boxes and no real field text), doc_receipt, doc_challan_blank, doc_token, doc_photo_good, doc_photo_bad_blur, doc_photo_bad_glasses, doc_photo_bad_background, doc_certificate_frame (2400 x 1700, ornate border with an empty center), doc_checklist_bg (1080 x 1920, a clipboard and paper texture with empty lines), doc_birth_cert_blank, doc_marriage_cert_blank, doc_license_card, doc_tax_ack_blank.
Stamps (800 px, transparent, ink textured): stamp_approved (green), stamp_pending (orange), stamp_rejected (red), stamp_verified (blue), stamp_received, stamp_paid, stamp_urgent, stamp_original, stamp_attested, stamp_sample (diagonal “SAMPLE”), and the 3 star ratings.
37. UI and Brand Assets
• logo_dafter.webp (1600 x 800, transparent): “Logo for DAFTER QUEST, hand-stamped industrial letters in ink blue and stamp red on a paper tag with a small pigeon and a rubber stamp icon.” (The only image that may contain text.) logo_mark.webp, favicon.png (512), og_image.png (1200 x 630), loading_art.webp.
• ui_panel_paper.webp (1600 x 1000), ui_panel_folder.webp (a manila folder tab frame), ui_button_token.webp, ui_button_stamp.webp, ui_button_disabled.webp (600 x 180).
• ui_icon_sheet.webp (2048 x 1024, 8 x 4 grid): token, folder, stamp, pen, clock, coin, patience heart, star, check, cross, lock, map, route, queue, camera, fingerprint, document, bank, chai, rain, power plug, speed-up, pause, sound on, sound off, share, print, settings, info, glossary, wallet, certificate.
• ui_route_line.webp: a dotted glowing path texture (tileable). ui_pin_*.webp: numbered map pins (1 to 12).
• ui_meter_patience.webp, ui_meter_time.webp, ui_meter_cash.webp, ui_meter_points.webp (frames and fills).
• badges_sheet.webp (2048 x 1024): 30 achievement badges.
• avatar_choice_cards.webp, quest_cards.webp (8 illustrated life-event cards, 900 x 1200 each, with empty title areas).
• glossary_card.webp: a paper note-card frame.
38. Audio Prompts
Export as MP3 (128 kbps for ambience and music, 96 kbps for SFX). All music is instrumental and original.
38.1 Ambience (loops 30 to 60 seconds)
amb_hall_crowd (a large hall with distant murmur, coughs, shuffling, a baby fussing, echo), amb_hall_quiet (a few people, a fan humming), amb_office_small (clock ticking, keyboard, a fan), amb_street (traffic, horns, rickshaw engines, vendors), amb_courtyard (birds, light chatter, footsteps), amb_rain_roof, amb_rain_street, amb_thunder_distant, amb_generator (diesel generator hum), amb_ac_hum, amb_fan_hum, amb_night_street.
38.2 Sound effects
Office: sfx_stamp_01 to 03 (heavy rubber stamp thud), sfx_paper_slide, sfx_paper_shuffle, sfx_paper_stack_drop, sfx_pen_scratch, sfx_typing_loop, sfx_typewriter_bell, sfx_printer_run, sfx_receipt_print (line by line), sfx_token_print, sfx_ticket_tear, sfx_bell_ding (two-tone), sfx_copier_scan, sfx_copier_out, sfx_scanner_beep, sfx_camera_shutter, sfx_flash, sfx_drawer_open, sfx_shutter_down, sfx_shutter_up, sfx_chair_scrape, sfx_door_open, sfx_door_close, sfx_glass_slider, sfx_click_ui, sfx_success, sfx_fail, sfx_star, sfx_certificate_stamp.
People: sfx_footstep_tile_01 to 04, sfx_footstep_concrete_01 to 04, sfx_footstep_wet_01 to 04, sfx_sandals_slap, sfx_sigh_01 to 03, sfx_cough_01 to 03, sfx_laugh_short, sfx_crowd_groan, sfx_crowd_cheer_small, sfx_phone_buzz, sfx_phone_ring.
Events: sfx_power_cut (a hum dip then silence), sfx_generator_start (two coughs, then steady hum), sfx_board_beep, sfx_board_chime, sfx_thunder_close, sfx_umbrella_open, sfx_pigeon_flap, sfx_pigeon_coo, sfx_rickshaw_pass, sfx_motorbike_pass, sfx_horn_01 to 03, sfx_bus_pass, sfx_boss_roar_soft, sfx_boss_hit, sfx_boss_defeat.
38.3 Music (60 to 90 second seamless loops)
1.  music_title: “Upbeat, charming acoustic lo-fi jazz with a bass clarinet, brushed drums and a soft glockenspiel, 100 BPM, lightly comic.”
2.  music_id_center: “Light busy pizzicato strings and a ticking woodblock, bureaucratic comedy, 105 BPM.”
3.  music_passport: “Elegant smooth jazz with a piano and a muted trumpet, a little proud, 95 BPM.”
4.  music_license: “Driving rhythm with a funky bass and an electric guitar, road energy, 115 BPM.”
5.  music_registry: “Warm, nostalgic harmonium and soft tabla, gentle and homey, 80 BPM.”
6.  music_tax: “Tense but playful marimba and pizzicato with a ticking clock texture, 110 BPM.”
7.  music_business: “Optimistic acoustic guitar and hand claps, 108 BPM.”
8.  music_utility: “Quirky electric piano and a buzzing synth bass, 100 BPM.”
9.  music_boss: “Dramatic comedic battle theme with big drums, brass stabs and a fast pizzicato run, 140 BPM.”
10.  music_victory: “Triumphant short fanfare with brass and a stamping rhythm, 10 seconds.”
11.  music_waiting: “Slow, sleepy muzak-style loop with a soft vibraphone, funny elevator-music feel, 70 BPM.”
38.4 Voices (optional)
Announcements (public address style): “Token number forty-seven, please proceed to counter three.” / “Counter two is closed for lunch. Please use counter four.” / “The system is currently down. We apologize for the inconvenience.” / “Please keep your documents ready.” / “Please form a single line.” Generate with a neutral female and male announcer voice. Munshi Mehboob: a warm, dry, older male voice with short lines (about 60): greetings, encouragement, warnings and jokes. Clerks: short phrases (“Next!”, “Photocopy, please.”, “Come tomorrow.” as a running gag).
39. Asset Counts and Tiers
• Tier 1 (MVP): the master painting, 3 districts (id_center, passport_plaza, license_lane) with front layers and masks, 4 interiors, about 40 props, the guide and Filey (full animation sets), 4 clerks and 8 queue NPCs with 6 animations each, 4 bosses, key documents and stamps, brand and UI basics, 6 ambience beds, 30 SFX, 4 music tracks.
• Tier 2 (Full): everything in this section: about 850 files (images about 700, audio about 150).
• Tier 3: a Path B 3D version, voiced announcements, extra districts, seasonal variants.
PART D: REPO, CONTENT, QA, LAUNCH AND HANDOFF
40. Creating the GitHub Repo (Step by Step, No Command Line)
1.  Create the repo. Sign in to GitHub, click the + at the top right, choose New repository. Name it DafterQuest. Set it to Public (the game must load files without a login). Tick Add a README file. Click Create repository.
2.  Create the folders. Click Add file > Create new file, and type a path with slashes in the name box, for example assets/city/.gitkeep. GitHub creates folders automatically. Repeat for the folders in section 24 that you will use first.
3.  Prepare files before uploading.
    ◦ Convert images to WebP at quality 80 (Squoosh at squoosh.app or any batch converter); keep masks as PNG.
    ◦ Resize to the sizes in Part C. District scenes at 3072 px wide are the largest files.
    ◦ Keep each file under 2 MB (GitHub’s browser upload limit is 25 MB per file and 100 files per upload, but small files make a fast game).
    ◦ Lowercase names, underscores, no spaces or brackets.
    ◦ Pack sprite frames into sheets (one sheet per animation and direction) so the game loads 5 requests instead of 50.
4.  Upload in batches. Open the folder, click Add file > Upload files, drag up to about 50 files at a time, write a message like “Add id_center district”, click Commit changes. If a big upload stalls, split it into smaller batches (the same reason Rishta Aunty AI’s images were split into three folders).
5.  Verify. Open a file, click Raw, and confirm it displays. The URL looks like https://raw.githubusercontent.com/Aijaz101/DafterQuest/main/assets/brand/logo_dafter.webp.
6.  Base URL. The game uses one constant: const BASE = 'https://raw.githubusercontent.com/Aijaz101/DafterQuest/main/', with a jsDelivr backup (https://cdn.jsdelivr.net/gh/Aijaz101/DafterQuest@main/).
7.  Optional GitHub Pages. Settings > Pages > branch main, root folder > Save. The game then also lives at https://aijaz101.github.io/DafterQuest/, a handy backup if the hackathon platform restricts external assets.
8.  Add README.md and data/manifest.json (the list of every asset path, so the loader can preload and you can spot missing files).
README template
# Dafter Quest: The Paperwork Pilot
An animated city that turns paperwork errands into guided quests,
with a personal checklist at the end.

Play: <your live link>
Built solo by Aijaz Shaikh with VibeFlow for the SkyCastle "For My People" hackathon.

Not an official service. Always confirm requirements with the official source.

## Folders
assets/  images and audio
data/    quests, glossary, bosses (JSON)
index.html  the full game

## Credits
Art and audio generated with AI tools and edited by the author.
All characters, offices and documents are fictional.
41. Content Rules: Accuracy First
This project gives practical guidance about real government procedures, so accuracy is not optional.
• Verify every fact against the official source for that service (the agency’s own website or published guidelines) and one reputable second source. Record the source name and the date in each quest’s verifiedOn and sources.
• Never state a fee, deadline or document list as certain. Show “typical” ranges, mark fees as “check the official site for the current amount”, and state clearly which items vary by city, province or situation.
• Prefer process over numbers. Teach the order of steps, the purpose of each document, and the common mistakes. Those age slowly. Numbers change quickly.
• Date stamps in the interface: show “Verified on <date>” on every quest and step, and a visible disclaimer: “Educational guide. Not an official service. Confirm with the official source before you go.”
• Update plan: re-verify before launch and set a reminder to review monthly during the hackathon voting period. Add a “Report an error” link (a simple email or form link).
• No legal, medical or financial advice: the tax and business quests explain general steps and point to professionals and official sources.
• No guidance on shortcuts, bribery or forged documents. The Shortcut Guy exists only to teach players to avoid them.
• Privacy: the game never asks for real ID numbers, addresses or phone numbers. It stores only quest progress and checklist ticks in a passport code.
42. Writing Quotas and Templates
Quotas:
• Tier 1 (3 quests): about 10 steps per quest (30 total), 3 variants per quest, 12 boss dialogs, 60 glossary entries, 40 counter dialogs, 20 twist events with lines, 30 NPC chatter lines, 30 achievements text.
• Tier 2 (8 quests): 80 steps, 24 variants, 10 bosses with 3 questions each, 150 glossary entries, 100 counter dialogs, 40 twist events, 120 NPC chatter lines.
Quest step template:
QUEST / STEP: q02_passport / s3 (counter)
Where: Passport Plaza, hall A, counter 3
Why this step exists (1 sentence):
What the player must have: (documents)
What typically goes wrong: (1 to 3 items)
Clerk style: strict | patient | chatty | sleepy
Dialog (3 to 6 lines, with 2 to 3 player choices and consequences):
Tip card (1 sentence):
Verified on / source:
Boss template:
BOSS: boss_photocopy
Lesson: carry clear, complete copies of every document
Intro line (funny):
Q1 / choices / feedback:
Q2 / choices / feedback:
Q3 / choices / feedback:
Defeat line (funny):
Takeaway card (1 sentence, plain advice):
Style rules:
• Warm, dry, helpful humor. Laugh at the situation, never at the clerks, the applicants, or any group of people.
• Plain English. Explain every local term the first time (attested copy, affidavit, token, challan, domicile).
• Short lines: dialog lines under 18 words, tips under 25 words.
• Every funny moment must also teach something practical.
Worked example (boss encounter, safe and generic):
Boss: the Photocopy Pile. “Ahh, a fresh applicant! Do you have your copies? All of them? Clear? Not like the last person’s, which looked like a weather map?” Q1: “You are told to bring copies. What do you check?” (A) “That every page is readable and complete.” (correct) (B) “That the paper is a nice color.” (C) “Nothing. The clerk will fix it.” Takeaway card: “Check every copy before you queue. A blurry page can cost a whole day.”
43. Ethics, Legal and Cultural Care
• Respect: clerks, guards and applicants are portrayed with dignity. The jokes are about the system and the situations everyone shares.
• No real emblems or branding: all documents, signs and logos are fictional, so nothing can be mistaken for an official document or misused.
• Politics: nothing partisan. No named politicians, parties or real office-holders.
• No real people: all characters are fictional.
• Safety: the game gives no instructions for evading rules.
• Music and art: original or properly licensed only; AI-assisted and edited, with credit.
• Accessibility and inclusion: diverse characters (ages, genders, abilities, including a wheelchair user and a person with a cane), plain language, and a Lite mode for slow phones.
44. Quality Assurance
44.1 Functional
• Every quest can be completed in every variant without errors.
• The checklist export matches the answers (the right documents appear for the chosen variant).
• Documents drag and drop works on touch and mouse.
• The passport code saves and restores progress on a second device.
• All twist events trigger and clear correctly.
44.2 Realism QA (the motion checklist)
Test these in a short recording and fix every item that fails:
1.  No foot sliding: characters’ feet never slide on the floor at any speed.
2.  Acceleration: people ease into walking and ease to a stop; nobody changes speed instantly.
3.  Spacing: queue members keep about 0.5 to 0.7 m apart, nobody overlaps, nobody passes through walls.
4.  Depth order: characters pass correctly in front of and behind counters, pillars and railings.
5.  Shadows: every object has a matching shadow direction; people have contact shadows.
6.  Variation: no two neighbors look identical or move in sync (blink, breathe, fidget are randomized).
7.  Machines: fan spin-up and spin-down, stamp impact timing, and paper slide deceleration feel natural.
8.  Light: the time-of-day grade shifts smoothly, with no sudden jumps.
9.  Weather: rain streak speed, window droplets and puddle ripples look right at 60 fps.
10.  Sound: spatial panning matches positions, variations never repeat back to back, reverb changes between rooms.
11.  Power cut: the timeline in section 20.2 plays in order with no visual or audio glitches.
12.  Performance: steady 60 fps on a mid-range phone with 24 agents (or Lite mode activates).
44.3 Content
• Every fact has a source and a verified date. No typos. Every term is in the glossary. Text fits on small screens.
44.4 Accessibility and cross-browser
• Reduced motion works. Text size controls work. Keyboard controls work. Contrast is readable.
• Test on Chrome, Safari (iPhone), Firefox and an Android phone.
45. Timeline (Choose Your Plan)
3-day sprint (Tier 1)
• Day 1: generate the master painting, 3 district scenes with masks and front layers, 2 interiors, guide and 4 queue characters (animation sheets), key props; write quest 1.
• Day 2: build the engine (renderer, agents, queue, lights, audio), integrate assets, write quests 2 and 3, generate documents, stamps, UI and audio.
• Day 3: bosses, twist events, checklist and certificate export, realism QA, mobile test, launch.
7-day full plan (Tier 2)
• Day 1: master painting, 4 districts, interiors; guide animation sets.
• Day 2: remaining districts; NPC sheets; props; engine core (renderer, depth, lights).
• Day 3: agents and queue simulation; counter, form and document interactions; quests 1 to 3.
• Day 4: weather, power cut, time of day, audio engine; quests 4 to 6.
• Day 5: bosses (10), quests 7 and 8; export features; glossary.
• Day 6: realism QA, performance work, fact verification, accessibility.
• Day 7: polish, mobile pass, record the demo clip, launch.
46. Risks and Fallbacks
• Animation frames look inconsistent: use the same prompt and reference per character, regenerate outlier frames, and prefer short loops (8 frames). Use the puppet method (Option 3) for crowd members.
• Time runs short: cut districts and bosses, not the motion systems or the checklist. A smaller city that moves beautifully beats a huge static one.
• Facts go out of date: show dates, avoid numbers, add “Report an error”.
• Platform blocks external assets: embed key small assets as data URIs, or use GitHub Pages.
• Phones struggle: automatic Lite mode (fewer agents, no weather particles, lower resolution).
• Audio blocked: start only after the first click, show a visible sound button.
• GitHub upload issues: smaller batches, WebP, sprite sheets.
47. Launch Plan
1.  Final check: run the realism QA and content checks on phone and desktop.
2.  Capture: a 20 to 30 second screen recording (the hero scene, a queue with the board changing, the stamp slam, a rain or power-cut moment, a boss fight, the certificate), 4 screenshots, and a sample checklist.
3.  Post in #builds: link, who it is for, what it does, plus a question to invite reactions (“What’s the worst paperwork story you have?”).
4.  Engage: reply to every comment, add the funniest stories people share as new twist events during voting.
5.  Update: fix errors fast, re-verify facts, add one new twist or boss per day.
Draft announcement
Dafter Quest: paperwork, conquered. Pick a life event (first ID card, passport, driving license and more) and walk through a living, animated Paperwork City: queues that really move, fans that really spin, rain, power cuts, and boss fights against the Photocopy Pile. You finish with a stamped certificate and a printable checklist of exactly what to bring. Educational guide, not an official service. What’s your worst paperwork story? [link]
48. The Master Prompt for Your Coding Assistant
Paste this (together with this document and your repo URL) into an AI assistant:
Build the game “Dafter Quest” exactly as described in the attached plan. Deliver one complete index.html (HTML, CSS and vanilla JavaScript) that loads all quest content from JSON and all assets from the base URL I give you. Requirements: the animated landing page (section 13), a 2:1 isometric Canvas renderer with depth sorting and layered backgrounds (section 15), sprite animation with speed-synced walk cycles, idle micro-motions and action animations using the timings in section 16, the agent and queue simulation with steering, personal space, impatience and the token and display-board system (section 17), the object behaviors and physics in section 18, the lighting, shadow and time-of-day system (section 19), the weather and event timelines in section 20 (rain, power cut, system down, lunch break, heat), the camera and UI motion in sections 21 and 22, the spatial Web Audio engine with reverb, occlusion, round-robin variations and PA effects (section 23), the quest runner and data format (section 25), checklist and certificate PNG export and passport-code saving with a localStorage fallback in try/catch (section 26), the performance rules and automatic Lite mode (section 27), reduced-motion and accessibility support (section 28), a ?debug=1 panel, and graceful fallbacks (shapes and gradients) when any image or audio file fails to load. Keep all content fictional and add the visible disclaimer. Output the complete file, not snippets.
49. What to Send Me to Start Building
1.  The public repo URL once the Tier 1 assets are uploaded.
2.  Which tier you are building and the deadline.
3.  Any asset names that differ from this document.
4.  Your credit line (for example “Aijaz Shaikh”).
5.  Which animation option you chose for characters (1, 2 or 3), so the engine reads the right sheets.
6.  Whether I should draft all the quest content for you to verify against the official sources (I will write the structure, dialogs and jokes, and leave every fee, date and requirement marked “verify”).
Once I have these, I will write the engine, the landing page, all the data files, and the finished single-file game, with fallbacks so a missing asset never breaks the page.