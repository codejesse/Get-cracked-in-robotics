import json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import generate  # noqa: E402


def test_twenty_weeks_with_seven_days():
    assert len(generate.WEEKS) == 20
    for w in generate.WEEKS:
        assert len(generate.day_list(w)) == 7


def test_folder_names_are_unique():
    weeks = [generate.week_dir(w) for w in generate.WEEKS]
    assert len(weeks) == len(set(weeks))
    for w in generate.WEEKS:
        days = [d["folder"] for d in generate.day_list(w)]
        assert len(days) == len(set(days))


def test_every_resource_key_exists():
    for w in generate.WEEKS:
        for k in w["core"] + w["ref"] + w["opt"]:
            assert k in generate.R, f"week {w['n']}: unknown resource {k}"


def test_generated_files_are_up_to_date():
    subprocess.run([sys.executable, str(ROOT / "scripts/generate.py")], check=True)
    out = subprocess.run(["git", "status", "--porcelain", "weeks", "CURRICULUM.md", "dashboard/dist"], cwd=ROOT, capture_output=True, text=True).stdout
    assert out.strip() == "", "Run python3 scripts/generate.py and commit the result:\n" + out
