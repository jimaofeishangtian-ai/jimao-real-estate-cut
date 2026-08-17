#!/usr/bin/env python3
"""Validate the minimum contract for a 鸡毛地产飞剪 edit plan."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
REQUIRED_ROOT = {
    "schemaVersion",
    "skill",
    "skillVersion",
    "timelineOwner",
    "renderOwner",
    "composition",
    "scenes",
}
REQUIRED_COMPOSITION = {"reviewId", "finalId", "fps", "width", "height"}
REQUIRED_SCENE = {
    "id",
    "from",
    "durationInFrames",
    "transcript",
    "semanticRole",
    "module",
    "primaryVisual",
    "captionFocus",
    "assets",
    "reviewRisks",
}
REQUIRED_ASSET = {
    "assetId",
    "sourceType",
    "localPath",
    "licenseStatus",
    "verified",
    "semanticFit",
}
REQUIRED_FIT = {"entity", "space", "state", "objects", "use", "locale"}


def require_keys(obj: dict, required: set[str], location: str, errors: list[str]) -> None:
    missing = sorted(required - set(obj))
    if missing:
        errors.append(f"{location}: missing {', '.join(missing)}")


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot read valid JSON: {exc}"]

    if not isinstance(data, dict):
        return ["root must be a JSON object"]

    require_keys(data, REQUIRED_ROOT, "root", errors)
    if errors:
        return errors

    if data["schemaVersion"] != 1:
        errors.append("root.schemaVersion must be 1")
    if data["skill"] != "jimao-real-estate-cut":
        errors.append("root.skill must be jimao-real-estate-cut")
    if not isinstance(data["skillVersion"], str) or not SEMVER.match(data["skillVersion"]):
        errors.append("root.skillVersion must use MAJOR.MINOR.PATCH")
    if data["timelineOwner"] != data["renderOwner"]:
        errors.append("timelineOwner and renderOwner must match")

    composition = data["composition"]
    if not isinstance(composition, dict):
        errors.append("root.composition must be an object")
    else:
        require_keys(composition, REQUIRED_COMPOSITION, "composition", errors)
        for key in ("fps", "width", "height"):
            if key in composition and (not isinstance(composition[key], int) or composition[key] <= 0):
                errors.append(f"composition.{key} must be a positive integer")
        if composition.get("reviewId") == composition.get("finalId"):
            errors.append("composition.reviewId and finalId must be different")

    if data["timelineOwner"] == "remotion":
        if data.get("ruleSource") != "remotion-semantic-effects-pro":
            errors.append("Remotion plans must set ruleSource=remotion-semantic-effects-pro")
        if not data.get("baselineVersion"):
            errors.append("Remotion plans must record baselineVersion")

    scenes = data["scenes"]
    if not isinstance(scenes, list) or not scenes:
        errors.append("root.scenes must be a non-empty array")
        return errors

    seen_ids: set[str] = set()
    previous_from = -1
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
            fit = asset.get("semanticFit")
            if not isinstance(fit, dict):
                errors.append(f"{asset_location}.semanticFit must be an object")
            else:
                require_keys(fit, REQUIRED_FIT, f"{asset_location}.semanticFit", errors)

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_edit_plan.py <plan.json>", file=sys.stderr)
        return 2
    plan_path = Path(sys.argv[1]).resolve()
    errors = validate(plan_path)
    if errors:
        print(f"FAIL {plan_path}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"OK {plan_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
