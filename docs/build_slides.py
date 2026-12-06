from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


BG = RGBColor(15, 23, 42)
CARD = RGBColor(30, 41, 59)
ACCENT = RGBColor(56, 189, 248)
GREEN = RGBColor(74, 222, 128)
WHITE = RGBColor(248, 250, 252)
MUTED = RGBColor(148, 163, 184)


def add_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG


def add_header(slide, title: str, subtitle: str = ""):
    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(30)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(15)
        p2.font.color.rgb = ACCENT


def add_bullets(slide, items: list[str], top: float = 1.5, font_size: int = 18):
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(top), Inches(11.7), Inches(5.3))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = WHITE
        p.space_after = Pt(12)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    add_bg(s1)
    tb = s1.shapes.add_textbox(Inches(0.9), Inches(2.1), Inches(11.5), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Automated Harbor v0.25.x Coding Task Factory"
    p.font.size = Pt(42)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p2 = tf.add_paragraph()
    p2.text = "Innodata AI Hackathon — Track 1 | Target: pallets/click @ 8.5.1 (cf19179e...)"
    p2.font.size = Pt(20)
    p2.font.color.rgb = ACCENT
    p2.space_before = Pt(16)
    p3 = tf.add_paragraph()
    p3.text = "5 Distinct Feature Tasks • Harbor 1.4 Schema • 100% Mutation Score • Zero Manual Fixes"
    p3.font.size = Pt(16)
    p3.font.color.rgb = MUTED
    p3.space_before = Pt(20)

    # Slide 2: Problem & Approach
    s2 = prs.slides.add_slide(blank)
    add_bg(s2)
    add_header(s2, "Problem & Approach", "Replacing brittle hand-crafted tasks with a repeatable factory")
    add_bullets(s2, [
        "Challenge: Manual benchmark tasks are slow to author, lack uniform Harbor packaging, and often leak solutions or break under Docker grading.",
        "Target Repo: pallets/click at verified release tag 8.5.1 (commit cf19179e8e2fd54c601378cec9e0d21bb12b6fb1, 2,350 baseline tests passing).",
        "Solution: A 6-stage Python Task Factory (python -m pipeline.run) that generates instruction.md, git diff patches, pytest suites, Dockerfiles, and task.toml.",
        "Reliability First: Automated harbor lint, nop (0.0) / oracle (1.0) verification, and 2-mutant mutation testing per task."
    ])

    # Slide 3: Pipeline Architecture
    s3 = prs.slides.add_slide(blank)
    add_bg(s3)
    add_header(s3, "6-Stage Automated Pipeline Architecture", "Single command: python -m pipeline.run --repo repos/click --out tasks/")
    add_bullets(s3, [
        "1. prepare: Verifies clean git HEAD at base_commit and extracts an 80-test pass_to_pass regression pool.",
        "2. spec: Uses LLM (anthropic SDK) or deterministic cache (--skip-llm) to produce instruction.md, search-and-replace edits, tests, and mutations.",
        "3. build: Applies edits in an isolated throwaway worktree, exports solution/patch.diff via git diff, and assembles Harbor v0.25.0 structure.",
        "4. validate: Runs harbor lint + nop (0.0) and oracle (1.0) checks with up to 3 automatic retries on failure.",
        "5. mutation: Applies 2 deliberate code mutations per task and confirms feature tests kill every mutant.",
        "6. report: Emits validation/summary.md with full metrics."
    ], font_size=16)

    # Slide 4: 5-Axis Task Variation Strategy
    s4 = prs.slides.add_slide(blank)
    add_bg(s4)
    add_header(s4, "5-Axis Task Variation Strategy", "Substantive behavioral diversity — verified absent upstream via git grep")
    add_bullets(s4, [
        "bytesize_param_type (Parameter Type): click.ByteSize parses SI (KB..PB) & IEC (KiB..PiB) strings into int bytes (26 tests).",
        "duration_param_type (Parameter Type): click.Duration parses compound strings ('1h30m', '1w2d') into datetime.timedelta (24 tests).",
        "mutually_exclusive_option (Option Validation): @click.option(..., mutually_exclusive=[...]) checks ParameterSource.COMMANDLINE (6 tests).",
        "requires_option (Option Dependency): @click.option(..., requires=[...]) enforces dependent options when supplied on CLI (6 tests).",
        "command_aliases (Routing & Help): @group.command(aliases=[...]) resolves aliases, detects collisions, and renders help (5 tests)."
    ], font_size=17)

    # Slide 5: Validation & Mutation Results
    s5 = prs.slides.add_slide(blank)
    add_bg(s5)
    add_header(s5, "Validation & Mutation Results", "All 5 tasks pass harbor lint, nop=0.0, oracle=1.0, and 2/2 mutation checks")
    rows_data = [
        ["Task ID", "nop", "oracle", "harbor lint", "Mutation", "Manual Fixes"],
        ["bytesize_param_type", "0.0", "1.0", "PASS", "2/2 (100%)", "None"],
        ["duration_param_type", "0.0", "1.0", "PASS", "2/2 (100%)", "None"],
        ["mutually_exclusive_option", "0.0", "1.0", "PASS", "2/2 (100%)", "None"],
        ["requires_option", "0.0", "1.0", "PASS", "2/2 (100%)", "None"],
        ["command_aliases", "0.0", "1.0", "PASS", "2/2 (100%)", "None"],
    ]
    table = s5.shapes.add_table(len(rows_data), 6, Inches(0.7), Inches(1.8), Inches(11.9), Inches(4.0)).table
    for r_idx, row in enumerate(rows_data):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD if r_idx > 0 else RGBColor(30, 58, 138)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(15)
            p.font.bold = r_idx == 0
            p.font.color.rgb = GREEN if (r_idx > 0 and val in ("1.0", "PASS", "2/2 (100%)")) else WHITE

    # Slide 6: Models, Tools & Limitations
    s6 = prs.slides.add_slide(blank)
    add_bg(s6)
    add_header(s6, "Models, Tools & Transparent Limitations", "Full declaration per hackathon rules")
    add_bullets(s6, [
        "Tools: Python 3.14.0, Harbor 0.25.0, pytest 9.2.0, pyyaml 6.0.4, anthropic 2.17.0, python-pptx 1.0.2, git 2.52.0.",
        "Models Declared: Antigravity (Gemini 4 Hydrogen) for pipeline engineering & cached spec synthesis; anthropic SDK for live LLM mode.",
        "Host Limitation: WSL2 & Docker Desktop are not installed on this Windows host (requires admin + reboot), so nop/oracle were verified in isolated local worktrees + harbor lint.",
        "Container Ready: Every task includes a pinned python:3.12-slim Dockerfile and LF-normalized scripts ready for `harbor run`."
    ], font_size=17)

    # Slide 7: Links & Next Steps
    s7 = prs.slides.add_slide(blank)
    add_bg(s7)
    add_header(s7, "Repository, Demo & Next Steps", "Ready for standardized Docker evaluation")
    add_bullets(s7, [
        "GitHub Repository: https://github.com/rashmipandey870/Mavericks2.0  (Tag: submission-v1)",
        "Walkthrough Demo: <INSERT_DEMO_VIDEO_URL>  (Script: demo/SCRIPT.md | Runner: demo/run_demo.sh)",
        "Run Locally: pip install -r requirements.txt && python -m pipeline.run --repo repos/click --out tasks/ --skip-llm",
        "Run in Docker: harbor run -p tasks/<task_id> -a oracle -k 1 -o harbor_runs/<task_id>/oracle --no-delete -y"
    ], font_size=18)

    out = Path(__file__).resolve().parent / "Innodata_Submission.pptx"
    prs.save(str(out))
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
