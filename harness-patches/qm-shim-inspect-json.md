Answer QM main's JSON container-state inspect in the frontier docker shim
## What problem does this solve?

`scripts/frontier-harbor/qm-docker-shim.sh` answers `docker inspect` only in the form the QM pin (77024e79) asks for.

- The pin asks for `{{.State.Running}} {{.Image}}` and the shim answers `true sha256:harbor-task-container`.
- QM main asks for something else. At 3a305695, `containerState` in `src/sandbox/local-sandbox.ts` asks for `[{{json .State.Running}},{{json .Image}},{{json .HostConfig.CapDrop}}]` and reads the answer with `JSON.parse`. `ensureRunning` then refuses a sandbox whose `CapDrop` lacks `CAP_NET_RAW`.
- The shim gives the old answer to the new question. That answer is not JSON, so `containerState` throws `docker inspect <name> returned invalid container state` and QM cannot adopt the Harbor task container. I read this from the source at 3a305695 and the test below repeats the parse. I kept no real trial that shows the failure.

The change: `inspect` answers both forms. The JSON form names `CAP_NET_RAW`. The pinned form is unchanged byte for byte.

One thing for you to judge. The JSON answer is the shim speaking, not the container. Harbor starts the task container the same way for every harness, with Docker default capabilities, NET_RAW included. So QM believes raw sockets are off when they are not. The other choice is to drop NET_RAW on the task container for QM cells only, which makes QM run in a different container from the other harnesses. I took the first and wrote it down in the shim header and the README.

## Repro or failing test

`tests/frontier-harbor-qm-shim.test.ts` is new, keyless and needs no Docker.

- On main (3a2d62fe) with only the test added: 2 pass, 1 fail (`SyntaxError: JSON Parse error` in the JSON form case).
- On this branch: 3 pass.

By hand on main:

```sh
export HE_QM_SHIM_STATE=$(mktemp -d) HE_QM_SANDBOX_PORT=8080
sh scripts/frontier-harbor/qm-docker-shim.sh run -d --name c harbor-task
sh scripts/frontier-harbor/qm-docker-shim.sh inspect -f "[{{json .State.Running}},{{json .Image}},{{json .HostConfig.CapDrop}}]" c
# main:        true sha256:harbor-task-container
# this branch: [true,"sha256:harbor-task-container",["CAP_NET_RAW"]]
```

The two format strings in the test are the calls as the shim logged them in real trials (`qm-docker-shim-calls.log`): the pinned form at 77024e79, the JSON form at 3a305695 and 5efec128.

What a real run showed. I ran your 52 Terminal-Bench 2.1 tasks, 3 attempts each, on two `FrontierQm` subclasses with `QM_COMMIT` set to 3a305695 and 5efec128, on Opus 5.5, with a shim patch that prints the same answers as this one.

- 312 counted trials: 251 pass, 12 fail, 30 stopped by a model refusal, 19 agent timeouts.
- None of the 369 run records, retries included, names the shim or an unsupported docker command.
- Receipts: `sanity/full-ab/results/` on the `sanity/tb21-qm-gateway` branch of my fork.

What I did not run: a real trial at the pinned commit with the changed shim, and `qm-install-check.sh`.

## Consequence

- Who: anyone who runs a QM cell at a commit past the pin on the frontier Harbor path, through `FrontierQm.QM_COMMIT` or the next pin move.
- How: without the change QM cannot use the task container as its sandbox, so no command the agent runs reaches the container the verifier grades.

## Does this change any of these?

- [ ] Network calls (new hosts, new requests)
- [ ] Reads of environment variables or secrets
- [ ] CI workflows (`.github/`)
- [ ] Install scripts or Dockerfiles
- [ ] Dependencies (`package.json`, `bun.lock`, or any other lockfile)

None. The diff is one shell script, one README bullet and one test.

## Keyless checks run

- [x] `bun install --frozen-lockfile`
- [ ] `bun test tests/`: not the whole suite. I ran the new file and the 10 files that list the test directory or read the QM frontier scripts (`ci-shards`, `ci-tree-json`, `default-timeout`, `docs-only`, `run-tests`, `select-tests`, `test-map`, `pregate-runner`, `public-safety-core`, `frontier-harbor-qm-counted`): 114 pass, 0 fail. I started the whole suite and stopped it in phase 1: the harness-zero cases of `adapter-conformance` fail on my machine with HE-ZERO-008, because it has bun 1.4.5 and `pin.json` names 1.4.3. Every check on this list ran on bun 1.4.5.
- [x] `bunx tsc --noEmit`
- [x] `python3 scripts/check-links.py`
- [x] `bun runner/prereg/prereg.ts --public`
- [x] `bun scripts/seal-heldout.ts --check`

Also `bun scripts/public-safety/check.ts --base main --head HEAD`: `PUBLIC_SAFETY: ok`, keyless, no pack.
