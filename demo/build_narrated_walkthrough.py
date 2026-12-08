"""Build a narrated project overview using the static preview assets.

This is an explanatory video, not a screen recording. It deliberately labels
the Power BI pages as CSV previews and reports the Oracle execution status as
recorded in sql/oracle_execution_log.md.

Requirements: Pillow, OpenCV, imageio-ffmpeg, and Windows System.Speech.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SIZE = (1600, 900)
NAVY = (17, 27, 49)
INK = (21, 34, 58)
MUTED = (102, 121, 148)
BLUE = (44, 101, 228)
CYAN = (65, 190, 221)
PAPER = (241, 246, 251)
WHITE = (255, 255, 255)
GOLD = (244, 183, 58)


NARRATION = [
    "Hello, I am Uday Jain. This project combines exam marks, attendance, grading rules, and rankings for college teams. This narrated repository overview uses static visuals; it is not a screen recording. The native Power BI report and final Oracle validation are still pending.",
    "The reproducible synthetic cohort uses seed 42: 150 students, three sections, and five subjects. The raw files deliberately include duplicate rows, inconsistent absence markers, name formatting issues, invalid scores, and students at 74.90 and 75.00 attendance.",
    "Python cleaning trims and normalizes text, removes duplicate records, joins marks to attendance, and logs data issues. Twelve absence entries become null rather than zero. Six invalid scores are flagged for review. The final extracts contain 750 mark records and 750 attendance records; 14 students are under 75 percent.",
    "The Oracle star schema has student, class, subject, and date dimensions with marks and attendance facts. The grading procedure checks attendance eligibility first, then absence or invalid marks, and finally applies the grade scale. Dense rank preserves ties without gaps.",
    "The FreeSQL 26ai worksheet showed the DDL reach its last index creation and an earlier loader reach Commit complete. The current ampersand-safe loader edit still needs rerunning. The procedure outcome is unconfirmed, and queries, views, and Oracle hand-check validation remain pending.",
    "Python validation matches all 20 hand-checked students, including tied toppers, an eligible student at exactly 75 percent attendance, and detention at 74.90 percent. This confirms the Python mirror only; no Oracle 20-match result was captured.",
    "The overview preview shows a 63.33 percent pass rate, or 95 of 150 students, and 86.08 percent overall attendance. These are static renders from exported CSV files, not Power BI Desktop captures.",
    "The performance preview compares subject averages to the 40 mark pass line and lists unique student IDs. STU001 and STU002 share the top score in section A. The F count includes absence grades with ABSENT status.",
    "The attendance preview lists 14 students below the 75 percent threshold and plots attendance against marks. Ten of those 14 passed academically, so attendance and exam performance are shown separately. Interactive filtering exists in the HTML preview only.",
    "CS304 Python Programming has the lowest subject average at 58.25. The repository contains the Python pipeline, reports, SQL sources, DAX, exports, and previews. Remaining work is the PBIX, real Power BI screenshots, full Oracle run and validation, and a final application recording.",
]


def fonts() -> tuple[ImageFont.FreeTypeFont, ...]:
    base = Path(r"C:\Windows\Fonts")
    return (
        ImageFont.truetype(str(base / "segoeuib.ttf"), 46),
        ImageFont.truetype(str(base / "segoeui.ttf"), 27),
        ImageFont.truetype(str(base / "segoeui.ttf"), 23),
        ImageFont.truetype(str(base / "consola.ttf"), 23),
    )


def wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_wrapped(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                 font: ImageFont.FreeTypeFont, color: tuple[int, int, int], width: int,
                 gap: int = 10) -> int:
    x, y = xy
    line_height = font.size + gap
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, fill=color, font=font)
        y += line_height
    return y


def card_slide(title: str, subtitle: str, bullets: list[str] | None = None,
               metrics: list[tuple[str, str]] | None = None) -> Image.Image:
    title_font, body_font, small_font, _ = fonts()
    image = Image.new("RGB", SIZE, PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, SIZE[0], 148), fill=NAVY)
    draw.text((58, 36), title, fill=WHITE, font=title_font)
    draw.text((61, 101), subtitle, fill=(190, 204, 223), font=small_font)
    draw.text((1210, 107), "PROJECT OVERVIEW • NOT APP CAPTURE", fill=GOLD, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18))

    if metrics:
        columns = 2 if len(metrics) > 3 else len(metrics)
        rows = math.ceil(len(metrics) / columns)
        card_w = 690 if columns == 2 else 430
        gap_x = 38
        gap_y = 32
        left = (SIZE[0] - (columns * card_w + (columns - 1) * gap_x)) // 2
        card_h = min(220, (SIZE[1] - 220 - (rows - 1) * gap_y) // rows)
        for i, (value, label) in enumerate(metrics):
            row, col = divmod(i, columns)
            x = left + col * (card_w + gap_x)
            y = 205 + row * (card_h + gap_y)
            draw.rounded_rectangle((x, y, x + card_w, y + card_h), radius=24, fill=WHITE, outline=(216, 226, 238), width=2)
            draw.text((x + 34, y + 30), value, fill=BLUE, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 42))
            draw_wrapped(draw, (x + 36, y + 101), label, body_font, INK, card_w - 70, gap=7)

    if bullets:
        x, y, w = 92, 198, 1416
        draw.rounded_rectangle((x, y, x + w, 825), radius=24, fill=WHITE, outline=(216, 226, 238), width=2)
        y += 44
        for bullet in bullets:
            draw.ellipse((x + 40, y + 11, x + 55, y + 26), fill=CYAN)
            y = draw_wrapped(draw, (x + 83, y), bullet, body_font, INK, w - 130, gap=9) + 30
    draw.text((58, 862), "Synthetic cohort • values from repository reports • native dashboard and Oracle validation status stated explicitly", fill=MUTED, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 18))
    return image


def contain_image(path: Path, title: str, subtitle: str) -> Image.Image:
    title_font, _, small_font, _ = fonts()
    canvas = Image.new("RGB", SIZE, NAVY)
    draw = ImageDraw.Draw(canvas)
    draw.text((48, 22), title, fill=WHITE, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 30))
    draw.text((50, 65), subtitle, fill=(190, 204, 223), font=small_font)
    source = Image.open(path).convert("RGB")
    source.thumbnail((1504, 790), Image.Resampling.LANCZOS)
    x = (SIZE[0] - source.width) // 2
    y = 102 + (790 - source.height) // 2
    canvas.paste(source, (x, y))
    draw.text((50, 866), "STATIC CSV-BASED PREVIEW • NOT A POWER BI DESKTOP CAPTURE", fill=GOLD, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18))
    return canvas


def schema_slide() -> Image.Image:
    canvas = Image.new("RGB", SIZE, NAVY)
    draw = ImageDraw.Draw(canvas)
    draw.text((48, 22), "Oracle Star Schema", fill=WHITE, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 30))
    draw.text((50, 65), "Dimensions connect to marks and attendance facts", fill=(190, 204, 223), font=fonts()[2])
    source = Image.open(ROOT / "docs" / "schema.png").convert("RGB")
    source.thumbnail((1500, 780), Image.Resampling.LANCZOS)
    canvas.paste(source, ((SIZE[0] - source.width) // 2, 105 + (780 - source.height) // 2))
    draw.text((50, 866), "SCHEMA DESIGN • SQL SOURCE AVAILABLE IN /sql", fill=GOLD, font=ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18))
    return canvas


def build_scenes() -> list[Image.Image]:
    scenes = [
        card_slide("Student Performance & Attendance", "A reproducible analytics workflow for college teams", bullets=[
            "Combines exam marks, attendance, grade eligibility, and class rankings.",
            "Uses synthetic data with intentional edge cases so the rules can be checked.",
            "This narrated overview is not a screen recording; native Power BI and final Oracle validation remain pending.",
        ]),
        card_slide("Cohort and Edge Cases", "Synthetic data generated with seed 42", metrics=[
            ("150", "students across three class sections"),
            ("5", "subjects in the semester dataset"),
            ("754 → 750", "raw marks rows after cleaning and deduplication"),
            ("752 → 750", "attendance rows after cleaning and deduplication"),
        ]),
        card_slide("Python ETL and Data Quality", "clean_merge.py standardizes, merges, and records issues", metrics=[
            ("12", "absent marks normalized to NULL, never zero"),
            ("6", "out-of-range marks nullified and flagged for review"),
            ("14", "students below the 75% attendance threshold"),
            ("42", "logged data-quality issue instances across 9 categories"),
        ]),
        schema_slide(),
        card_slide("Oracle FreeSQL Session Status", "Observed execution is partial; no Oracle hand-check result was captured", bullets=[
            "01_ddl.sql reached the final index creation in Oracle FreeSQL 26ai.",
            "An earlier copy of 02_load.sql reached Commit complete; the ampersand-safe source revision still needs a clean rerun.",
            "03_grade_procedure.sql was attempted, but its compile/run result was not confirmed.",
            "04_queries.sql, 05_views.sql, and 06_validation.sql remain unverified. The Oracle result is not claimed as 20 MATCH.",
        ]),
        card_slide("Python Hand-Check", "validate_grades.py compares the Python mirror with 20 curated records", metrics=[
            ("20 / 20", "Python mirror matches expected grades, statuses, and ranks"),
            ("75.00%", "exact attendance threshold remains eligible"),
            ("74.90%", "below-threshold student is detained"),
            ("Dense rank", "tied toppers share a rank without gaps"),
        ]),
        contain_image(ROOT / "docs" / "img" / "preview_page1_overview.png", "Dashboard Preview — Overview", "Cohort and class KPIs"),
        contain_image(ROOT / "docs" / "img" / "preview_page2_performance.png", "Dashboard Preview — Performance", "Subject averages, grade distribution, toppers, and unique student IDs"),
        contain_image(ROOT / "docs" / "img" / "preview_page3_attendance.png", "Dashboard Preview — Attendance", "Low-attendance students and attendance versus marks"),
        card_slide("Current Project Status", "What is verified and what still needs native application access", bullets=[
            "Python pipeline, reports, SQL source, DAX measures, and CSV-based preview assets are in the repository.",
            "The static preview pages are not Power BI screenshots, and the .pbix file has not been created.",
            "The revised Oracle loader and procedure, analytical queries, views, and 20-row Oracle validation still need execution.",
            "A final screen recording should be made after the PBIX and Oracle validation are complete.",
        ]),
    ]
    return scenes


def synthesize(texts: list[str], wav_paths: list[Path]) -> None:
    payload = json.dumps([{"path": str(path), "text": text} for path, text in zip(wav_paths, texts)], ensure_ascii=False)
    with tempfile.TemporaryDirectory(prefix="hcl_walkthrough_") as temp_dir:
        temp = Path(temp_dir)
        payload_path = temp / "segments.json"
        ps_path = temp / "synthesize.ps1"
        payload_path.write_text(payload, encoding="utf-8")
        ps_path.write_text(
            "$ErrorActionPreference='Stop'\n"
            "$items = Get-Content -Raw -Encoding UTF8 $args[0] | ConvertFrom-Json\n"
            "Add-Type -AssemblyName System.Speech\n"
            "$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer\n"
            "try { $synth.SelectVoice('Microsoft David Desktop'); $synth.Rate=-1; foreach ($item in $items) { $synth.SetOutputToWaveFile([string]$item.path); $synth.Speak([string]$item.text); $synth.SetOutputToNull() } } finally { $synth.Dispose() }\n",
            encoding="utf-8",
        )
        completed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-File", str(ps_path), str(payload_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        if completed.returncode:
            raise RuntimeError(f"Windows speech synthesis failed: {completed.stderr.strip()}")


def combine_wavs(paths: list[Path], target: Path, pause_seconds: float = 0.65) -> float:
    segments: list[bytes] = []
    first_params = None
    total_frames = 0
    for path in paths:
        with wave.open(str(path), "rb") as wav:
            params = wav.getparams()
            frames = wav.readframes(wav.getnframes())
        if first_params is None:
            first_params = params
        elif (params.nchannels, params.sampwidth, params.framerate, params.comptype, params.compname) != (
            first_params.nchannels, first_params.sampwidth, first_params.framerate,
            first_params.comptype, first_params.compname,
        ):
            raise RuntimeError("Speech segments use inconsistent WAV parameters")
        segments.append(frames)
        total_frames += params.nframes
        pause_frames = int(params.framerate * pause_seconds)
        segments.append(b"\x00" * pause_frames * params.nchannels * params.sampwidth)
        total_frames += pause_frames
    if first_params is None:
        raise RuntimeError("No synthesized narration segments")
    with wave.open(str(target), "wb") as out:
        out.setnchannels(first_params.nchannels)
        out.setsampwidth(first_params.sampwidth)
        out.setframerate(first_params.framerate)
        out.writeframes(b"".join(segments))
    return total_frames / first_params.framerate


def main() -> None:
    bundled_tools = ROOT / "work" / "video_tools"
    if bundled_tools.is_dir():
        sys.path.insert(0, str(bundled_tools))
    try:
        import imageio_ffmpeg
    except ImportError as exc:
        raise SystemExit("Install the optional video muxer with: python -m pip install imageio-ffmpeg") from exc

    output = ROOT / "demo" / "student_performance_dashboard_walkthrough.mp4"
    scenes = build_scenes()
    with tempfile.TemporaryDirectory(prefix="hcl_project_demo_") as temp_dir:
        temp = Path(temp_dir)
        wav_paths = [temp / f"voice_{i:02d}.wav" for i in range(len(scenes))]
        synthesize(NARRATION, wav_paths)
        narration_wav = temp / "narration.wav"
        audio_duration = combine_wavs(wav_paths, narration_wav)

        silent_video = temp / "slides.mp4"
        fps = 15.0
        writer = cv2.VideoWriter(str(silent_video), cv2.VideoWriter_fourcc(*"mp4v"), fps, SIZE)
        if not writer.isOpened():
            raise RuntimeError("OpenCV could not initialize the slide video writer")
        for scene, wav_path in zip(scenes, wav_paths):
            with wave.open(str(wav_path), "rb") as wav:
                duration = wav.getnframes() / wav.getframerate() + 0.65
            frame = cv2.cvtColor(np.asarray(scene), cv2.COLOR_RGB2BGR)
            for _ in range(math.ceil(duration * fps)):
                writer.write(frame)
        writer.release()

        ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
        command = [
            ffmpeg, "-y", "-i", str(silent_video), "-i", str(narration_wav),
            "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(output),
        ]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", check=False)
        if result.returncode:
            raise RuntimeError(f"FFmpeg mux failed: {result.stderr[-1600:]}")

    print(f"Created: {output}")
    print(f"Audio duration: {audio_duration / 60:.2f} minutes")
    print(f"File size: {output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
