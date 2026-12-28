# Synthesis Ledger

## Keep

- Route by output contract rather than by brand name.
- Keep one primary provider and only necessary collaborators.
- Separate content/evidence planning from visual execution.
- Preserve a canonical source artifact and make HTML/SVG/PPTX/PNG derivatives explicit.
- Prefer native text, charts, tables and vectors when safe; use bounded image components for complex visuals.
- Use preview-first and confirmation gates for style-sensitive or expensive image workflows.
- Keep prompt files, manifests, slide plans, source cards and QA reports as reproducibility records.
- Render every formal page and distinguish static, browser, provider and human evidence.

## Adapt

- v0.2.0: reuse the separately installed codex-ppt's style library, sample and state files, image assembly and notes. Validate the handoff without importing its code or storing user styles. Reject silent model changes, automatic external API calls and image-only substitutions for editable slides.

- Adapt `ppt-master`'s route ownership and native/template/SVG boundaries into a provider-neutral router.
- Adapt `qiaomu-ppt`'s source manifest, source cards, visual asset plan and multi-format delivery into a cross-provider contract.
- Adapt `CyberPPT`'s evidence/SCR/strict QA for high-risk decks without forcing every lightweight deck through the heaviest gate.
- Adapt `open-slide`, `PPT-as-code`, `dashi`, `guizang`, `gaiduo` and `bento` as HTML routes, not as native PPTX substitutes.
- Adapt `baoyu`, `ppt-image-first`, `ian-handdrawn` and Gorden image workflows as image-first routes with explicit editability downgrade.
- Adapt `lvsea-zao-skill`'s governed package, trigger eval, IR, context budget and branch/PR/Release/clean-install gates.

## Reject

- Reject “copy every upstream repository into one super Skill”. It creates license, size, update and duplicate-source problems.
- Reject calling a screenshot, PDF or full-slide raster “fully editable PPTX”.
- Reject running unreviewed remote install hooks or third-party scripts merely to learn from them.
- Reject using AI-generated images for factual evidence, product screenshots, diagrams or process parameters without a human/source basis.
- Reject making every deck use the same four-grid, ring or card-wall structure.
- Reject publishing personal template assets, proprietary exporters, private attachments or absolute local paths.

## Invent

- A deterministic cross-provider route vocabulary (`native-create`, `structured-import`, `hybrid-html-to-visual`, etc.).
- Availability-aware provider selection that reports missing providers instead of inventing calls.
- One compact editable-boundary vocabulary: `native-text`, `native-shape`, `vector-component`, `image-component`, `full-slide-raster`.
- A single QA contract shared by native PPTX, HTML, SVG and image-first branches.
- A specific bridge for the user's preferred workflow: HTML iteration first, visual raster edition second, optional editable reconstruction third.
