# The Minecraft Farlands is Not Infinite
## Evidence-first filming script revision, 30 December
Private preproduction. This version adds tested native results, not a claim of recorded gameplay. The verified scene requires authenticated actual in-game frames or clearly labeled native data diagrams. No staged evidence presented as real. The original title remains locked; the video release remains held until the film's promised result is established and its cinematic footage passes QA.

### 00:00–00:28 | Introduce the contradiction
[Actual native Beta wide view if available: the formation continues beyond the visible distance. If footage unavailable, don't mock a game shot. Record this line only after the actual view.]
From here, I can see the side of the Farlands. But I can't see the end of it.
[Hold ambient sound, no loud intro.]
Something about this place has always bothered me.
If I keep going in the same direction, will I keep seeing this terrain?
Or will there eventually be a point where it changes again?

### 00:28–01:22 | Define exactly what the question means
[Same seed, coordinate method, exact build caption; one wide shot to explain scale, then shot of actual normal terrain.]
The old Farlands begin around a particular distance from the center of the world. In this version, I can go to two nearby places and find very different terrain.
[Original native slice diagram, first two panels only; avoid prematurely showing modern result.]
These are two adjacent chunks from the old terrain generator. Each diagram is a cross-section of sixteen block columns. They come from the same world seed.
At the first point, the surface is much closer to ordinary terrain.
Then, sixteen blocks farther along the same axis, a lot of it rises.
[Pause on the position label.]
But this only describes where the terrain changes. It doesn't tell me what happens after that.

### 01:22–02:25 | Follow the evidence beyond the beginning
[Native capture of three far sample points only if available; no fake long-distance travel; actual positions read back.]
To find out, I wanted to compare the same kind of measurement farther away. And I didn't want to rely on one particular seed.
[Original data diagram, reveal results one at a time. Actual two seeds, 216 raw 16×128×16 chunk arrays, independent repeat for seed 42. A data diagram isn't a world screenshot.]
I ran the old generator at a range of coordinates in two worlds. At several faraway points, it was still producing solid terrain, even well beyond the place where the Farlands began.
That didn't prove the whole formation kept going. These are separate points. But they did tell me that I hadn't found an empty world by simply following the generator farther.
I needed a different test.

### 02:25–03:42 | Distinguish what exists from what the game reads
[Actual historical world accessor vs raw generator. On-screen tiny legend distinguishes "native generator" from "native world block lookup". Use genuine visual if later obtained; else this is explicitly a diagram/technical test, not pretending to move in game. Show actual rows, not estimated values.]
There are two ways I can ask the game about a block.
I can ask what terrain the generator would produce at that location.
Or I can ask the world itself what block is there.
At ordinary coordinates, the two can agree. So I tried the same comparison at a much more distant place.
[At X=31,999,999 and X=32,000,000, use exact readback from receipt; do not imply visual proof without actual capture.]
The generator returned blocks at a point past the limit. The world lookup returned air.
[Silence, on-screen raw and accessor states, show exact coordinate.]
That was a very different kind of result.
The game was still capable of calculating terrain at that location. Its world lookup wasn't giving me that terrain.
In this old version, that means I need to distinguish what the generator can calculate from what the game exposes as its world.
[If explaining directional +Z vs +X asymmetry, precise native tested boundary: positive Z at 32,000,000 is included by accessor, whereas positive X at 32,000,000 is not. Avoid graph generalizing outside current evidence. Include only if essential to the story.]

### 03:42–04:22 | Change the experiment, explicitly
[New scene. Official modern pre-release experiment, separate version and fresh world. Native test uses official 26.3-pre-2, Farlands debug flag stated in label, not Beta footage reused. No claim that one is a direct continuation.]
But there was still something I hadn't answered.
This is a boundary in the old game's world lookup. It isn't necessarily the boundary of the formation itself.
So I tried a different experiment.
The modern pre-release build I was testing has an experimental way to bring back Farlands-like terrain.
I wanted to know whether the same kind of distortion could stop before the world lookup limit.

### 04:22–05:32 | Native modern geometry
[Native End ProtoChunk samples at X=12,560,000 and X=12,600,000, Z=0, seed 42. First show corresponding native diagrams, then actual captured client views only once validated, no false footage.]
In the End, the first sample contained thousands of solid block states in the noise-fill stage. It also contained empty space, so it wasn't a completely solid wall.
At this farther sample, the generator returned something different.
[Hold empty cross-section; show exact coordinates, stage label.]
There were no solid states anywhere in that sampled chunk at that stage.
That wasn't just a single empty block, or one strange vertical line.
But the End already contains empty space. So even this wasn't enough to say I'd found the end of the Farlands.

### 05:32–06:30 | True control, not a convenient effect
[Actual matched control region on same build, seed, dimension and axis. 04_PROOF_SCENE_32S, separately labeled debug states. Earlier base-column control supports preliminary comparison; region control receipt must be checked before narrating a whole-chunk result.]
The next comparison was one that I could repeat.
I used the same location in the same version and seed, with the experimental setting turned off.
[If same-coordinate base-column match only: say:] At the exact column I checked, the normal test returned solid blocks, even though the experimental column was empty.
[If matched actual native full-region proof becomes available: replace with exact measured region, solid counts and scope.]
That difference was present in the generator's output. It wasn't something I could explain away by changing how far the camera could see.
[Use only if actual camera comparison verifies; otherwise say “That result came from the native block data, not from a camera image.”]

### 06:30–07:30 | Resolve the precise question, conditional
[World feature bracket only if actual region plus visual evidence supports. If not, release HOLD under locked title. Use no scariness stinger.]
The original terrain gave me one kind of limit: a boundary in what the old world allowed its block lookup to see.
The modern experiment gave me another: a change in what the generator was producing.
Those aren't the same thing.
[If verified visually and across the agreed scope:] In this test, the formation itself ended within [measured bracket], before I reached the world's edge.
[If no verified bracket:] I could show that the generator returned no solid states at this sampled area. I could not show that every part of the formation ended here, or say where the final boundary lies.
[Stop with a conditional result only if title and evidence are aligned; otherwise continue testing before release.]

### 07:30–08:00 | Separate sequel question
[Actual distant landscape, clean ambient hold; not generated fantasy imagery.]
I thought I was looking for a place where the world stopped.
What I found was that the place where terrain is calculated, the place where it can be seen, and the place where the world lets you interact with it can be different.
So now there is another question.
If there is terrain beyond the Farlands, what happens when you actually try to go there?
[End on the new evidence-based question, never a fake unseen threat. Episode 2 is separate.]

### Insert after matched controls (06:10–06:55, adjust remaining timing)
[The modern experiment is now known not to support one universal monotonic cutoff. Show X=0, Z=-2,900,000 / -3,000,000, seed 1337, official debug noise-fill and exact solid counts. Current data: 0 versus 16,209 solid states; fluid remains at both. No live visual claim yet. Actual matched ordinary controls remain solid at both.]

"If I had stopped there, it would have been easy to say that all the terrain beyond one particular distance was empty.

But the result was different when I changed direction.

At this sample there were no solid blocks in the experimental noise-fill. At a farther point along the same axis, there were more than sixteen thousand.

That meant the change wasn't as simple as drawing a circle around a certain coordinate. The solid terrain could disappear from one measured place and be present again farther out.

The one thing I could establish in the old version was a limit in what the world lookup returned. The modern experiment had shown a very different kind of boundary, and not a single clean ending."

[If required title cannot be earned by direct scope and native footage after full tests, retain title HOLD. This genuine unexpected result must not be cut away to manufacture the planned answer. The user's sequel can examine the reappearance in depth.]
