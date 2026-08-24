#!/usr/bin/env python3
"""Validate the v0.2+ ChatCut-first 鸡毛地产飞剪 edit-plan contract."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
EFFECT_IDS = {f"FX{index:02d}" for index in range(1, 16)}
EFFECT_OWNERS = {
    "chatcut-native",
    "chatcut-motion-graphic",
    "preprocessed-alpha",
    "hyperframes-intermediate",
    "none",
}
CUTOUT_STRATEGIES = {"native", "preprocessed-alpha", "circular-pip", "not-needed"}
CAPABILITY_STATES = {"available", "unavailable", "blocked", "unknown", "not-needed"}
SUBJECT_CUTOUT_STATES = {"native", "preprocessed-alpha", "circular-pip", "unavailable", "unknown", "not-needed"}
REVIEW_STATES = {"planned", "built", "verified", "approved", "blocked"}
REPRESENTATIVE_STATES = {"pending", "approved", "waived"}

REQUIRED_ROOT = {
    "schemaVersion",
    "skill",
    "skillVersion",
    "timelineOwner",
    "renderOwner",
    "engineStrategy",
    "capabilities",
    "project",
    "scenes",
}
REQUIRED_ENGINE = {"primary", "motionGraphics", "hyperframes"}
REQUIRED_CAPABILITIES = {
    "chatcutMcp",
    "transcription",
    "scriptEditing",
    "captions",
    "motionGraphicsCode",
    "timelineVisualProof",
    "subjectCutout",
}
REQUIRED_PROJECT = {"projectId", "timelineId", "fps", "width", "height", "representativeMgStatus"}
REQUIRED_SCENE = {
    "id",
    "from",
    "durationInFrames",
    "transcript",
    "semanticRole",
    "module",
    "primaryVisual",
    "captionFocus",
    "effectRecipeIds",
    "effectOwner",
    "cutoutStrategy",
    "assets",
    "reviewRisks",
    "reviewState",
}
REQUIRED_ASSET = {
    "assetId",
    "sourceType",
    "sourceRef",
    "licenseStatus",
    "verified",
    "semanticFit",
}
REQUIRED_FIT = {"entity", "space", "state", "objects", "use", "locale"}


def require_keys(obj: dict, required: set[str], location: str, errors: list[str]) -> None:
    missing = sorted(required - set(obj))
    if missing:
        errors.append(f"{location}: missing {', '.join(missing)}")


def load_expected_version() -> str:
    return (Path(__file__).resolve().parent.parent / "VERSION").read_text(encoding="utf-8").strip()


def validate(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read valid JSON: {exc}"], warnings

    if not isinstance(data, dict):
        return ["root must be a JSON object"], warnings

    require_keys(data, REQUIRED_ROOT, "root", errors)
    if errors:
        return errors, warnings

    expected_version = load_expected_version()
    if data["schemaVersion"] != 2:
        errors.append("root.schemaVersion must be 2")
    if data["skill"] != "jimao-real-estate-cut":
        errors.append("root.skill must be jimao-real-estate-cut")
    if not isinstance(data["skillVersion"], str) or not SEMVER.match(data["skillVersion"]):
        errors.append("root.skillVersion must use MAJOR.MINOR.PATCH")
    elif data["skillVersion"] != expected_version:
        errors.append(f"root.skillVersion must match VERSION ({expected_version})")
    if data["timelineOwner"] != data["renderOwner"]:
        errors.append("timelineOwner and renderOwner must match")
    if data["timelineOwner"] != "chatcut":
        errors.append("v0.2 ChatCut profile requires timelineOwner=renderOwner=chatcut")

    engine = data["engineStrategy"]
    if not isinstance(engine, dict):
        errors.append("root.engineStrategy must be an object")
    else:
        require_keys(engine, REQUIRED_ENGINE, "engineStrategy", errors)
        if engine.get("primary") != "chatcut":
            errors.append("engineStrategy.primary must be chatcut")
        if engine.get("motionGraphics") != "chatcut-motion-graphics":
            errors.append("engineStrategy.motionGraphics must be chatcut-motion-graphics")
        if engine.get("hyperframes") != "isolated-fallback-only":
            errors.append("engineStrategy.hyperframes must be isolated-fallback-only")

    capabilities = data["capabilities"]
    if not isinstance(capabilities, dict):
        errors.append("root.capabilities must be an object")
        capabilities = {}
    else:
        require_keys(capabilities, REQUIRED_CAPABILITIES, "capabilities", errors)
        for key in REQUIRED_CAPABILITIES - {"subjectCutout"}:
            value = capabilities.get(key)
            if value not in CAPABILITY_STATES:
                errors.append(f"capabilities.{key} has invalid state {value!r}")
        if capabilities.get("subjectCutout") not in SUBJECT_CUTOUT_STATES:
            errors.append("capabilities.subjectCutout has an invalid strategy/state")
        if capabilities.get("chatcutMcp") != "available":
            errors.append("ChatCut master plans require capabilities.chatcutMcp=available")
        if capabilities.get("timelineVisualProof") != "available":
            errors.append("ChatCut master plans require capabilities.timelineVisualProof=available")

    project = data["project"]
    if not isinstance(project, dict):
        errors.append("root.project must be an object")
        project = {}
    else:
        require_keys(project, REQUIRED_PROJECT, "project", errors)
        for key in ("projectId", "timelineId"):
            if not isinstance(project.get(key), str) or not project.get(key):
                errors.append(f"project.{key} must be a non-empty string")
        for key in ("fps", "width", "height"):
            if not isinstance(project.get(key), int) or project.get(key, 0) <= 0:
                errors.append(f"project.{key} must be a positive integer")
        if project.get("representativeMgStatus") not in REPRESENTATIVE_STATES:
            errors.append("project.representativeMgStatus must be pending, approved, or waived")

    scenes = data["scenes"]
    if not isinstance(scenes, list) or not scenes:
        errors.append("root.scenes must be a non-empty array")
        return errors, warnings

    seen_ids: set[str] = set()
    previous_from = -1
    motion_graphic_scene_count = 0
    for index, scene in enumerate(scenes):
        location = f"scenes[{index}]"
        if not isinstance(scene, dict):
            errors.append(f"{location} must be an object")
            continue
        require_keys(scene, REQUIRED_SCENE, location, errors)
        scene_id = scene.get("id")
        if not isinstance(scene_id, str) or not scene_id:
            errors.append(f"{location}.id must be a non-empty string")
        elif scene_id in seen_ids:
            errors.append(f"{location}.id duplicates {scene_id}")
        else:
            seen_ids.add(scene_id)

        start = scene.get("from")
        duration = scene.get("durationInFrames")
        if not isinstance(start, int) or start < 0:
            errors.append(f"{location}.from must be a non-negative integer")
        elif start < previous_from:
            errors.append(f"{location}.from must be monotonic")
        else:
            previous_from = start
        if not isinstance(duration, int) or duration <= 0:
            errors.append(f"{location}.durationInFrames must be a positive integer")

        recipe_ids = scene.get("effectRecipeIds")
        if not isinstance(recipe_ids, list) or any(recipe not in EFFECT_IDS for recipe in recipe_ids):
            errors.append(f"{location}.effectRecipeIds must contain only FX01-FX15")
            recipe_ids = []
        if len(set(recipe_ids)) != len(recipe_ids):
            errors.append(f"{location}.effectRecipeIds contains duplicates")

        effect_owner = scene.get("effectOwner")
        if effect_owner not in EFFECT_OWNERS:
            errors.append(f"{location}.effectOwner is invalid")
        if effect_owner == "chatcut-motion-graphic":
            motion_graphic_scene_count += 1
            if capabilities.get("motionGraphicsCode") != "available":
                errors.append(f"{location} needs capabilities.motionGraphicsCode=available")
        if effect_owner == "preprocessed-alpha" and scene.get("cutoutStrategy") != "preprocessed-alpha":
            errors.append(f"{location} preprocessed-alpha owner requires matching cutoutStrategy")

        cutout_strategy = scene.get("cutoutStrategy")
        if cutout_strategy not in CUTOUT_STRATEGIES:
            errors.append(f"{location}.cutoutStrategy is invalid")
        if cutout_strategy == "native" and capabilities.get("subjectCutout") != "native":
            errors.append(f"{location} native cutout was not observed in capabilities")
        if cutout_strategy == "preprocessed-alpha" and capabilities.get("subjectCutout") != "preprocessed-alpha":
            errors.append(f"{location} preprocessed alpha was not recorded in capabilities")
        if any(recipe in {"FX02", "FX04", "FX14"} for recipe in recipe_ids) and cutout_strategy in {"circular-pip", "not-needed"}:
            errors.append(f"{location} uses a cutout-dependent recipe without a real cutout strategy; use FX06 or supply alpha")

        if scene.get("reviewState") not in REVIEW_STATES:
            errors.append(f"{location}.reviewState is invalid")

        assets = scene.get("assets")
        if not isinstance(assets, list):
            errors.append(f"{location}.assets must be an array")
            continue
        for asset_index, asset in enumerate(assets):
            asset_location = f"{location}.assets[{asset_index}]"
            if not isinstance(asset, dict):
                errors.append(f"{asset_location} must be an object")
                continue
            require_keys(asset, REQUIRED_ASSET, asset_location, errors)
            if asset.get("verified") is not True:
                errors.append(f"{asset_location}.verified must be true before timeline use")
            if not isinstance(asset.get("sourceRef"), str) or not asset.get("sourceRef"):
                errors.append(f"{asset_location}.sourceRef must be a non-empty string")
            fit = asset.get("semanticFit")
            if not isinstance(fit, dict):
                errors.append(f"{asset_location}.semanticFit must be an object")
            else:
                require_keys(fit, REQUIRED_FIT, f"{asset_location}.semanticFit", errors)

    if motion_graphic_scene_count > 1 and project.get("representativeMgStatus") == "pending":
        warnings.append("representative Motion Graphic is pending; do not batch-author remaining MG scenes yet")

    return errors, warnings


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_edit_plan.py <plan.json>", file=sys.stderr)
        return 2
    plan_path = Path(sys.argv[1]).resolve()
    errors, warnings = validate(plan_path)
    if errors:
        print(f"FAIL {plan_path}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"OK {plan_path}")
    for warning in warnings:
        print(f"WARN {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
