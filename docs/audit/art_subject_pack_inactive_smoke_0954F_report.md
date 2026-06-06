# 0954F Art Subject Pack Inactive Smoke Report

## Stage

- stage_id: `0954F_ART_SUBJECT_PACK_INACTIVE_SMOKE`
- stage_type: `art_subject_pack_inactive_smoke_only`
- previous_stage: `0954E_ART_SUBJECT_PACK_INACTIVE_APPLY`
- previous_status: `ART_SUBJECT_PACK_INACTIVE_READY`
- final_status: `ART_SUBJECT_PACK_INACTIVE_SMOKE_PASS`
- recommended_next_stage: `0954G_LEGACY_CARD_UPDATES_TO_ART_RENDER_BLOCK_COMPATIBILITY_CONTRACT`

## Smoke Target

0954F independently validates that `subject_packs/art` is internally self-consistent as an inactive subject pack. The smoke starts from `subject_packs/art/art_subject_pack_manifest_0954E.json`, loads the listed art files, verifies art-specific vocabulary and inactive boundaries, and creates a declarative render/output plan sample for `qinglv_china_color`.

## Boundary

This smoke does not connect the subject pack to the existing workbench runtime. It does not modify `frontend/workbench/index.html`, existing frontend runtime files, backend files, endpoints, provider code, memory, Feishu, scoring, export, deploy, or seal state. It does not move 0952F or 0952G legacy files.

## Verified Content

The smoke verifies:

- 青绿中国色
- 苏少版教材语境
- 长卷取景
- 线稿画板
- 作品提交
- 高光展厅
- 过程性评价
- 石青, 石绿, 藤黄, 赭石
- 构图, 色彩, 材料, 技法, 创意

## Tool Binding Smoke

The following bindings are loaded and verified as inactive:

- `line_draft_board`
- `artwork_submission`
- `highlight_gallery`
- `process_evaluation`

Each binding remains declared-only with no runtime connection, endpoint creation, memory write, Feishu writeback, or formal export.

## Render And Output Plan

`docs/audit/art_subject_pack_inactive_smoke_0954F_render_plan_sample.json` combines the qinglv topic context with 0954E render and output declarations. It references only allowed 0954C block types and keeps `legacy_card_block` compatibility-only.

Output templates verified:

- `lesson_design`
- `task_sheet`
- `ppt_outline`
- `board_design`
- `big_screen_flow`
- `assessment_table`
- `artwork_showcase_plan`

## Prompt Layering

The smoke verifies:

- `core_prompt_dependency=platform_core/conversation_runtime`
- `subject_prompt_pack=art`
- `topic_context=qinglv_china_color`
- `raw_provider_prompt_export_allowed=false`

No raw provider prompt is exported, and no provider is called.

## Validation

Expected validator success stdout:

```text
ALL_0954F_ART_SUBJECT_PACK_INACTIVE_SMOKE_CHECKS_OK
```
