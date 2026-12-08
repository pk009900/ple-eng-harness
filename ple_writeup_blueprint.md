# PLE Stage 1 Kaggle Writeup Blueprint (Target: <= 2,000 Words, 100-Point Rubric)

**GitHub Repository:** `https://github.com/pk009900/<your-ple-repo>`  
**Commit SHA (40-char):** `<output of git rev-parse HEAD>`  
**Target Stage 2 `model_api`:** `google-cloud/claude-opus-5-5`  
**Local Dev Models & Judge Setup:** *(Document exact 2+ models you ran locally across the 29 public dev tasks and your local `JUDGE_MODEL`)*

## 1. Architecture Overview (Figure 1: Architecture Diagram)
Describe the 5-phase **Licensed-Engineer Protocol (`ENGINEER_NOTE`)** + deterministic Python verification helpers (`eng_verifier_tools.py`) integrated on top of the Pi WebSocket harness (`serve.py` / `harness.py` / `task-tools.ts`).

## 2. Insight & Failure Analysis (25 pts — Figure 3: Dev-Set Failure Breakdown)
- Categorize every failure on the baseline 29-task dev run (drawing callout misread, wrong code clause, SI/Imperial unit slip, early termination, solver divergence).
- Report controlled ablations (`Baseline Pi -> +5-Phase Prompt -> +Dual-Method Verifier -> +Anti-Early-Stop Gate`) and honestly document at least 1 idea that *hurt* or didn't move the needle.

## 3. Engineering Reasoning Walkthrough (25 pts)
- Walk through 1 concrete dev-set task step-by-step comparing the agent's trajectory against a licensed engineer's workflow (drawing inspection -> unit ledger -> analytical + numerical cross-check -> code-clause margin check).

## 4. Cross-Model Generalizability (15 pts — Figure 2: Score vs. Cost Plot)
- Compare at least **2 model families** on the 29 public dev tasks in a compact table (`Model`, `Harness Variant`, `Dev Score`, `Mean Tokens/Task`, `Est. Cost/Task`).
- Highlight which harness upgrades transferred universally across families vs. which helped only one model.

## 5. Reproducibility & Stage 2 Compliance Checklist
- [ ] `uv run python -m kit check ../your-repo` passed
- [ ] `uv run python eval/run.py ../your-repo` generated unpacked `artifacts/` (< 512 MiB, < 10,000 files, no Git LFS/symlinks)
- [ ] `uv run python -m kit artifacts ../your-repo` passed
- [ ] `submission.yaml` set to official `google-cloud/<id>` model with zero `.env` / API keys committed
- [ ] MIT or Apache-2.0 `LICENSE` in repo root
