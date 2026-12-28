import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from image_deck import digest, preflight, speech, styles
from route_request import choose_route


class ImageWorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.provider = self.root / "codex-ppt"
        scripts = self.provider / "scripts"
        scripts.mkdir(parents=True)
        (self.provider / "SKILL.md").touch()
        for script in ("prepare_slide_prompts", "record_slide_result", "record_slide_dispatch",
                       "record_slide_blocker", "slide_job_status", "slide_run_state", "assemble_ppt"):
            (scripts / (script + ".py")).touch()
        for name in ("ian-handdrawn-ppt", "open-slide", "ppt-master"):
            (self.root / name).mkdir()
            (self.root / name / "SKILL.md").touch()
        roots = patch("route_request._skill_roots", return_value=[self.root])
        roots.start()
        self.addCleanup(roots.stop)

    def test_explicit_and_picture_output(self):
        for prompt in ("用 $codex-ppt 做一页PPT", "文章转成图片版PPTX，附演讲稿",
                       "用 codex-ppt 做手绘式课件，备注可编辑", "图片型 PPTX，无需可编辑"):
            result = choose_route(prompt)
            self.assertEqual(result["primary_provider"], "codex-ppt", prompt)
            self.assertFalse(result["image_workflow"]["backend_verified"])
            self.assertEqual(result["collaborators"], [])
            self.assertNotIn("style", result)

    def test_missing_provider_blocks_only_explicit_selection(self):
        (self.provider / "scripts/assemble_ppt.py").rename(self.provider / "disabled")
        result = choose_route("用 codex-ppt 做 PPT")
        self.assertIsNone(result["primary_provider"])
        self.assertEqual(result["status"], "fallback-or-unavailable")
        self.assertNotIn("image_workflow", result)
        self.assertEqual(choose_route("做图片版PPT")["primary_provider"], "ian-handdrawn-ppt")
        result = choose_route("先做HTML，再用 codex-ppt 做图片版PPT")
        self.assertIsNone(result["visual_provider"])
        self.assertEqual(result["status"], "fallback-or-unavailable")

    def test_hybrid(self):
        for prompt in ("先用 open-slide 做 HTML，再用 codex-ppt 做图片型 PPTX",
                       "先做 HTML 再出图片版 PPTX", "先用 open-slide，满意后再做图片版PPT"):
            result = choose_route(prompt)
            self.assertEqual(result["route"], "hybrid-html-to-visual")
            self.assertEqual(result["primary_provider"], "open-slide")
            self.assertEqual(result["visual_provider"], "codex-ppt")

    def test_contract_conflict_and_reconstruction(self):
        for prompt in ("用codex-ppt做可编辑PPTX", "用codex-ppt套用公司模板", "做图片版PPT，图表要能编辑",
                       "用 codex-ppt 做一页PPT，文字能改", "用 codex-ppt 做课件，图表必须可以编辑"):
            result = choose_route(prompt)
            self.assertIsNone(result["primary_provider"])
            self.assertEqual(result["clarification"]["kind"], "image-editability")
        result = choose_route("用 codex-ppt 做图片版，再转成可编辑PPTX")
        self.assertTrue(result["image_workflow"]["reconstruct_separately"])
        self.assertIn("GordenImage2PPTX", result["collaborator_candidates"])

    def test_no_unwanted_image_provider(self):
        self.assertEqual(choose_route("将 https://github.com/ningzimu/codex-ppt-skill 做成一页PPT")["route"],
                         "clarification-required")
        for prompt in ("做手绘式图片版PPT", "不用 codex-ppt 做图片版PPT", "用 ian-handdrawn-ppt 做图片版",
                       "不要使用 codex-ppt 生成图片版PPT"):
            self.assertEqual(choose_route(prompt)["primary_provider"], "ian-handdrawn-ppt")
        self.assertEqual(choose_route("已有图片版PPT转可编辑PPTX")["route"], "image-to-editable")
        self.assertEqual(choose_route("把图片PPT做成可编辑PPTX")["route"], "image-to-editable")
        self.assertEqual(choose_route("做可编辑PPTX，不要图片版")["route"], "native-create")
        result = choose_route("做一份可编辑 PPT，附逐页演讲稿")
        self.assertEqual(result["route"], "native-create")
        self.assertEqual(result["speaker_notes"]["source"], "speech.md")

    def test_notes_do_not_regenerate_existing_slides(self):
        for prompt in ("把已有图片版 PPTX 加上备注", "现有PPTX补逐页讲稿", "为这份 PPT 写入中文备注"):
            result = choose_route(prompt)
            self.assertEqual(result["route"], "native-enhance")
            self.assertEqual(result["primary_provider"], "ppt-master")
            self.assertNotIn("image_workflow", result)

    def test_existing_image_presentation_is_input_not_a_template(self):
        for prompt in ("把现有PPTX（图片版）转成可编辑PPTX", "将旧PPT图片型还原为可编辑PPTX"):
            result = choose_route(prompt)
            self.assertEqual(result["route"], "image-to-editable")
            self.assertNotIn("codex-ppt", result["primary_candidates"])

    def test_editability_waiver_is_scoped_to_its_objects(self):
        for clause in ("不需要文字可编辑", "无需图表可编辑", "不要求文字和图表都可编辑"):
            prompt = "用codex-ppt做图片版，" + clause
            self.assertEqual(choose_route(prompt)["primary_provider"], "codex-ppt")
            conflict = choose_route(prompt + "，但表格必须可编辑")
            self.assertEqual(conflict["clarification"]["kind"], "image-editability")

    def test_style_override_and_notes(self):
        for base in (self.provider, self.root):
            (base / "references").mkdir()
            (base / "references/手绘.md").touch()
        self.assertEqual([s["source"] for s in styles(self.provider, self.root)], ["personal"])
        notes = self.root / "speech.md"
        notes.write_text("## Slide 1: A\n讲稿一\n## 第 2 页：B\n讲稿二", encoding="utf-8")
        self.assertEqual(speech(notes, 2), ["讲稿一", "讲稿二"])
        with self.assertRaisesRegex(ValueError, "heading"):
            speech(notes, 3)
        notes.write_text("## Slide 1\n一\n## Slide 1\n二", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "heading"):
            speech(notes, 2)

    def put(self, filename, data):
        (self.root / filename).write_text(json.dumps(data), encoding="utf-8")

    def test_job_and_sample_integrity(self):
        (self.root / "prompts").mkdir()
        (self.root / "origin_image").mkdir()
        sample = "origin_image/slide_01.png"
        backend = "built-in image tool"
        method = {"backend_used": backend, "approved_sample_path": str((self.root / sample).resolve())}
        self.put("deck_spec.json", {"selected_image_backend": backend, "sample_generation_method": method,
                                   "approved_style_reference": {"path": sample},
                                   "slides": [{"sample_approved": True}, {"number": 2}]})
        self.put("slide_run_state.json", {"status": "slides_recorded"})
        jobs = {"run_status": "slides_recorded", "selected_backend": backend,
                "sample_generation_method": method, "slides": []}
        for n in (1, 2):
            sid = f"slide_{n:02d}"
            image, prompt = f"origin_image/{sid}.png", f"prompts/{sid}.json"
            (self.root / image).write_bytes(bytes([n]))
            self.put(prompt, {"slide": n, "expected_backend": backend, "sample_generation_method": method,
                              "input_images": [{"path": sample}]})
            result = {"final_image": image, "accepted_sample": n == 1, "agent_id": sid,
                      "expected_backend": backend, "backend_used": backend, "qa_note": "test",
                      "sample_generation_method_matched": True, "final_image_sha256": digest(self.root / image)}
            jobs["slides"].append({"number": n, "slide_id": sid, "job": prompt, "out": image,
                                   "status": "accepted" if n == 1 else "recorded", "result": result,
                                   "dispatch": {"agent_id": sid, "prompt_sha256": digest(self.root / prompt)}})
        self.put("slide_jobs.json", jobs)
        self.assertEqual(len(preflight(self.root)), 2)
        for status in ("pending", "dispatched", "blocked", "accepted"):
            jobs["slides"][1]["status"] = status
            self.put("slide_jobs.json", jobs)
            with self.assertRaisesRegex(ValueError, "slide_02"):
                preflight(self.root)
        jobs["slides"][1]["status"] = "recorded"
        jobs["selected_backend"] = "other"
        self.put("slide_jobs.json", jobs)
        with self.assertRaisesRegex(ValueError, "backend"):
            preflight(self.root)
        jobs["selected_backend"] = backend
        self.put("slide_jobs.json", jobs)
        (self.root / image).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "digest"):
            preflight(self.root)
        (self.root / image).write_bytes(bytes([2]))
        (self.root / "origin_image/slide_03.jpg").touch()
        with self.assertRaisesRegex(ValueError, "unexpected slide"):
            preflight(self.root)
