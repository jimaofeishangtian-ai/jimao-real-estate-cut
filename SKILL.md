---
name: jimao-real-estate-cut
description: Build or revise high-density Chinese real-estate talking-head videos in one editable ChatCut master timeline, using speech-led semantic cuts, evidence-checked property media, captions, B-roll, and reusable Motion Graphic recipes. Use when the user says 鸡毛地产飞剪、房产飞剪、地产口播、楼盘口播、改善房/户型/阳台讲解，or requests this reference-inspired real-estate style at roughly 80% visual similarity. Do not select it for generic non-real-estate editing or when the user explicitly chooses another master editor.
---

# 鸡毛地产飞剪

Version: `v0.2.0`

Treat invocation of this skill as the user's explicit choice of the ChatCut-native real-estate profile for a fresh job. Keep one complete master timeline and one review surface.

## Load only what the job needs

- Always read [references/style-contract.md](references/style-contract.md), [references/semantic-modules.md](references/semantic-modules.md), and [references/media-evidence.md](references/media-evidence.md).
- Read [references/chatcut-workflow.md](references/chatcut-workflow.md) before creating, importing, transcribing, editing, or reviewing a ChatCut project.
- Read [references/effect-recipes.md](references/effect-recipes.md) before planning or authoring visual effects.
- Read [references/review-gates.md](references/review-gates.md) before reporting a review checkpoint.
- Use [references/edit-plan.example.json](references/edit-plan.example.json) as the plan shape. Run `scripts/validate_edit_plan.py <plan.json>` after creating or changing it.

## Ownership contract

For a fresh job using this skill, set:

```text
timelineOwner=chatcut
renderOwner=chatcut
motionGraphicsOwner=chatcut-motion-graphics
hyperframesPolicy=isolated-fallback-only
```

Use the live ChatCut tool manifest as the runtime contract. Load `$chatcut:chatcut-plugin-basics`, `$chatcut:talking-head-guide`, `$chatcut:transcription`, `$chatcut:asset-import`, `$chatcut:create-motion-graphics`, and `$chatcut:verification` only when their phase is reached.

Do not create a Remotion or HyperFrames full-piece timeline in parallel. Continue an existing non-ChatCut project without migration unless the user explicitly chooses to migrate. If ChatCut is unavailable, report the exact blocker and ask before switching the master owner.

Use HyperFrames only when one effect-heavy isolated scene cannot be implemented or verified in ChatCut. Obtain confirmation for that scene, render only the intermediate clip, import it as a replaceable ChatCut asset, and return to the ChatCut master timeline. Approval of the intermediate does not authorize final export.

## Runtime capability gate

Before importing private media or editing:

1. Confirm ChatCut project discovery/creation, timeline read/write, import, transcription, Script editing, captions, Motion Graphic direct authoring, and composed-frame verification are callable.
2. Record the observed capability states in `real-estate-edit-plan.json`; never infer support from installed Skill files alone.
3. If `create_motion_graphic_from_code`, `edit_asset`, or `edit_item` is missing, stop before effect authoring and report that the ChatCut direct-authoring surface is unavailable.
4. Resolve presenter/subject cutout per scene as `native`, `preprocessed-alpha`, or `circular-pip`. Never promise automatic cutout when the live surface does not expose it.
5. Do not edit unrelated Codex or plugin configuration without explicit authorization.

## Execute in dependency order

1. Establish or create the intended ChatCut project and surface its live editor early.
2. Import original sources through the ChatCut import workflow. Inspect locally available source frames only for understanding; keep all visible editorial work in ChatCut.
3. Wait for transcription. Clean fixed fillers and long pauses mechanically, then make semantic A-roll decisions through Script. Lock speech structure before downstream work.
4. Create `real-estate-edit-plan.json`. Divide speech by semantic claims and assign one dominant module plus zero or more `FX` recipes to every scene.
5. Build and verify captions from the cleaned timeline. Correct project names, places, figures, units, and quotation marks before styling.
6. Acquire and inspect evidence using `media-evidence.md`. Reject visually related but semantically wrong property imagery.
7. If the style has not been confirmed in the active project, create and place one representative Motion Graphic using the supplied reference style, inspect its composed frames, and request confirmation before batch authoring. Skip this pause only when the user explicitly asks for end-to-end execution or has already approved a representative graphic.
8. Build remaining B-roll and Motion Graphics. Prefer ChatCut-native placement for ordinary layering, position, scale, opacity, fades, and rounded PIP; use direct-authored Motion Graphics for masks, typography, charts, glow, blur treatments, and compound layouts.
9. Set speech tracks as `anchor` and BGM as `follower`; add sparse SFX only after visual timing is stable.
10. Verify project state and actual composed pixels at the proof frames required by `review-gates.md`. Give the user the ChatCut editor entry and timecodes for feedback.

Do not export, render, download, share, or publish the final video until the user explicitly confirms the final version.

## Required handoff

Provide:

- ChatCut project ID, timeline ID, clean editor URL, canvas specs, and duration;
- validated `real-estate-edit-plan.json` and active asset ledger;
- capability results and every fallback actually used;
- timecoded scene list with module, effect recipes, visual evidence, captions, and audio intent;
- representative-Motion-Graphic approval state and critical review frames;
- unresolved facts, licensing risks, blocked tools, and exact timecodes needing user review.

## Versioning

Keep `VERSION`, this version line, the plan `skillVersion`, Git tag, and GitHub release aligned. While the skill is pre-1.0, increment `MINOR` for a changed default backend or plan schema; increment `PATCH` for non-breaking corrections. Publish annotated tags as `vMAJOR.MINOR.PATCH`.
