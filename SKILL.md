---
name: jimao-real-estate-cut
description: Build or revise high-density Chinese real-estate talking-head videos with speech-led semantic scenes, exact property/floor-plan evidence, dynamic-focus captions, paper-label typography, presenter PIP, comparison layouts, and Remotion Studio review. Use when the user says 鸡毛地产飞剪、鸡毛地产、房产飞剪、地产口播、楼盘口播、房产短视频、阳台/户型/收纳/改善房讲解，or asks to reproduce this specific real-estate editing workflow without mixing it into other editing skills.
---

# 鸡毛地产飞剪

Version: `v0.1.0`

Treat this skill as the specialized real-estate recipe under `$jimao-cut`. Own the editorial decisions and asset-evidence rules; let one editing backend own the complete timeline and final render.

## Load the contract

Read all four references before editing:

- [references/style-contract.md](references/style-contract.md) for the visual, caption, and audio grammar.
- [references/semantic-modules.md](references/semantic-modules.md) for speech-to-scene mapping.
- [references/media-evidence.md](references/media-evidence.md) before searching, generating, or replacing any image.
- [references/review-gates.md](references/review-gates.md) before presenting a review timeline or requesting final approval.

Use [references/edit-plan.example.json](references/edit-plan.example.json) as the plan shape. Run `scripts/validate_edit_plan.py <plan.json>` after creating or changing a plan.

## Keep the workflow isolated

Use `$jimao-cut` as the production router when available. For a fresh coded video, set `timelineOwner=remotion` and `renderOwner=remotion`, invoke `$remotion-review-workflow` and `$remotion-semantic-effects-pro`, and record:

```text
ruleSource=remotion-semantic-effects-pro
baselineVersion=pro-approved-2026-08-03-all-16-v3
```

Preserve an existing project's Composition, dependency versions, confirmed content, and recorded baseline unless the user explicitly requests migration. Do not create a second full timeline in ChatCut or HyperFrames. Use HyperFrames only for a separately approved intermediate motion clip, then return to the Remotion master timeline for review.

Use Jianying Pro or ChatCut only when the user explicitly selects that editor. In that case, keep the same semantic modules and evidence rules while making the selected editor the sole timeline owner.

## Execute the edit

1. Inspect the source video and audio. Obtain a word-timed transcript. Remove breaths, false starts, and exact repetitions without changing meaning. Keep natural speed by default; use `1.1x-1.2x` only after checking articulation.
2. Divide the speech at semantic claims, not punctuation alone. Assign one dominant purpose to each beat: hook, pain, reversal, property evidence, item list, spatial reveal, metric, comparison, lifestyle proof, conclusion, or CTA.
3. Create `real-estate-edit-plan.json` before authoring scenes. Record the transcript span, time range, selected module, primary visual, caption focus, assets, source status, and review risks for every beat.
4. Build the clean talking-head and canonical captions first. Regenerate or retime captions after every speed or dialogue edit. Correct project names, place names, numerals, units, and quotation marks before styling.
5. Acquire evidence for each beat using `media-evidence.md`. Inspect every candidate image before placing it. Prefer user-supplied project images and floor plans. Reject merely related stock imagery when the scene claims a specific residential space, condition, product, or location.
6. Add one primary semantic mechanism per beat. Refresh the visual grammar every `2-5s`; let data or floor-plan explanations run longer only while new evidence continues to appear.
7. Add designed keyword text at the spoken onset. Keep base captions stable and readable. Keep presenter, evidence, keyword text, and captions on separately editable layers.
8. Mix voice first, restrained BGM second, and sparse transition/impact effects last. Do not cut a sentence only to hit a beat.
9. Open or reuse the editable review timeline. Check scene boundaries, caption timing, face-safe placement, evidence accuracy, masks, PIP crop, transitions, and audio at frame level using `review-gates.md`.
10. Give the user the review entry and ask for timecode feedback. Do not render, export, download, or publish the video until the user explicitly confirms the final version.

## Required handoff

Provide:

- the editable timeline entry and Review/Final Composition IDs when using Remotion;
- the validated `real-estate-edit-plan.json`;
- a timecoded scene list with visual, caption, and audio intent;
- an active asset manifest with origin, source URL when applicable, license status, and semantic-fit notes;
- unresolved facts, licensing risks, substitutions, and exact frames that still need review.

Do not count an exported preview as timeline approval. A requested still or test clip authorizes only that artifact.

## Version the skill

Keep `VERSION`, this version line, the edit-plan `skillVersion`, the Git tag, and the GitHub release aligned.

- Increment `PATCH` for wording, validation, or non-breaking style corrections.
- Increment `MINOR` for new reusable modules, asset rules, or optional execution capabilities.
- Increment `MAJOR` when the plan schema, ownership contract, or default production lane changes incompatibly.

Publish releases as annotated tags named `vMAJOR.MINOR.PATCH`.
