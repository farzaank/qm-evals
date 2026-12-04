Stacked on #4177.

Four changes toward parity with Claude Code on coding tasks, one commit each so they can be reviewed one at a time. 29 files, +439/-109.

## 1. Load the coding skill with the first code call, rewritten for task work
#### Why
In 156 Terminal-Bench trials of the coding pack, the agent never once opened the seeded `coding` skill. It sat in the skills index and was ignored. The skill also only covered changing code in a repository and opening a PR, while most of the lost points came from general task habits:
- tuning for nearly an hour without ever saving a passing answer;
- launching 30 minute jobs with no output and no timeout;
- checking an emulator only against a reference model the agent wrote itself, so a bug both shared passed.

#### What changes
- Auto-load. The first `code` call of a turn (read, edit, write, grep or find, success or failure) appends the `coding` skill to its result. It loads through the normal skill lookup (`tc.skill`), so an org that replaces the skill gets its own text, and one that removes it gets nothing. A failed lookup is logged through `swallowAs` and attaches nothing.
- Once per conversation until compaction. Before attaching the skill, or an AGENTS.md / CLAUDE.md from #4177, the code tool checks whether a tool result already in the model's context carries that exact text. If it does, it is not attached again. Each turn rebuilds the model context from the stored history, which starts from the summary after a compaction, so the next coding turn after a compaction gets a fresh copy. A changed AGENTS.md or skill no longer matches and is attached again. Before this, both were appended on every coding turn (about 800 tokens for the skill alone).
- Skill rewrite for task work generally: pin down what done means; deliverable first (save a passing answer to its final path, then improve, keep the last passing version); long jobs (time a small run first, run in the background, print progress, own timeout); independent checks (spec, existing reference or real data, never only checks built from your own understanding); the repo review and ship steps stay as the last section.
- Shorter skills index description.

#### Why "first code call" decides a coding turn
No classifier or setting; turns that never touch files pay nothing; it fires during exploration before the first edit; it reuses the #4177 hook. Trade-off: a turn that works only through `execute` never gets the skill. The skill name stays hard-coded: there is one caller, so a skill-declared auto-attach property would be an abstraction with one user.

#### Configuration and schema
None. Two fields on the in-memory per-turn tool context (`codingSkillShown`, `contextHas`). No settings, flags or stored shapes change.

#### Testing
- `test/code-tool.test.ts`: a failing first call carries the skill; a later call in the same turn does not; a new turn whose context still holds the skill and AGENTS.md gets neither; after the context is cleared (compaction) both come back. Fails on the parent.
- code-tool, skill-conformance, skills-seed, agent-tools, frontmatter tests pass locally (skills-seed "connector skills" test needs the connector SDK build and fails the same way on the parent); typecheck, eslint, oxlint, prettier pass.
- Not run on a live dev deployment.

## 2. Create the computer when a turn first needs it, and run commands under bash
Every Terminal-Bench run spent its first 4-6 tool calls (10-20 s) finding it had no default computer, creating one and setting it as default. And execute ran commands under plain sh, so bash-isms like `time` and `<(...)` failed.

#### What changes
- A person's turn whose first command or file operation has no sandbox_id, in a scope with no default, now creates a computer on the deployment's default provider and makes it the scope's default. A per-scope lock means two turns at once make only one. Bot turns keep the old refusal, because they cannot set a default.
- Which turns can now create a computer: any turn whose actor is a person rather than a bot, so interactive turns and the crons, webhooks and loops that run as their owner. Those turns were already told, in the sandbox tool description, to create a computer and set it as default when they needed one; that is now done for them. Which calls can trigger it: only the turn's non-eager computer opens, which are the calls that need a computer and failed with "no default computer" before: execute and code calls, background start and poll, file uploads and attachments from the computer, and reading a skill that ships files. The pre-turn warm-up and listing computers never create one.
- Why this trigger: before the turn, nothing distinguishes a coding turn from a chat turn, so creating the computer at turn start would make machines for chat-only turns. The first command without sandbox_id is the earliest certain signal. QM's existing warm-up before turns that already have a default is unchanged.
- Commands and background jobs run under bash when the computer has it, otherwise sh. The execute tool description now says so instead of telling the model to wrap bash syntax in `bash -c`. The command reaches the shell through a heredoc on fd 3 rather than `bash -c`, so large commands are not bound by the per-argument limit and stdin stays /dev/null. The seven identical per-provider script builders now share one `commandScript`.

#### Configuration and schema
No new settings. Default behavior change: a scope with no default gets one on first use, on the existing default provider. Schema unchanged.

#### Testing
- New tests: first execute with no default creates and uses a computer; bash vs sh fallback.
- Provider, process-session, exec-kill/timeout, routing, resources, code-tool, swarm-bot-computers and turn-sandbox-pool files pass locally on the stacked branch, except two that fail only on this E2B box and fail the same way on the parent (sprites git proxy auth env, managed-agents port 3129). Typecheck and lint pass.
- Checked by hand under dash: `time`, process substitution, 300 KB command, stdin EOF.
- No live provider end-to-end run.

## 3. Let code read show image files to the model as images
`code read` on a png, jpeg, gif or webp file now returns the image itself as an image block, with a one-line text header giving the type and size (for example "[plot.png: image/png image, 2400x400]"). Claude Code's Read tool does the same.

#### Why
On Terminal-Bench gcode-to-text, QM drew its answer to a PNG but could only check it as ASCII art, because its tools return text only. It got single letters wrong and lost the task in 3 trials.

#### How
- The file name decides the image path, through the existing `isVisionAttachment` check: exactly .png, .jpg, .jpeg, .gif and .webp (case-insensitive), the four formats the vision path and `sniffImageDimensions` handle. .svg maps to image/svg+xml, which is not in that set, so SVG and every other file still read as text.
- The bytes decide the type (a PNG named .jpg is sent as image/png). A file named like an image that is not one gets a clear error.
- Files over the existing 5 MB vision limit (`MAX_VISION_IMAGE_BYTES`) are refused with a message to shrink a copy and read that.
- Large images go through the existing `downscaleVisionImage` step; the header gives the shown size when shrunk.
- Same sha256 check as the edit path, via one shared helper.
- No runtime changes: the desktop tool already returns images in tool results; stored without data, they replay as "[image omitted from replay]" and are trimmed first when a request is too big.

#### Configuration and schema
None.

#### Testing
- `test/code-tool.test.ts` (PNG named .JPG, fake .png refused, over 5 MB refused) passes on the stacked branch; typecheck, eslint, oxlint, prettier clean.
- Live check: a 2400x400 PNG of "flag{Q7xK9-mW2pZ}" read through the real code read and sent as a tool_result to Opus via the model gateway; the model returned it exactly. That was a direct gateway call, not a full QM turn.

## 4. Show the agent the turn clock and cap waits to the time left
#### Why
7 Terminal-Bench timeouts came from QM never seeing a clock. The only time numbers in its context were the execute ceiling (300 s) and background TTL (30 min), so inside 750-900 s tasks it ran 300 s blocking commands and an 1800 s background job; 60-85% of the timed-out runs' time was inside single tool calls over 100 s.

#### What changes
QM already has a per-turn deadline, the turn wall clock (`turnWallClockMs` on POST /v1/turns and trigger specs, swarm `turnMs`, or `TURN_WALL_CLOCK_SEC`). Time left is read from the same floor-cap policy that enforces it.
- Tool results carry a short clock note (for example `[clock] 3 min elapsed this turn, 11 min left before it is stopped`), added only when its minute-granular text changes, on the newest tool result and saved with it, so replay is byte-identical and caching holds. With no deadline, the note starts after a minute.
- With a known deadline, execute timeouts and background poll waits are capped to the time left, and the result says so (`[exit 124 timed-out: capped to the 42s left this turn]`). Background job lifetimes are not capped, since jobs may be meant to outlive the turn; the clock note and the capped poll keep the agent from blocking on them.
- While a goal floor is still owed, no deadline is reported.

#### Configuration and schema
None. Eval harnesses should pass `turnWallClockMs` slightly under the task timeout. Schema unchanged.

#### Testing
- Typecheck and lint clean. agent-tools, goal, goal-tools, agent-run-*, replay, step-recorder, turn-retry-replay, steer-replay, background-tool-context, code-tool, session-human-replay, postgres-replay-dedupe pass on the stacked branch; the replay-fidelity test runs with a deadline and stays byte-identical.
- `test/agent-run-oneshot.test.ts` "oneShot routes configured models through the model gateway" fails locally on this box because of the local gateway environment; it fails the same way on #4177's head.
- Live Opus 5.5 in-process: a 300 s timeout was cut to 73 s at a 75 s deadline; at 150 s the model saw "1 min left" and changed plan. Not run on a live dev deployment.

## Wall of shame review report

Reviewed commit: `3ee7930321aacb8ce17547b2a2b53d47c679ca1e`

Triage on Haiku 5.5 over the full diff of all four commits; one fresh-context reviewer per relevant lens (Sonnet 5.5 for lenses marked reviewed on Sonnet, Opus 5.5 otherwise), each given the lens text, the diff, the full changed source files and the raw local test output. Over-testing is computed by CI (net test lines are below source lines). Earlier rounds on the separate branches led to these fixes: skill and AGENTS.md attach once per conversation until compaction (Token performance), the execute description no longer says to wrap bash syntax in `bash -c` (Token performance, Historylessness), census of which turns and calls create a computer and which file names take the image path (Category gate without census), and background job lifetimes are no longer capped to the turn (Arbitrary limits).

| Lens | Reviewer | Verdict | Score | Assessment |
|---|---|---|---|---|
| Overengineering | Opus 5.5 | Accept | 74/100 | Each of the four changes reuses existing machinery and adds no settings or stored shapes. Skill loading goes through 'tc.skill', computer creation through 'resources.create'/'setDefault' under an advisory lock, and image reads through 'isVisionAttachment'/'downscaleVisionImage'/'sniffImageDimensions'. The seven per-provider script builders collapse into one 'commandScript', which is net-negative there. Minor nit: superserve still hand-rolls its exports prefix instead of sharing 'commandScript' (its 'cd ... \|\| exit 1' differs), but at +439/-109 for four features this is restrained. |
| Band-aid fixes | Opus 5.5 | Request changes | 38/100 | Three of the four changes fix causes: the turn clock with capped timeouts, bash execution and auto-creating the default computer. Commit 1 does not. Its skill rewrite answers specific Terminal-Bench failures ('Deliverable first', 'Long jobs', 'Check against something independent') with English instructions, and holds only while the model reads and obeys them. It then forces that one skill into context through a hard-coded `CODING_SKILL = 'coding'` branch in the code tool, instead of asking why the skills index goes unread. It also dedupes attachments with `contextHas`, a substring search over every tool result. Smallest correction: drop or split out the incident-driven skill sections and the hard-coded auto-attach, keeping only what the clock and execution mechanisms enforce, and track attached guides and skills by identity rather than text matching. |
| Duplication | Opus 5.5 | Accept | 80/100 | The PR mostly removes duplication rather than adding it. The seven identical provider `run` script builders now share `commandScript`, the edit and image-read paths share `bytesScript`/`verifiedBytes`, and the turn clock reads time left from the existing floor-cap policy instead of keeping its own deadline. One copy remains: superserve still builds its own env-export string inline next to `inPreferredShell`. A small follow-up could add a `cd`-strictness option to `commandScript` so superserve can call it too. |
| Hand-rolling | Sonnet 5.5 | Accept | 90/100 | I found no hand-rolling concern. The PR mostly reuses what exists: `tc.skill` for the coding skill, `isVisionAttachment`, `downscaleVisionImage` and `sniffImageDimensions` for images, `resources.create`/`setDefault` with `advisoryLock` for the first-default computer, and `createFloorCapPolicy` for the clock. It also folds seven duplicated per-provider script builders into one `commandScript`. The base64-over-`execute` read in `readImage` copies the existing `readBytes` pattern, and `superserve-sandbox.ts` calls `inPreferredShell` directly instead of `commandScript`; both are minor and not worth blocking. |
| Non-durability | Sonnet 5.5 | Accept | 92/100 | No non-durability concern found. The new in-memory fields (`codingSkillShown`, `contextHas`, `turnClock`) are per-turn and are not used as a store. `contextHas` reads the session messages, which are rebuilt from stored history each turn, and the clock note is saved with the tool result so replay stays identical. Default-computer creation goes through `deps.advisoryLock` and the durable `resources.create` and `setDefault`, so two instances cannot both create one. A crash between `create` and `setDefault` could leave an orphan computer, but that is a small cleanup issue and not lost state. |
| Config-matrix expansion | Opus 5.5 | Accept | 80/100 | No env vars, settings, flags or schema are added. The seven duplicated per-provider script builders collapse into one 'commandScript', and creating the first default computer automatically removes the manual list/create/set_default dance. The new implicit branches ('command -v bash \|\| echo sh', the hard-coded 'coding' skill name, the bot-vs-person check reusing existing 'botActor') are small, environment-driven and documented, so there is no concrete config-matrix growth to block on. |
| Provider drift | Opus 5.5 | Accept | 80/100 | The bash-or-sh change goes through one shared helper, 'commandScript'/'inPreferredShell', in every provider 'run()' shown (agent37, aws, e2b, exec-sandbox-base, local, managed-agents, modal, porter, superserve). Background jobs pick up 'PREFERRED_SHELL' through the shared 'createExecProcessSessions', so all providers get the same shell contract. The first-default creation uses the provider-agnostic 'defaultBackend()', and nothing in the diff gives one provider different shell or lifecycle behavior, so this lens has no concrete concern. |
| God files | Opus 5.5 | Accept | 78/100 | The new responsibilities mostly get their own homes. The turn clock lives in 'turn-wall-clock.ts' and reaches tools through a separate 'withTurnClock' wrapper; the shell choice is consolidated into 'commandScript' in 'sandbox-env.ts', which removes seven duplicated builders; first-default creation sits in the existing turn-sandbox module. The already large 'runTurn' closure in 'agent-run.ts' gains only two small hooks ('contextHas', 'turnClock'), and 'code.ts' gains image reading and skill attach that belong to the code tool, so no file absorbs an unrelated domain. |
| Mismatched UI | Haiku 5.5 | Not relevant |  | No web or admin UI components are changed; only agent tools, sandbox code, docs and skills. |
| Over-indexing on YC | Haiku 5.5 | Not relevant |  | The diff adds generic coding guidance and sandbox behavior with no organization-specific customizations or YC references. |
| Regex | Haiku 5.5 | Not relevant |  | No new regex parsing of shell commands or text is introduced; the diff uses string building and existing sniffing helpers. |
| YC info leaking into public qm | Opus 5.5 | Accept | 92/100 | Nothing organization-specific leaks in the diff or the description. The rewritten 'coding' skill, the sandbox-resources doc text, the new tool descriptions and the test fixtures are all generic, with no YC names, internal deployments, private identities, screenshots or internal references. The only external references in the description are public benchmark names (Terminal-Bench) and a synthetic flag string, so no correction is needed under this lens. |
| Discarded error evidence | Sonnet 5.5 | Accept | 88/100 | I found no failure that is silently replaced or swallowed. The one new catch, the coding-skill lookup, goes through 'swallowAs' with a label, so the cause reaches the log. Failures in the first-default computer creation, image reads and timeout caps all surface with their original message or an explicit note such as 'capped to the 42s left'. |
| Arbitrary limits | Opus 5.5 | Accept | 88/100 | The diff adds no invented caps. The image read reuses the existing 'MAX_VISION_IMAGE_BYTES' vision limit and fails loudly with the size, the limit and a fix. The new execute and poll caps come from the turn's real wall-clock deadline and say so in the result ('capped to the Ns left this turn'), and background lifetimes are left uncapped. Moving commands to a heredoc on fd 3 removes a per-argument size bound rather than adding one. |
| Explaining-away UI | Haiku 5.5 | Not relevant |  | No user-facing composer, toast, or tooltip is changed to explain a refusal or reroute; the clock note is model-facing text. |
| Category gate without census | Opus 5.5 | Accept | 80/100 | The new gates come with an explicit census in the description. Auto-creating a default computer is gated on '!input.botActor' plus non-eager opens, and the description names who it catches: interactive turns and crons, webhooks and loops that run as their owner. It also names which calls fire it (execute, code, background start/poll, uploads, attachments, skills that ship files) and which never do (warm-up, list); the skill auto-load trigger is likewise enumerated per code action, so there is no unlisted category quietly widening. |
| Historylessness | Opus 5.5 | Accept | 88/100 | No historylessness concern: the PR adds no compatibility shims, dual paths or legacy string-matching. It collapses seven duplicated per-provider script builders into one `commandScript`, and it replaces the 'wrap bash-only syntax in bash -c' guidance outright rather than keeping both. The bash-or-sh fallback is runtime capability detection, and the bot-turn refusal is a current access rule; neither preserves an old shape. |
| Prod-like QA | Opus 5.5 | Request changes | 12/100 | None of the four behavior changes ran on a live dev deployment, and the PR says so: 'Not run on a live dev deployment', 'No live provider end-to-end run'. The bash/heredoc commandScript rewrite touches the exec path of all seven production providers (AWS microVM, Modal, E2B, Porter, etc.) but was checked only under local dash and fake-sprites/fake-microvm tests. The first-use default-computer creation (advisory lock, resources.create, setDefault) ran only through test fixtures. Before merge, the smallest correction is a real dev-deployment turn on the production default provider that covers four things: a scope with no default auto-creating its computer, a bash-only command and a background job running under the new heredoc wrapper, code read of a PNG reaching the model, and a capped execute under turnWallClockMs. |
| Performance | Opus 5.5 | Accept | 88/100 | No performance concern under this lens. The new work is bounded and does not add per-row store reads: one 'tc.skill' lookup per turn, an in-memory 'contextHas' scan only on a turn's first code call per guide, and the 'createDefault' lock and double resolve only when a scope has no default. The turn clock and poll caps reduce blocking rather than adding polling or serialization. |
| Token performance | Opus 5.5 | Accept | 80/100 | Token cost is handled carefully: the ~800-token coding skill and the AGENTS.md text are each attached once and then skipped while a tool result already in context carries them. The clock note is added only when its minute text changes and is saved on the tool result, and the replay-fidelity test confirms byte-identical prefixes, so caching holds. Image reads and the shorter skills index cost tokens only on demand. The only residue is a roughly 20-token clock note that can recur about once a minute on long turns, which is minor and acceptable. |

### Still open
- **Band-aid fixes (Request changes):** the reviewer objects to commit 1 as a whole: fixing lost points with skill text, attaching one hard-coded skill from the code tool, and deduping by matching the attached text in context. Keeping the hard-coded name is deliberate (one caller). Whether commit 1 stays in this PR or the objection is waived is a maintainer call.
- **Prod-like QA (Request changes):** none of the four changes has run on a live dev deployment or real provider end to end. That needs a dev deployment with real provider credentials and is not done here. Until then this check stays red.
