# Research Findings: Preliminary WASM Upstream Integration Phase 2

**Status:** Partial
**Researched:** 2026-12-10 (UTC)
**Question:** What is the as-built effect of Phase 1, and what additional PR candidates remain for Phase 2 after excluding fixes already assigned to or completed in Phase 1?

**Scope and assumptions:** This pass used the host wrapper and upstream worktree read-only. It inspected the integration plans and trackers, public upstream PR metadata and CI status, the frozen `wasm` branch, and relevant native C files. It did not launch a build, run a test, add a commit, create or mutate a branch or PR, or implement a fix. The subagent mechanism was not available in this session, so the two requested research tracks were run directly.

> **Live reconciliation:** This report predates the live PR disposition. PR 301 is now merged, PR 293 is closed as superseded duplicate work, and PR 292 is restacked at `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a` with no termios commit or PR 293 dependency. The source findings and preliminary Phase 2 exclusions remain relevant, but live PR status is governed by the current PR tracker.

## Key Findings

1. **The as-built Phase 1 stack differs materially from the written stop-gated plan.** The original plan required PR 1 disposition before PR 2 and later PRs. PR 289 remains open, while PR 290 (makehelp) is already merged. PR 291 and PR 292 are open, PR 293 is closed as superseded, PR 301 is merged, and PR 295 through PR 299 remain open drafts. PR 289 is mergeable and CI-clean, but no upstream merge or Python/Pillow disposition was found in this pass. [E1-E7]

2. **Makehelp is complete rather than pending for the Phase 2 ledger.** PR 290 merged as upstream commit 24cb7201928635cebcec4aee1833e1f5212e83a0 after a narrow makehelp fix. It is the only established, merged legacy bug-fix PR in the current tracker. [E2, E8]

3. **Termios restoration belongs to Phase 1, not Phase 2.** PR 292 exposed that master had an unconditional `struct termio` implementation on Ubuntu while the configure system could detect `termios.h` but not `termio.h`, preventing a no-wx build. PR 301 merged the 20-line macro split in `term.c`, restoring `HAVE_TERMIOS_H` and keeping `HAVE_TERMIO_H` as a fallback. PR 293 was closed as superseded duplicate work. Because this defect was discovered and repaired within the Phase 1 native-terminal work, it is already accounted for as a Phase 1 source correction and must not be added to the Phase 2 PR list. [E9-E12]

4. **An ASAN memory defect remains a potential Phase 2 candidate.** PR 297 and PR 298 intentionally add terminal and wx ASAN CI and document a `mem.c:614` stack-buffer-overflow red gate. The source fix is not established as a separate PR by the existing evidence. This candidate is stronger than an audit-only suspicion because the expected red is setup-valid and target-specific, but it is not yet Phase 2-eligible without a source repair and identical red/green fixture. [E13-E14]

5. **Nographics has a credible, but incomplete, headless bug-fix candidate.** Upstream PR 247 describes a one-byte `record_buffer` overflow in graphics replay code, with a procedure movement crash as red evidence and a manual Koch/LLDB reproduction. A reviewer observed that `cs()` has a related write path, so the proposed fix should not be treated as complete until that surface is covered. The PR has not been merged and provides no repository-automated red/green fixture in the evidence reviewed here. [E15-E16]

6. **Several WASM snapshot fixes are not yet Phase 2 candidates.** The snapshot contains GC/ASAN work, an evaluator poisoned-node guard, keyp/getc fixes, and Web runtime/UI corrections. Their source regions, target effects, and red evidence are mixed. None should enter a legacy bug-fix PR merely because it has a commit subject containing "fix"; it requires hunk-level target and setup-valid evidence. [E17-E20]

7. **The upstream queue and tracker have been reconciled.** The tracker snapshot was dated 2026-12-08, but public PR metadata as of 2026-12-10 shows PR 301 merged, PR 293 closed, PR 292 restacked at `1bdeb3013d0b514fb9ab9ce50ab6408b4dd9bc9a`, PR 295 through PR 299 remaining drafts, PR 291 and PR 289 remaining open, and both PR 292 CI jobs passing. [E1-E7]

## Preliminary Phase 2 PR Candidates

| Candidate | Phase 2 status | Why it qualifies or does not yet qualify |
| --- | --- | --- |
| **Makehelp fixed-buffer overflow** | **Confirmed and already completed** | Setup-valid ASAN red/green evidence; merged as upstream PR 290. It is not an additional open PR candidate. |
| **Native nographics replay corruption** | **Potential candidate, blocked on automated reproduction** | Upstream PR 247 presents a setup-valid `--disable-wx` movement crash and manual Koch/LLDB evidence. The `cs()` write surface also needs coverage. Add only after a small automated red/green fixture and fresh native matrix evidence are available. |
| **ASAN `mem.c:614` stack-buffer-overflow** | **Potential candidate, blocked on source repair evidence** | PR 297/298 exposes a target-specific ASAN red gate. It qualifies only when the pointer/GC defect and smallest source fix are isolated, then demonstrated green with an identical fixture. |

No additional snapshot `Fix` commit currently qualifies merely from its subject or touched files. Web-only fixes, ASAN/GC infrastructure, build compatibility, general improvements, and fixes already covered by Phase 1 are excluded from this list.

## Evidence Ledger

| ID | Finding | Type | Confidence and basis | Source and date | Planning relevance |
| --- | --- | --- | --- | --- | --- |
| E1 | PR 289 is open, mergeable/CLEAN, and CI-green, with no merge disposition recorded. | Documented fact | High; public PR metadata and current status check | [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289), checked 2026-12-10 | Gate for Phase 1 Python/Pillow continuation and Phase 2 sequencing. |
| E2 | PR 290 made the makehelp fix and merged as 24cb7201928635cebcec4aee1833e1f5212e83a0. | Documented fact | High; public merge metadata and commit | [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290), [merge commit](https://github.com/jrincayc/ucblogo-code/commit/24cb7201928635cebcec4aee1833e1f5212e83a0), 2026-12-10 | Makehelp should be accounted for as complete. |
| E3 | PR 291 is open and mergeable/CLEAN with a Python grader and live green CI. | Documented fact | High; public PR and CI metadata | [PR 291](https://github.com/jrincayc/ucblogo-code/pull/291), checked 2026-12-10 | Python policy remains subordinate to PR 289. |
| E4 | PR 292 is open and depends on/contains restacking work for the terminal and test stack. | Documented fact | High; public PR metadata | [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292), checked 2026-12-10 | Restack state affects the source-termios defect boundary. |
| E5 | PR 293 was closed as superseded; PR 301 merged the termios source repair. | Documented fact | High; public PR metadata and live CI | [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293), [PR 301](https://github.com/jrincayc/ucblogo-code/pull/301), checked 2026-12-10 | Phase 1 source correction; excluded from the additional Phase 2 PR list. |
| E6 | PR 295 through PR 299 are open drafts. | Documented fact | High; public PR metadata | [PR 295](https://github.com/jrincayc/ucblogo-code/pull/295), [PR 296](https://github.com/jrincayc/ucblogo-code/pull/296), [PR 297](https://github.com/jrincayc/ucblogo-code/pull/297), [PR 298](https://github.com/jrincayc/ucblogo-code/pull/298), [PR 299](https://github.com/jrincayc/ucblogo-code/pull/299), checked 2026-12-10 | Phase 1 stack remains active but not merge-ready. |
| E7 | PR 212 remains open and CI-clean; it carries historical ASAN and PR 283 work. | Documented fact | High; public PR metadata | [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212), checked 2026-12-10 | ASAN integration disposition is separate from ordinary Phase 2 defects. |
| E8 | The tracker records makehelp as merged and lists an 84-point complete / 460-point remaining estimate. | Documented fact | High; workspace tracker evidence | [WASM PR tracker](/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-integration-pr-tracker.md), 2026-12-08 | Planning baseline is stale for PR state as of 2026-12-10. |
| E9 | PR 292 exposed a setup-valid no-wx Ubuntu compile defect; the wx sibling was green in the relevant red run. | Documented fact | High; public CI run and jobs API agree | [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292), [run 47847853086](https://github.com/jrincayc/ucblogo-code/actions/runs/47847853086), 2026-12-07 | Supplies a target-specific defect boundary, not a Logo suite failure. |
| E10 | PR 293 restores termios/termio branches in `term.c`, with a 20-line, source-only diff. | Documented fact | High; public PR metadata and diff summary | [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293), checked 2026-12-10 | Phase 1 implementation correction, not an additional Phase 2 PR. |
| E11 | `configure.ac` checks both terminal header families and no-wx builds select `term.c`. | Direct observation | High; exact source/configuration | [`configure.ac`](/home/jeff/ucblogo-copilot/ucblogo-code/configure.ac), [`Makefile.am`](/home/jeff/ucblogo-copilot/ucblogo-code/Makefile.am), [`term.c`](/home/jeff/ucblogo-copilot/ucblogo-code/term.c), checked 2026-12-10 | Defines the source/configuration invariant. |
| E12 | Legacy `termio.h` only and charmode/PTY behavior remain less well evidenced than the Ubuntu termios compile defect. | Inference | Medium; mint and CI evidence are environment-distinct | [NCR 39 consolidation](/home/jeff/ucblogo-copilot/docs/research/ncr39-consolidated-test-plan-2026-12-08.md), 2026-12-08 | A separate fixture is needed before broad compatibility claims. |
| E13 | PR 297 documents an ASAN terminal stack-buffer-overflow at `mem.c:614`; PR 298 describes the same red gate for wx. | Documented fact | High; public PR descriptions | [PR 297](https://github.com/jrincayc/ucblogo-code/pull/297), [PR 298](https://github.com/jrincayc/ucblogo-code/pull/298), checked 2026-12-10 | The defect has a potential PR boundary, but source repair is absent. |
| E14 | No separate green-fix commit or PR for `mem.c:614` was found in this pass. | Direct observation | High; PR and branch inventory | Open PR list and upstream worktree, 2026-12-10 | Do not add it to Phase 2 as complete or as a bundled ASAN CI change. |
| E15 | PR 247 claims a 1-byte nographics `record_buffer` overflow corrupts interpreter state and provides manual Koch/LLDB evidence. | Documented fact | Medium; descriptive report, manual reproduction, and no automated repository fixture in evidence reviewed | [PR 247](https://github.com/jrincayc/ucblogo-code/pull/247), 2026-12-10 | High-value native no-graphics candidate if reproduced against current setup. |
| E16 | A reviewer noted that `cs()` can write to the same record buffer. | Documented fact | High; reviewer comment | [PR 247 reviewer comment](https://github.com/jrincayc/ucblogo-code/pull/247#issuecomment-3311842396), 2026-08-30 | The nographics fix lacks complete surface coverage until that path is considered. |
| E17 | The frozen snapshot contains a makehelp fixed-buffer fix at commit 7c385db. | Documented fact | High; Git history and source diff | Frozen snapshot commit `7c385db`, 2026-12-10 | Confirms upstream PR 290 was backported from or equivalent to snapshot inventory. |
| E18 | Snapshot commits include fake-stack marking, ASAN poisoning, and GC-race/change work in `mem.c`, `eval.c`, and `globals.h`. | Documented fact | High; snapshot Git history | Frozen `wasm` commit set, checked 2026-12-10 | ASAN/GC work belongs in the separate accepted integration/Phase 4 boundary unless a fresh defect is isolated. |
| E19 | Snapshot fixes include keyp and non-Wasm getc changes spanning native C and Web bridge/UI files. | Documented fact | Medium; commit subjects and touched paths | Frozen snapshot commits `5c7c865` and `1df726a`, checked 2026-12-10 | Mixed target work needs hunk splitting and setup-valid native red evidence. |
| E20 | Several snapshot `Fix` subjects are Web graphics, events, UI, persistence, or build corrections rather than legacy native Logo defects. | Inference | Medium; commit subjects and touched-path inventory | Frozen `wasm` Git history, checked 2026-12-10 | These belong to later Web/runtime phases unless they reveal a shared native invariant. |

## Options and Trade-offs

- **Option A: keep ASAN CI PR 297/298 red until a separate source fix is established.** This retains setup-valid infrastructure evidence and avoids bundling an unverified memory repair with CI. The trade-off is longer expected-red queue state and more PR dependencies.
- **Option B: treat nographics PR 247 as a new candidate only after setup-valid reproduction and automated red/green coverage.** This would support upstream review but add test work, clarify the `cs()` surface, and avoid silently reinterpreting manual evidence as a completed regression.
- **Option C: close the preliminary Phase 2 inventory with makehelp only.** This is the narrowest evidence-based result, but it leaves PR 247 and `mem.c:614` as unresolved defect leads rather than numbered PR candidates.

No option is selected by this report.

## Conflicts and Counterevidence

- PR 290 was merged out of the planned PR order, so the stop-gated plan and the as-built tracker disagree about the point at which makehelp implementation was permitted.
- PR 293 is a defect correction discovered by Phase 1, but it is not an additional Phase 2 bug PR.
- PR 297/298 are expected-red ASAN PRs, not evidence that any ASAN source fix is complete.
- PR 247 is a strong candidate but has a known additional `cs()` write surface and no automated red/green fixture in the evidence reviewed.
- The tracker has stale 2026-12-08 status fields relative to 2026-12-10 PR head and CI activity.

## Constraints and Dependencies

- The upstream PR 289 disposition is the explicit Python/Pillow policy gate.
- Termios restoration is excluded from additional Phase 2 scope and remains dependent on its Phase 1 PR/restack identity.
- Legacy bug fixes require setup-valid red evidence and green native evidence; Web-only corrections do not satisfy that gate.
- ASAN/GC work has a separate accepted upstream boundary through PR 212 and should not be silently folded into a general bug-fix PR.
- The frozen snapshot is static inventory, not a continuing source of commits or reconciliation.

## Unknowns and Unverified Items

- Whether upstream has accepted, rejected, or deferred the native Python/Pillow policy remains unknown.
- Whether PR 292 is fully rebased onto merged PR 291/master remains the remaining Phase 1 restack question; PR 293 is closed and is not mergeable work.
- Whether PR 297/298 red evidence corresponds to the same source line and defect after live restacks remains unknown.
- Whether the nographics PR 247 reproduces setup-validly on current master and whether `cs()` is the only incomplete write surface remain unknown.
- Snapshot commit `b2b6943` needs setup-valid legacy reproduction or classification with upstream ASAN/GC work.
- No browser, native build, ASAN, or UnitTests run was performed in this research pass.

## Search Coverage and Limitations

The pass searched the integration plans, PR tracker, frozen snapshot commit history, open upstream PR metadata, current native C source/configuration, and existing WASM/termios/ncr research reports. It inspected but did not build or run source. Public PR/Actions details were used for open-PR identity and status, while public raw CI logs and an environment-specific local reproduction were not refreshed. Search stopped after the relevant source, PR, and tracker evidence was exhausted for the two requested tracks.

## Planning Handoff

The planning agent should address:

1. **As-built state:** reconcile makehelp merged ahead of plan, PR 289's Python gate, PR 291/293 ready-review state, and PR 295-299 drafts.
2. **Phase 1 accounting:** keep PR 293 out of the additional Phase 2 list because its defect was discovered and repaired in the Phase 1 native-terminal work.
3. **ASAN queue:** keep PR 297/298 infrastructure and `mem.c:614` implementation separate until a setup-valid source repair is identified.
4. **Nographics:** reproduce PR 247 against current master and cover every replay write path, including `cs()`, before proposal.
5. **Snapshot hunk splitting:** use setup-valid red evidence and target matrices to distinguish legacy defects from shared-C improvements and Web-only fixes.

## Sources

- [WASM upstream integration plan](/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-integration.md)
- [WASM upstream integration PR tracker](/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-integration-pr-tracker.md)
- [Phase 0 frozen snapshot audit](/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-phase-0-report.md)
- [Frozen snapshot semantic-set ledger](/home/jeff/ucblogo-copilot/docs/plans/wasm-upstream-semantic-sets.md)
- [NCR 39 consolidated research and test plan](/home/jeff/ucblogo-copilot/docs/research/ncr39-consolidated-test-plan-2026-12-08.md)
- [PR 289](https://github.com/jrincayc/ucblogo-code/pull/289)
- [PR 290](https://github.com/jrincayc/ucblogo-code/pull/290)
- [PR 291](https://github.com/jrincayc/ucblogo-code/pull/291)
- [PR 292](https://github.com/jrincayc/ucblogo-code/pull/292)
- [PR 293](https://github.com/jrincayc/ucblogo-code/pull/293)
- [PR 247](https://github.com/jrincayc/ucblogo-code/pull/247)
- [PR 212](https://github.com/jrincayc/ucblogo-code/pull/212)
- [PR 297](https://github.com/jrincayc/ucblogo-code/pull/297)
- [PR 298](https://github.com/jrincayc/ucblogo-code/pull/298)
- [PR 299](https://github.com/jrincayc/ucblogo-code/pull/299)

<!-- Co-authored by GitHub Copilot. Scope: preliminary WASM Phase 2 research. Model: MAI Code 2; reasoning-effort setting unavailable. Elapsed: approximately 4 minutes; subagent use unavailable. Energy (kWh) and CO2: unavailable. -->
