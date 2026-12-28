# Creation Handoff

## Result

- Skill: `lvsea-ppt` `0.2.0`
- Owner: `海洋哥 / lhylvsea`
- Job: 统一派发 PPT、HTML、图片、SVG、Bento、动画和模板工作流，并以事实、编辑性、渲染和视觉质量门交付。
- Package root: repository root
- Publication target: `lhylvsea/lvsea-ppt`
- Public repository: `https://github.com/lhylvsea/lvsea-ppt`

## Method

This package was authored with the local `lvsea-zao-skill` governed Skill source as the package-authoring authority. The actual validation commands and their results are recorded at handoff time; no claim of provider-backed visual quality is made without a real provider run.

## Provider policy

The package routes to existing provider Skills when available. It does not vendor upstream source, templates, proprietary exporters, fonts, images, or private user material. Each provider keeps its own license and runtime boundary.

## Verification boundary

- Static package checks: route fixtures `PASS: 24/24`; unit tests `PASS: 27`; Agent Skills quick validator `PASS`. See generated Skill IR and context budget reports.
- Trigger regression: `PASS: 23/23` across positive, negative, near-neighbor and adversarial cases.
- Route regression: deterministic local fixture.
- Offline integration against codex-ppt at `781c3cc`: located 12 styles, exercised task preparation, status, one-page assembly with a local test fixture, picture and Chinese notes readback, and rejection of mismatched notes and pending work.
- No live generation, worker dispatch, user approval, or visual quality claims are implied by synthetic records or offline assembly.
- Local install acceptance, remote discovery and clean installation are separate release checks.

## Tooling honesty

No callable `lvsea-zao-skill` runtime tool was exposed in this task. The local `lvsea-zao-skill` source package supplied the applicable IR export, context sizing and trigger evaluation scripts; its self-package validator/release checker was not used as a generic target validator because it requires the source package name `lvsea-zao-skill` and its own interface contract. The target package was instead checked with the Agent Skills quick validator, route/unit/trigger fixtures and the mandatory local install acceptance script.
