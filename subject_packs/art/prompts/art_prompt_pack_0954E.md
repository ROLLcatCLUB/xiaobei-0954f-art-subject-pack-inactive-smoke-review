# 0954E Art Prompt Pack

This inactive prompt pack keeps art-specific prompt content outside platform core.

```text
core_prompt_dependency=platform_core/conversation_runtime
subject_prompt_pack=art
topic_context=qinglv_china_color
teacher_context_allowed=true
raw_provider_prompt_export_allowed=false
runtime_connected=false
provider_called=false
```

## Prompt Layers

1. Core dependency: platform core supplies the neutral conversation envelope, teacher confirmation policy, and safe output boundary.
2. Subject prompt pack: art supplies curriculum vocabulary, art topic context, art rubric language, and output template preferences.
3. Topic context: `qinglv_china_color` supplies 青绿中国色, 苏少版教材语境, 长卷取景, 石青, 石绿, 藤黄, 赭石.
4. Teacher context: allowed as teacher-provided classroom constraints, but it does not enable memory write, provider call, export, or Feishu writeback.

## Art Prompt Responsibilities

- Ask whether students have prior experience with Chinese painting colors or ink/wash material.
- Ask whether the lesson uses long-scroll framing or prepared line drafts.
- Ask whether line draft board, artwork submission, highlight gallery, or process evaluation should be planned.
- Generate art-facing teaching design, task sheet, PPT outline, board design, big-screen flow, and assessment table drafts in later stages.

## Forbidden

- Do not export raw provider prompts.
- Do not include secrets or tokens.
- Do not write memory or Feishu.
- Do not call provider/backend/endpoint from this pack.
