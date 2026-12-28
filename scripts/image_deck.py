#!/usr/bin/env python3
"""Read-only style discovery and delivery checks. No model or network calls."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re


def styles(provider: Path, home: Path) -> list[dict]:
    found = {}
    for source, root in (("builtin", provider), ("personal", home)):
        for path in sorted((root / "references").glob("*.md")):
            if path.is_file():
                found[path.stem] = {"name": path.stem, "source": source, "path": str(path)}
    return list(found.values())


def read(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: expected JSON object")
    return data


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def speech(path: Path, count: int) -> list[str]:
    text = path.read_text(encoding="utf-8")
    headings = list(re.finditer(
        r"^#{2,4}[ \t]*(?:Slide[ \t]*(\d+)|第[ \t]*(\d+)[ \t]*页)\b.*$", text, re.I | re.M
    ))
    if [int(m[1] or m[2]) for m in headings] != list(range(1, count + 1)):
        raise ValueError("speech.md: expected one heading per slide in order")
    ends = [m.start() for m in headings[1:]] + [len(text)]
    notes = [text[m.end():end].strip() for m, end in zip(headings, ends)]
    if not all(notes):
        raise ValueError("speech.md: empty speaker notes")
    return notes


def preflight(deck: Path) -> list[Path]:
    spec = read(deck / "deck_spec.json")
    jobs = read(deck / "slide_jobs.json")
    state = read(deck / "slide_run_state.json")
    plan, slides = spec["slides"], jobs["slides"]
    if not plan or len(slides) != len(plan):
        raise ValueError("slide count does not match deck_spec.json")
    method = jobs["sample_generation_method"]
    backend = jobs["selected_backend"]
    if not backend or backend != spec["selected_image_backend"] or backend != method["backend_used"]:
        raise ValueError("backend differs from approved sample")
    reference = (deck / spec["approved_style_reference"]["path"]).resolve()
    sample = None
    images = []
    for i, (page, job) in enumerate(zip(plan, slides), 1):
        sid = f"slide_{i:02d}"
        image = deck / "origin_image" / f"{sid}.png"
        if (page.get("number", i) != i or job["number"] != i or job["slide_id"] != sid
                or job["out"] != f"origin_image/{sid}.png" or job["job"] != f"prompts/{sid}.json"):
            raise ValueError(f"{sid}: inconsistent page order or job paths")
        accepted = page.get("sample_approved") or page.get("approved_sample")
        if job["status"] != ("accepted" if accepted else "recorded"):
            raise ValueError(f"{sid}: unexpected status {job['status']}")
        prompt = read(deck / job["job"])
        if (prompt["slide"] != i or prompt["expected_backend"] != backend
                or prompt["sample_generation_method"] != method):
            raise ValueError(f"{sid}: sample method or backend changed")
        if not accepted and (not prompt["input_images"] or
                             (deck / prompt["input_images"][0]["path"]).resolve() != reference):
            raise ValueError(f"{sid}: missing approved style reference")
        result = job["result"]
        if not image.is_file() or not image.stat().st_size or result["final_image"] != job["out"]:
            raise ValueError(f"{sid}: missing or incorrect final image")
        if accepted:
            if sample or not result["accepted_sample"]:
                raise ValueError(f"{sid}: expected one accepted sample")
            sample = image.resolve()
        elif (not result["sample_generation_method_matched"] or result["expected_backend"] != backend
              or result["backend_used"] != backend or not result["qa_note"].strip()
              or job["dispatch"]["prompt_sha256"] != digest(deck / job["job"])
              or result["agent_id"] != job["dispatch"]["agent_id"]
              or result["final_image_sha256"] != digest(image)):
            raise ValueError(f"{sid}: result provenance or image digest mismatch")
        images.append(image)
    if not sample or reference != sample or (deck / method["approved_sample_path"]).resolve() != sample:
        raise ValueError("approved sample missing or points at a different page")
    original = spec["sample_generation_method"]
    for field, value in original.items():
        if field in {"approved_sample_path", "sample_slide_path", "sample_output_path"}:
            same = (deck / value).resolve() == (deck / method[field]).resolve()
        else:
            same = value == method.get(field)
        if not same:
            raise ValueError(f"sample_generation_method changed: {field}")
    # Upstream leaves a one-slide sample-only run at jobs_prepared.
    allowed = {"slides_recorded"} if len(images) > 1 else {"jobs_prepared", "slides_recorded"}
    if state["status"] not in allowed or jobs["run_status"] not in allowed:
        raise ValueError("incomplete run state")
    actual = {p for p in (deck / "origin_image").iterdir() if p.is_file() and
              re.fullmatch(r"slide_\d+\.(?:png|jpe?g|gif|bmp)", p.name, re.I)}
    if actual != set(images):
        raise ValueError("unexpected slide files in origin_image")
    return images


def readback(pptx: Path, notes: list[str], images: list[Path] | None = None) -> None:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    deck = Presentation(str(pptx))
    if len(deck.slides) != len(notes):
        raise ValueError("PPTX page count mismatch")
    for i, (slide, note) in enumerate(zip(deck.slides, notes), 1):
        if not slide.has_notes_slide or slide.notes_slide.notes_text_frame.text.strip() != note:
            raise ValueError(f"slide {i}: speaker notes mismatch")
        if images is None:
            continue
        if len(slide.shapes) != 1 or slide.shapes[0].shape_type != MSO_SHAPE_TYPE.PICTURE:
            raise ValueError(f"slide {i}: not a single image")
        picture = slide.shapes[0]
        if (picture.left, picture.top, picture.width, picture.height) != (0, 0, deck.slide_width, deck.slide_height):
            raise ValueError(f"slide {i}: image does not cover slide")
        # The provider recompresses images over 2 MiB; inspect those visually.
        image = images[i - 1]
        if image.stat().st_size <= 2 * 1024 * 1024 and picture.image.blob != image.read_bytes():
            raise ValueError(f"slide {i}: image content or order mismatch")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    listing = commands.add_parser("styles")
    listing.add_argument("provider", type=Path)
    listing.add_argument("--home", type=Path, default=Path(os.getenv("CODEX_PPT_HOME", "~/.codex-ppt-skill")).expanduser())
    check = commands.add_parser("check")
    check.add_argument("deck", type=Path)
    check.add_argument("--pptx", type=Path)
    notes = commands.add_parser("notes")
    notes.add_argument("speech", type=Path)
    notes.add_argument("pptx", type=Path)
    args = parser.parse_args()
    if args.action == "styles":
        report = {"styles": styles(args.provider, args.home)}
    elif args.action == "notes":
        from pptx import Presentation
        count = len(Presentation(str(args.pptx)).slides)
        readback(args.pptx, speech(args.speech, count))
        report = {"notes_matched": count}
    else:
        images = preflight(args.deck)
        expected = speech(args.deck / "speech.md", len(images))
        if args.pptx:
            readback(args.pptx, expected, images)
        report = {"pages": len(images), "preflight": "pass", "pptx_checked": bool(args.pptx),
                  "visual_review": "required", "check_compressed_pages": [
                      i for i, path in enumerate(images, 1) if path.stat().st_size > 2 * 1024 * 1024]}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, ImportError) as error:
        raise SystemExit(f"Image deck check failed: {error}") from error
