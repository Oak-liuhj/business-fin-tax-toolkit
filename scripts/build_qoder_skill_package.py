"""Build and validate the single Qoder Skill ZIP for business-fin-tax."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PACKAGE_FILES = ("SKILL.md", "LICENSE.md", "requirements-optional.txt")
EXCLUDED = {"build_qoder_skill_package.py"}
REQUIRED_DIRS = ("references", "scripts", "assets")


def read_version(skill_text: str) -> str:
    match = re.search(r"^version:\s*(\S+)\s*$", skill_text, re.MULTILINE)
    # Qoder only needs name/description in SKILL.md; keep the release version in the
    # package build metadata so the upload form and self-test report use one value.
    return match.group(1) if match else "0.2.0"


def files_for_package() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for name in PACKAGE_FILES:
        path = ROOT / name
        if path.is_file():
            files[name] = path.read_bytes()
    for directory in REQUIRED_DIRS:
        base = ROOT / directory
        if not base.is_dir():
            raise ValueError(f"missing required directory: {directory}/")
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.name in EXCLUDED:
                continue
            rel = path.relative_to(ROOT).as_posix()
            if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
                continue
            if any(part.startswith(".") for part in PurePosixPath(rel).parts):
                raise ValueError(f"hidden path is not publishable: {rel}")
            files[rel] = path.read_bytes()
    return dict(sorted(files.items()))


def validate(files: dict[str, bytes], version: str) -> None:
    if "SKILL.md" not in files:
        raise ValueError("SKILL.md must be at ZIP root")
    skill = files["SKILL.md"]
    if skill.startswith(b"\xef\xbb\xbf"):
        raise ValueError("SKILL.md must not contain a UTF-8 BOM")
    text = skill.decode("utf-8")
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    frontmatter = text.split("---\n", 2)[1]
    for field in ("name", "description"):
        if not re.search(rf"^{field}:\s*.+$", frontmatter, re.MULTILINE):
            raise ValueError(f"SKILL.md frontmatter missing {field}")
    if re.search(r"\b(?:DSH|dsh|SkillHub|skillhub)\b", text):
        raise ValueError("Qoder package contains legacy host wording")
    for directory in REQUIRED_DIRS:
        if not any(n.startswith(directory + "/") for n in files):
            raise ValueError(f"package has no {directory}/ resources")
    for name in files:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or any(part.startswith(".") for part in path.parts):
            raise ValueError(f"invalid ZIP path: {name}")
        if name.lower().endswith((".env", ".key", ".pem")):
            raise ValueError(f"credential-like file is not publishable: {name}")
        if name.endswith("SKILL.md") and name != "SKILL.md":
            raise ValueError(f"nested SKILL.md is not allowed in single-skill package: {name}")
        if "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
            raise ValueError(f"generated Python cache is not publishable: {name}")
        if path.suffix == ".md" and name != "LICENSE.md":
            # Check every shipped instruction, including supporting references.
            # Executable imports keep their real dependency identifiers.
            if re.search(r"Codex|ChatGPT|OpenAI|@oai/|\bDSH\b|\bSkillHub\b",
                         files[name].decode("utf-8"), re.IGNORECASE):
                raise ValueError(f"skill documentation contains external host wording: {name}")
    references = re.findall(r"(?:references|scripts|assets)/[A-Za-z0-9_./\-\u4e00-\u9fff]+", text)
    for reference in references:
        reference = reference.rstrip("/`.,;:）")
        if reference not in files and not any(n.startswith(reference + "/") for n in files):
            raise ValueError(f"root SKILL.md references missing resource: {reference}")


def build(output: Path) -> dict[str, object]:
    files = files_for_package()
    version = read_version((ROOT / "SKILL.md").read_text(encoding="utf-8"))
    validate(files, version)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        archive.comment = f"Qoder Skill business-fin-tax {version}".encode("ascii")
        for name, data in files.items():
            info = zipfile.ZipInfo(name, (2026, 12, 7, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(files):
            raise ValueError("ZIP integrity check failed")
        for name, data in files.items():
            if archive.read(name) != data:
                raise ValueError(f"ZIP content mismatch: {name}")
    return {
        "name": "business-fin-tax",
        "version": version,
        "source_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "files": len(files),
        "bytes": output.stat().st_size,
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "zip": str(output),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("-o", "--output", type=Path, default=ROOT / "outputs" / "qoder" / "business-fin-tax-0.2.0.zip")
    args = parser.parse_args()
    try:
        result = build(args.output.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"qoder package build failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
