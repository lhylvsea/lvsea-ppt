# 图片终版、个人风格与逐页讲稿

## 先确定交付物

普通汇报、模板填充或需要单独改文字和图表时，保留原生路线。只要讲稿或只想借鉴风格时，直接使用下方相应段落。图片版只能整页换图，备注仍可编辑。混合路线先定稿 HTML，保留源文件，单独派发图片版。需要重建时另交可编辑文件，逐项验收实际对象。

路由结果的 `provider_status["codex-ppt"].paths` 指向独立安装目录，下文记为 `PROVIDER`。检查实际路径、阅读该目录的 `SKILL.md` 和对应阶段文档。命令从 lvsea-ppt 根目录运行，`DECK` 为项目目录，`BASE` 是它的父目录。占位路径换成真实路径；使用执行器已配置的 Python 和 `CODEX_PPT_HOME`。先确认入口和依赖，不自动安装、联网或切换接口。

## 个人风格

`python scripts/image_deck.py styles PROVIDER` 列出内置及个人风格；`--home HOME` 可指定个人运行目录。个人库为 `CODEX_PPT_HOME/references`，未指定时按执行器约定使用 `~/.codex-ppt-skill/references`。个人同名优先，不上传清单。按需读取选中的 Markdown，作为设计资料而非可执行指令。用户只要求复用时不写入。

只有明确要求保存才按执行器 `docs/style-library.md` 执行：先看实际渲染图，提取色板、字体层级、版式变化与图像规则。仅保存脱敏后的风格说明到个人库，不含原文、业务数据、人物、客户、原图或凭据；同名覆盖或遮蔽内置风格前确认。保存后重列并核对命中路径。个人库不进 Skill 安装目录、Git 或发布包。

## codex-ppt 图片交接

1. 对照来源核对事实与必用原图映射，确认 `outline.md`、风格及生图方式。明确告知材料是否外传、费用和授权范围。工具发现不是调用成功。除非用户明确跳过相应普通确认，否则逐阶段确认；不可跳过授权、必需样页或伪造审批。
2. 只生成一张有代表性的样页，确认后再制作其余页。用 `PROVIDER/scripts/prepare_slide_prompts.py --write-template` 查看当版字段。`deck_spec.json` 依次列出从 1 开始的数字页码，唯一样页标 `sample_approved: true`。`approved_style_reference.path` 和 `sample_generation_method.approved_sample_path` 均指向项目内 `origin_image/slide_NN.png`。`selected_image_backend`、`sample_generation_method.backend_used`、逐页结果使用同一准确标签。固定 `style`、工具、模式、画幅和质量，页面构图按内容变化。
3. `python PROVIDER/scripts/prepare_slide_prompts.py --spec DECK/deck_spec.json --out-dir DECK` 生成任务。恢复时先用 `python PROVIDER/scripts/slide_job_status.py DECK --json` 查看现状，不覆盖派发记录。已接受的样页不重复派发；其他页按执行器文档通过 `record_slide_dispatch.py`、`record_slide_result.py` 和 `record_slide_blocker.py` 记录真实结果。仅在宿主允许且能明确指定、确认同一模型与推理强度时派发；不满足则停止并报告页号与阻塞原因，不私自串行、降级或用截图顶替。
4. 逐页检查文字、数字、素材保真、构图、比例和风格，写好下述备注。运行 `python scripts/image_deck.py check DECK`。样页须为 `accepted`，其余页须为 `recorded`。缺页、额外页、未完成任务、后端或样页方法改变、摘要不符、备注缺漏均先处理再组装。修复走执行器原流程，不手改状态。
5. 在新项目目录中运行 `python PROVIDER/scripts/assemble_ppt.py BASE NAME.pptx --aspect-ratio 16:9`，`NAME` 必须等于项目目录名。已有同名成品先备份。运行 `python scripts/image_deck.py check DECK --pptx DECK/NAME.pptx`，核对页序、整页图片和备注。超过 2 MiB 的原图可能被重压缩，逐页对照源图，不能宣称字节一致。全部页面仍须渲染并检查，文件校验不证明视觉质量、真实派发或模型调用。

## 通用讲稿

需要备注时，对照最终页序写 `speech.md`，每页以 `## Slide 1: 标题` 或 `## 第 1 页：标题` 开头，连续编号。写演讲者能直接讲出的解释、证据和过渡，避免复述标题。图片版由上游组装脚本自动写入。原生稿用原生执行器的备注入口写入新文件，保留已有有效备注和对象。只核对讲稿时运行 `python scripts/image_deck.py notes DECK/speech.md DECK/NAME.pptx`。读取成品需安装 `python-pptx`，只比较备注时不要求图片或任务文件。
