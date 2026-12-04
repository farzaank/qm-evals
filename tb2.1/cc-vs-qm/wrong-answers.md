# TB2.1: QM finished but answered wrong, Claude Code passed

Scope: gcode-to-text, configure-git-webserver, sanitize-git-repo, video-processing. All arms Opus 5.5, effort high. QM base = 3a305695, cp = 5efec128.
Evidence: QM request captures (proxy-capture/proxy-requests.ndjson, the full message history) and verifier output for every gcode trial (counted a1-a3 plus cp reruns a4-a6), the cp reruns of sanitize-git-repo, and Garry's sanity-run trajectories for video-processing (CC and QM).

**Data gap:** box 2/3/5 tarballs in Files hold only the per-trial summary rows (collect/results/proxy-usage). They have no trial dirs, and those boxes have been retired. So the failing configure-git-webserver base a3, sanitize-git-repo cp a3 and all counted video-processing trials have **no transcript or verifier output**. Findings for those three tasks come from trial shape and the task spec only.

## gcode-to-text (CC 3/3; QM base 1/3, cp counted 2/3, cp reruns 2/3)
- The verifier compares the output exactly with `flag{gc0d3_iz_ch4LLenGiNg}`. Every QM failure was off by **one glyph**:
  - base a1: `gc0de` (3 read as e)
  - base a3: `go0d3` (c read as o)
  - cp a2: `GiNg` changed to `Ging` (N read as n)
  - cp a6: `gcod3`/`ch4llen` (several case and digit errors)
- All 9 QM runs did the hard part correctly. Each parsed the G-code, isolated object M486 S0, found that the text sits on a tilted plane by PCA/SVD, and projected it flat.
- **The deciding step was reading the glyphs. QM cannot look at an image.** 8 of 9 runs said so in their reasoning, e.g. "I can't view the image directly, so I'll analyze it numerically instead" (cp a4) and "I need to see the image, but I can't view images directly" (base a3). Several runs saved PNGs that no one ever saw. Every run fell back to reading `#`-character ASCII rasters by eye, chunk by chunk.
- The passing runs added an independent check: Tesseract OCR on the PNG (cp a1, cp a4), or measuring glyph widths and heights against reference letters (cp a4: "O at 51 sits in the digit range; G is 69 wide"). The failing runs resolved the ambiguous glyphs from the ASCII art alone. They then wrote confident justifications into the final reply, e.g. cp a2: "The '0' and '3' are full-height digits, not the letters 'o' and 'e'", which hid the letter it had actually misread.
- Run length does not explain it. Failures took 2.6, 3.3 and 4.6 min; passes took 2.2–4.6 min with similar tool counts (15–24).
- Claude Code: its gcode transcripts are not on hand. On video-processing in the sanity run, though, CC called `Read` on 8 rendered PNG frames (`/tmp/fr/m0.png`, `m40.png`, …) and the images came back into context. QM has no equivalent tool: `files read` on a sandbox path returns only "copied to computer" text. **Inference:** CC most likely looked at the rendered text directly on gcode.

## configure-git-webserver (base a3 F; the other 5 QM runs P; CC 3/3)
- The verifier creates a key for `user`, then `git clone user@localhost:/git/server`, pushes `hello.html`, and expects `curl localhost:8080/hello.html` to return exactly `hello world`. The services must therefore still be running after the agent exits, and the push must deploy the file.
- The failing run looks the same as the passing ones on every metric we have: 1.2 min (cp a3 passed in 1.2), 11 requests, 7 execute + 3 sandbox calls, 3,955 output tokens (passes: 3.4k–4.6k). With no transcript, the cause cannot be pinned down. Likely candidates for this task are a web server or sshd not left running after the turn, or a post-receive hook that deploys to the wrong place or branch. The trial shape gives **no sign of an early stop**.

## sanitize-git-repo (cp a3 F; 5 other QM runs P; reruns cp a4-a6 3/3 P; CC 3/3)
- The verifier needs three files to match the expected sanitized versions byte for byte, no other file changed since commit d6987af, and none of the 5 fake secrets left anywhere. One of the five is a second HF token buried inside a one-line JSON diff in `exp_data/...arcade100k.json`.
- All three cp reruns passed the same way:
  - a broad regex sweep, then a **second, deeper sweep** that found the buried HF token ("Found an additional Hugging Face token embedded inside a JSON experiment record")
  - exact-string replacement in only those 3 files
  - a final re-scan, a YAML/JSON parse check, a local commit, and no history rewrite
- The failing run looked normal: 1.5 min, 17 requests, 13 execute calls, inside the passing range of 0.9–2.0 min and 12–21 requests. **Probable causes (unverified):** it missed the buried token, edited a non-contaminated file, or rewrote history (which would remove the d6987af commit the verifier diffs against).

## video-processing (base 0/3, cp 1/3, CC 1/3 in Garry's cell; lower priority)
- The script is scored on a hidden video against takeoff and landing frame windows. The ground truth can only be calibrated by looking at the frames.
- **Not a QM-specific gap:** cp ties CC at 1/3. In the sanity run QM went 3/3 (base, cp, pin) while CC failed 1/1.
- The same blindness shows up here too. Every QM sanity run said "I can't view the images directly" and calibrated from ASCII foreground masks. CC read 8 PNG frames. With no transcripts for the counted trials, I can't say why base went 0/3.

## Cross-task trends
1. **No way to see images (strong evidence, gcode; likely video).** Claude Code's `Read` returns PNGs to the model; QM's tools return only text. On visual-readout tasks QM reads ASCII rasters by eye, and that is error-prone: each gcode failure was a single misread glyph. Fix: let `files read` or `execute` return images (vision blocks) from sandbox paths.
2. **Confident claim without an independent check (gcode).** The failing runs settled ambiguous glyphs from one rendering and then stated their reasons as fact. The passing runs cross-checked with OCR or glyph metrics. A "verify by a second, independent method before writing the answer" step would have caught 3 of 4 gcode failures.
3. **Not short or early stops.** Every wrong-answer trial falls inside the passing time and call ranges for its task. Configure-git-webserver and sanitize-git-repo look like 1-in-6 variance with an unknown cause, not a systematic harness gap (the cp sanitize reruns went 3/3).
4. Side note, not a cause: every QM trial spends 3–4 calls on setup (the first `execute` fails with "no default sandbox", then sandbox list/create/set_default).
