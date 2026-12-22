# Testing and Validation

Run every command from `shellback-studio/`. Follow the
[safe Bash skill](../../safe-bash-ucblogo/SKILL.md) for shell commands.

## Test layers

| Layer | Location | Covers |
| --- | --- | --- |
| Unit (Mocha, Chai, jsdom) | `test/*.test.ts` | validators, pure helpers, event detail shapes |
| Acceptance (TestCafe) | `tests/acceptance/*.testcafe.ts` | real-browser editing, focus, pointer, touch, drag, `aria-*`, computed style |
| Visual regression | `visual/` and `test/visual-baselines/` | reviewed screenshots of default, focused, editing, invalid, and mobile states |

## Commands

| Command | Purpose |
| --- | --- |
| `npm run test:unit` | build and run all unit tests |
| `npm run test:browser:row` | build and run the Ledger row TestCafe suite in headless Chrome |
| `npm run test:browser:atom` | build and run the atom TestCafe suite |
| `npm run test:visual` | capture screenshots and compare them with baselines |
| `npm run pages:build` | bundle and verify the self-contained demo site under `pages/demos/` |
| `npx eslint -- <files>` | lint only the changed files |
| `npx prettier --check -- <files>` | check formatting of only the changed files |

The browser scripts clean and rebuild `dist/` themselves. They use the demo
server at `http://127.0.0.1:8091` unless `TESTCAFE_APP_URL` is set; reuse an
existing preview server instead of starting another one, and do not stop a
server that another session owns. Do not run full `npm run lint`, because it
fails on prototype files under the untracked `plans/` directory.

## Writing acceptance tests

- Name cases with a stable ID and the behavior, such as
  `ROW-017 rejects a drop that would break either row`, and keep IDs sequential
  per suite.
- Wait for readiness with the helpers in `tests/acceptance/testcafe-helpers.ts`;
  never use fixed sleeps.
- Assert observable results: values, focus, `aria-*` attributes, data-state
  attributes, status text, and computed styles.
- Read button labels with `innerText`; `textContent` includes template
  whitespace.
- Simulate double-taps and touch drags with `ClientFunction` pointer events.
  Iterate DOM nodes with `for...of` inside `ClientFunction` callbacks.
- To observe a commit in the demo inspector, change a word to a different
  valid value, such as Logo `fd` to `forward`; an unchanged commit does not
  update the inspector.
- Update visual baselines only after reviewing the new screenshots, and commit
  them with the change that caused them.

## GitHub Pages

The TypeScript staging script mounts demos below a selected directory and
preserves every file outside that mount. `npm run pages:build` targets
`pages/demos/` and creates a temporary root link because the repository does
not have an application root yet. When the application exists, compile the
scripts and pass its output directory without `--root-index`:

```sh
npm run clean
npx tsc
node dist/scripts/build-pages.js --target ../app-site --mount demos
```

Do not copy demo output into the application root. The application owns the
root, while the staging script owns only `demos/`.

## Reporting and committing

- Report the browser and version, the scripts run, and the individual pass,
  fail, and skip counts. Skipped tests are not passes.
- Commit in the nested `shellback-studio` repository after each semantic block,
  staging files by name. Inspect `git diff --cached` before committing.

<!-- Co-authored by GitHub Copilot. Scope: Shellback Studio front-end workflow skill. Model and reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; no measured data or defensible estimation inputs available. -->
<!-- Co-authored-by GitHub Copilot. Scope: Shellback Studio GitHub Pages workflow. Model: mai-code-2; reasoning-effort setting unavailable. Energy (kWh) and CO2: unavailable; partial task elapsed time measured separately. -->
