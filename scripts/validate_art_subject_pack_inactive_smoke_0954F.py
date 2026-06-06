from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path


STAGE_ID = "0954F_ART_SUBJECT_PACK_INACTIVE_SMOKE"
STAGE_TYPE = "art_subject_pack_inactive_smoke_only"
PASS_STATUS = "ART_SUBJECT_PACK_INACTIVE_SMOKE_PASS"
NEXT_STAGE = "0954G_LEGACY_CARD_UPDATES_TO_ART_RENDER_BLOCK_COMPATIBILITY_CONTRACT"
PY_OK = "ALL_0954F_ART_SUBJECT_PACK_INACTIVE_SMOKE_CHECKS_OK"
ART_MANIFEST = "subject_packs/art/art_subject_pack_manifest_0954E.json"
PACKAGE_MANIFEST = "docs/audit_packages/art_subject_pack_inactive_smoke_0954F_manifest.json"
ZIP_PATH = "docs/audit_packages/art_subject_pack_inactive_smoke_0954F.zip"

SMOKE_FILES = [
    "docs/audit/art_subject_pack_inactive_smoke_0954F_result.json",
    "docs/audit/art_subject_pack_inactive_smoke_0954F_report.md",
    "docs/audit/art_subject_pack_inactive_smoke_0954F_checklist.json",
    "docs/audit/art_subject_pack_inactive_smoke_0954F_render_plan_sample.json",
    "scripts/validate_art_subject_pack_inactive_smoke_0954F.py",
    PACKAGE_MANIFEST,
]

ART_CONTENT = {
    "青绿中国色",
    "苏少版教材语境",
    "长卷取景",
    "线稿画板",
    "作品提交",
    "高光展厅",
    "过程性评价",
    "石青",
    "石绿",
    "藤黄",
    "赭石",
    "构图",
    "色彩",
    "材料",
    "技法",
    "创意",
}

TOOL_BINDINGS = {
    "line_draft_board",
    "artwork_submission",
    "highlight_gallery",
    "process_evaluation",
}

ALLOWED_BLOCK_TYPES = {
    "heading_block",
    "paragraph_block",
    "list_block",
    "table_block",
    "field_group_block",
    "evidence_block",
    "review_gate_block",
    "card_block",
    "legacy_card_block",
    "candidate_patch_block",
    "action_bar_block",
    "status_summary_block",
}

OUTPUT_TEMPLATES = {
    "lesson_design",
    "task_sheet",
    "ppt_outline",
    "board_design",
    "big_screen_flow",
    "assessment_table",
    "artwork_showcase_plan",
}

MUST_BE_TRUE = [
    "art_manifest_loaded",
    "all_manifest_files_present",
    "art_specific_content_verified",
    "tool_bindings_inactive_verified",
    "render_templates_verified",
    "output_templates_verified",
    "prompt_layering_verified",
    "qinglv_topic_context_loaded",
    "inactive_render_plan_created",
    "legacy_card_block_compatibility_only",
]

MUST_BE_FALSE = [
    "subject_pack_runtime_imported",
    "frontend_modified",
    "index_html_modified",
    "existing_frontend_runtime_modified",
    "backend_modified",
    "endpoint_created",
    "provider_called",
    "memory_read",
    "memory_write",
    "feishu_writeback",
    "formal_scoring",
    "formal_export",
    "server_deploy",
    "seal_performed",
    "seal_allowed",
]

RUNTIME_FILES_TO_SCAN = [
    "frontend/workbench/index.html",
    "frontend/workbench/workbench_dynamic_cards_v1.js",
    "frontend/workbench/workbench_agent_runtime_client_v1.js",
    "frontend/workbench/agent_output_to_existing_workbench_adapter_0952F_R1.js",
    "backend/xiaobei_ai/workbench_agent_runtime.py",
]

FORBIDDEN_RUNTIME_REFS = [
    "art_subject_pack_inactive_smoke_0954F",
    "art_subject_pack_manifest_0954E",
    "art_curriculum_profile_0954E",
    "art_prompt_pack_0954E",
    "qinglv_china_color_topic_context_0954E",
]

FORBIDDEN_ZIP_PATTERNS = [
    re.compile(r"(^|/)\.env($|[./_-])", re.IGNORECASE),
    re.compile(r"token", re.IGNORECASE),
    re.compile(r"secret", re.IGNORECASE),
    re.compile(r"student[_-]?private", re.IGNORECASE),
    re.compile(r"真实学生数据"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=None)
    return parser.parse_args()


def get_root() -> Path:
    args = parse_args()
    if args.root:
        return Path(args.root).resolve()
    return Path(__file__).resolve().parents[1]


ROOT = get_root()


def read_json(relative_path: str) -> dict:
    with (ROOT / relative_path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{relative_path} must contain a JSON object")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assert_exists(paths: list[str]) -> None:
    for relative_path in paths:
        if not (ROOT / relative_path).is_file():
            raise AssertionError(f"missing file: {relative_path}")


def art_manifest_files() -> list[str]:
    manifest = read_json(ART_MANIFEST)
    if manifest.get("stage_id") != "0954E_ART_SUBJECT_PACK_INACTIVE_APPLY":
        raise AssertionError("0954E art manifest stage_id mismatch")
    if manifest.get("subject_pack_runtime_imported") is not False:
        raise AssertionError("0954E art manifest must be inactive")
    files = manifest.get("files")
    if not isinstance(files, list) or not files:
        raise AssertionError("0954E art manifest files missing")
    assert_exists(files)
    return files


def assert_result() -> None:
    result = read_json("docs/audit/art_subject_pack_inactive_smoke_0954F_result.json")
    if result.get("stage_id") != STAGE_ID:
        raise AssertionError("stage_id mismatch")
    if result.get("stage_type") != STAGE_TYPE:
        raise AssertionError("stage_type mismatch")
    if result.get("previous_stage") != "0954E_ART_SUBJECT_PACK_INACTIVE_APPLY":
        raise AssertionError("previous_stage mismatch")
    if result.get("previous_status") != "ART_SUBJECT_PACK_INACTIVE_READY":
        raise AssertionError("previous_status mismatch")
    for key in MUST_BE_TRUE:
        if result.get(key) is not True:
            raise AssertionError(f"{key} must be true")
    for key in MUST_BE_FALSE:
        if result.get(key) is not False:
            raise AssertionError(f"{key} must be false")
    if result.get("final_status") != PASS_STATUS:
        raise AssertionError("final_status mismatch")
    if result.get("recommended_next_stage") != NEXT_STAGE:
        raise AssertionError("recommended_next_stage mismatch")


def assert_art_content(files: list[str]) -> None:
    text = "\n".join((ROOT / path).read_text(encoding="utf-8") for path in files)
    for phrase in ART_CONTENT:
        if phrase not in text:
            raise AssertionError(f"art content missing: {phrase}")


def assert_tool_bindings() -> None:
    payload = read_json("subject_packs/art/tool_bindings/art_tool_bindings_0954E.json")
    bindings = payload.get("tool_bindings")
    if not isinstance(bindings, list):
        raise AssertionError("tool_bindings must be a list")
    ids = {item.get("tool_id") for item in bindings}
    if ids != TOOL_BINDINGS:
        raise AssertionError("tool bindings incomplete")
    for item in bindings:
        for key, expected in {
            "binding_declared": True,
            "runtime_connected": False,
            "endpoint_created": False,
            "memory_write": False,
            "feishu_writeback": False,
            "formal_export": False,
        }.items():
            if item.get(key) is not expected:
                raise AssertionError(f"{item.get('tool_id')} {key} must be {expected}")


def assert_render_templates() -> None:
    payload = read_json("subject_packs/art/render_templates/art_render_templates_0954E.json")
    if payload.get("uses_render_block_contract") != "0954C_RENDER_BLOCK_REGISTRY_CONTRACT_OR_APPLY":
        raise AssertionError("render template contract mismatch")
    if payload.get("legacy_card_block_policy") != "compatibility_only":
        raise AssertionError("legacy_card_block must be compatibility_only")
    allowed = set(payload.get("allowed_block_types") or [])
    if not allowed or not allowed.issubset(ALLOWED_BLOCK_TYPES):
        raise AssertionError("render templates use disallowed block types")
    templates = payload.get("templates")
    if not isinstance(templates, list) or not templates:
        raise AssertionError("render templates missing")
    used = {block for item in templates for block in item.get("uses", [])}
    if not used.issubset(ALLOWED_BLOCK_TYPES):
        raise AssertionError("template uses disallowed block type")
    if "legacy_card_block" in used and payload.get("legacy_card_block_policy") != "compatibility_only":
        raise AssertionError("legacy_card_block policy mismatch")
    if payload.get("runtime_connected") is not False:
        raise AssertionError("render templates must be inactive")


def assert_output_templates() -> None:
    payload = read_json("subject_packs/art/output_templates/art_output_templates_0954E.json")
    ids = {item.get("template_id") for item in payload.get("output_templates") or []}
    if ids != OUTPUT_TEMPLATES:
        raise AssertionError("output templates incomplete")
    if payload.get("formal_export") is not False:
        raise AssertionError("output templates formal_export must be false")
    for item in payload.get("output_templates") or []:
        if item.get("formal_export") is not False:
            raise AssertionError(f"{item.get('template_id')} formal_export must be false")


def assert_prompt_layering() -> None:
    prompt = read_json("subject_packs/art/prompts/art_prompt_pack_0954E.json")
    expected = {
        "core_prompt_dependency": "platform_core/conversation_runtime",
        "subject_prompt_pack": "art",
        "topic_context": "qinglv_china_color",
        "raw_provider_prompt_export_allowed": False,
    }
    for key, value in expected.items():
        if prompt.get(key) != value:
            raise AssertionError(f"prompt layering mismatch: {key}")
    if prompt.get("provider_called") is not False:
        raise AssertionError("prompt pack must not call provider")


def assert_qinglv_and_plan() -> None:
    topic = read_json("subject_packs/art/topic_contexts/qinglv_china_color_topic_context_0954E.json")
    plan = read_json("docs/audit/art_subject_pack_inactive_smoke_0954F_render_plan_sample.json")
    if topic.get("topic_context") != "qinglv_china_color":
        raise AssertionError("topic context mismatch")
    if topic.get("runtime_connected") is not False:
        raise AssertionError("topic context must be inactive")
    if plan.get("stage_id") != STAGE_ID:
        raise AssertionError("render plan stage_id mismatch")
    if plan.get("plan_type") != "inactive_render_output_plan_sample":
        raise AssertionError("render plan type mismatch")
    for key in [
        "subject_pack_runtime_imported",
        "runtime_connected",
        "provider_called",
        "endpoint_created",
        "memory_read",
        "memory_write",
        "feishu_writeback",
        "formal_scoring",
        "formal_export",
    ]:
        if plan.get(key) is not False:
            raise AssertionError(f"render plan {key} must be false")
    if plan.get("topic_context", {}).get("topic_id") != topic.get("topic_context"):
        raise AssertionError("render plan topic id mismatch")
    if plan.get("topic_context", {}).get("visual_context") != topic.get("visual_context"):
        raise AssertionError("render plan visual context mismatch")
    if set(plan.get("output_plan") or []) != OUTPUT_TEMPLATES:
        raise AssertionError("render plan output plan incomplete")
    used_blocks = {block for item in plan.get("render_sequence") or [] for block in item.get("block_types") or []}
    if not used_blocks.issubset(ALLOWED_BLOCK_TYPES):
        raise AssertionError("render plan uses disallowed block")
    if "legacy_card_block" in used_blocks and plan.get("legacy_card_block_policy") != "compatibility_only":
        raise AssertionError("render plan legacy policy mismatch")


def assert_runtime_not_imported() -> None:
    for relative_path in RUNTIME_FILES_TO_SCAN:
        path = ROOT / relative_path
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for ref in FORBIDDEN_RUNTIME_REFS:
            if ref in text:
                raise AssertionError(f"runtime file references subject pack: {relative_path} -> {ref}")


def assert_report() -> None:
    report = (ROOT / "docs/audit/art_subject_pack_inactive_smoke_0954F_report.md").read_text(encoding="utf-8")
    for phrase in [
        "does not connect the subject pack",
        "does not modify `frontend/workbench/index.html`",
        "Each binding remains declared-only",
        "legacy_card_block` compatibility-only",
        "ALL_0954F_ART_SUBJECT_PACK_INACTIVE_SMOKE_CHECKS_OK",
    ]:
        if phrase not in report:
            raise AssertionError(f"report missing phrase: {phrase}")


def assert_zip_path_safe(name: str) -> None:
    if "\\" in name:
        raise AssertionError(f"zip path must use forward slashes: {name}")
    if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        raise AssertionError(f"zip path must be relative: {name}")
    parts = name.split("/")
    if ".." in parts or any(part == "" for part in parts):
        raise AssertionError(f"zip path must not contain empty or parent segments: {name}")
    for pattern in FORBIDDEN_ZIP_PATTERNS:
        if pattern.search(name):
            raise AssertionError(f"zip contains forbidden path pattern: {name}")


def assert_zip_manifest(expected_files: list[str]) -> None:
    manifest = read_json(PACKAGE_MANIFEST)
    if manifest.get("stage_id") != STAGE_ID:
        raise AssertionError("package manifest stage_id mismatch")
    if manifest.get("package_type") != "github_review_audit_package":
        raise AssertionError("package type mismatch")
    files = manifest.get("files")
    if not isinstance(files, list):
        raise AssertionError("package manifest files must be a list")
    expected_paths = set(expected_files)
    manifest_paths = {item.get("path") for item in files}
    if manifest_paths != expected_paths:
        raise AssertionError(f"manifest paths mismatch: {sorted(manifest_paths ^ expected_paths)}")
    entries = {}
    for item in files:
        path = item.get("path")
        assert_zip_path_safe(path)
        entries[path] = item
        if path == PACKAGE_MANIFEST and item.get("sha256") == "SELF_REFERENTIAL_MANIFEST":
            continue
        full = ROOT / path
        if item.get("sha256") != sha256_file(full):
            raise AssertionError(f"manifest sha256 mismatch: {path}")
        if item.get("size_bytes") != full.stat().st_size:
            raise AssertionError(f"manifest size mismatch: {path}")
    with zipfile.ZipFile(ROOT / ZIP_PATH, "r") as archive:
        names = set(archive.namelist())
        for name in names:
            assert_zip_path_safe(name)
        if names != manifest_paths:
            raise AssertionError(f"zip/manifest path mismatch: {sorted(names ^ manifest_paths)}")
        for name in names:
            entry = entries[name]
            data = archive.read(name)
            if name == PACKAGE_MANIFEST and entry.get("sha256") == "SELF_REFERENTIAL_MANIFEST":
                continue
            if entry.get("sha256") != hashlib.sha256(data).hexdigest():
                raise AssertionError(f"zip sha256 mismatch: {name}")
            if entry.get("size_bytes") != len(data):
                raise AssertionError(f"zip size mismatch: {name}")
    if manifest.get("zip_self_entry_count") != len(expected_paths):
        raise AssertionError("zip_self_entry_count mismatch")


def main() -> int:
    try:
        assert_exists([ART_MANIFEST, *SMOKE_FILES])
        files = art_manifest_files()
        assert_result()
        assert_art_content(files)
        assert_tool_bindings()
        assert_render_templates()
        assert_output_templates()
        assert_prompt_layering()
        assert_qinglv_and_plan()
        assert_runtime_not_imported()
        assert_report()
        assert_zip_manifest([ART_MANIFEST, *files, *SMOKE_FILES])
    except Exception as exc:
        print(f"0954F_VALIDATION_FAILED: {exc}", file=sys.stderr)
        return 1
    print(PY_OK)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
