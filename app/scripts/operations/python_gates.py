from __future__ import annotations

import ast
import compileall
import shutil
import subprocess
import sys
from pathlib import Path

from config_gates import stage_json_lint, stage_json_validate, stage_yaml_lint, stage_yaml_validate
from gate_runtime import APP_ROOT, REPO_ROOT, SRC_ROOT, exit_if_violations, fail, run_command, run_tool
from quality_checks import check_radon, check_runtime_licenses, current_time, run_mutmut_gate, verify_coverage_xml


FORBIDDEN_IMPORTS = {
    "domain": {"infrastructure", "presentation", "application"},
    "application": {"infrastructure", "presentation"},
}


def _module_root(module_name: str) -> str | None:
    top = module_name.split(".", 1)[0]
    if top in {"domain", "application", "infrastructure", "presentation"}:
        return top
    return None


def stage_lint() -> None:
    print("\n>>> Executando: Ruff Check")
    fix_cmd = [sys.executable, "-m", "ruff", "check", "."]
    print(f"Command: {' '.join(fix_cmd)}")
    subprocess.run(fix_cmd, check=True, text=True, cwd=APP_ROOT)
    run_tool("ruff", ["format", "--check", "."], "Ruff Format")
    run_tool("interrogate", ["-vv", "src"], "Interrogate Docstrings")
    check_radon(SRC_ROOT)
    run_tool("vulture", [], "Vulture Dead Code Detection")
    stage_yaml_lint()
    stage_json_lint()


def stage_layer_dependencies() -> None:
    print("\n>>> Executando: Verificacao de dependencias entre camadas")
    violations: list[str] = []
    for path in SRC_ROOT.rglob("*.py"):
        relative = path.relative_to(SRC_ROOT)
        if not relative.parts:
            continue
        layer = relative.parts[0]
        if layer not in FORBIDDEN_IMPORTS:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            imported: list[str] = []
            if isinstance(node, ast.Import):
                imported = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported = [node.module]
            for name in imported:
                target = _module_root(name)
                if target and target in FORBIDDEN_IMPORTS[layer]:
                    violations.append(f"{path}: {layer} importa {name}")
    exit_if_violations("Violacao de dependencias entre camadas:", violations)
    print("[OK] Regras de dependencia entre camadas respeitadas.")


def stage_structure(max_lines: int = 300) -> None:
    print(f"\n>>> Executando: Verificacao Estrutural (Max {max_lines} linhas)")
    violations: list[str] = []
    ignored = {".venv", "venv", ".git", ".mypy_cache", ".pytest_cache", ".ruff_cache", "build", "dist", "mutants"}
    for path in APP_ROOT.rglob("*.py"):
        if any(part in ignored for part in path.parts):
            continue
        count = len(path.read_text(encoding="utf-8").splitlines())
        if count > max_lines:
            violations.append(f"{path}: {count} linhas")
    exit_if_violations("Violacao de limite de linhas encontrada:", violations)
    print(f"[OK] Todos os arquivos estao abaixo de {max_lines} linhas.")


def stage_validate() -> None:
    run_tool("mypy", ["--config-file", "pyproject.toml"], "Mypy Strict")
    stage_layer_dependencies()
    stage_structure()
    stage_yaml_validate()
    stage_json_validate()


def stage_test(fail_under: int = 100) -> None:
    xml_path = APP_ROOT / "coverage.xml"
    if xml_path.exists():
        xml_path.unlink()
    started_at = current_time()
    run_tool("coverage", ["run", "--branch", "-m", "pytest"], "Pytest execution (branch coverage)")
    run_tool("coverage", ["report", f"--fail-under={fail_under}"], f"Coverage report (min {fail_under}%)")
    run_tool("coverage", ["xml", "-o", str(xml_path)], "Coverage XML Export")
    verify_coverage_xml(xml_path, started_at, REPO_ROOT)
    run_mutmut_gate(APP_ROOT)


def stage_security() -> None:
    ignored_vulns = ["PYSEC-2022-42969", "CVE-2026-45409"]
    ignore_args: list[str] = []
    for vuln in ignored_vulns:
        ignore_args.extend(["--ignore-vuln", vuln])
    run_tool("bandit", ["-r", "src", "-c", "pyproject.toml"], "Bandit Security Scan")
    run_tool("pip_audit", ignore_args, "Pip-audit Vulnerability Scan")
    check_runtime_licenses()
    gitleaks = shutil.which("gitleaks")
    if gitleaks is None:
        fail("[ERRO] Gitleaks obrigatório no PATH.")
    run_command(
        [
            gitleaks,
            "detect",
            "--source",
            str(REPO_ROOT),
            "--verbose",
            "--redact",
            "--config",
            str(REPO_ROOT / ".gitleaks.toml"),
        ],
        "Gitleaks",
        cwd=REPO_ROOT,
    )


def stage_build() -> None:
    print("\n>>> Executando: compileall")
    targets = [SRC_ROOT, REPO_ROOT / "run.py", APP_ROOT / "run.py"]
    for target in targets:
        ok = (
            compileall.compile_dir(str(target), quiet=1)
            if target.is_dir()
            else compileall.compile_file(str(target), quiet=1)
        )
        if not ok:
            fail(f"[ERRO] Falha no compileall: {target}")
    print("[OK] compileall concluido.")
    run_tool("build", ["--wheel", "--no-isolation", "--outdir", "dist"], "Build Python Wheel")


def stage_clean() -> None:
    print("\n>>> Running: Limpeza de lixo e caches")

    def safe_remove(path: Path) -> None:
        try:
            if path.is_dir():
                shutil.rmtree(path)
                print(f"Removido diretorio: {path}")
            elif path.is_file():
                path.unlink()
                print(f"Removido arquivo: {path}")
        except OSError as exc:
            print(f"Erro ao remover {path}: {exc}")

    for source in (SRC_ROOT, APP_ROOT / "tests", APP_ROOT / "scripts"):
        for path in source.rglob("__pycache__"):
            safe_remove(path)
    for name in (
        ".pytest_cache",
        ".ruff_cache",
        ".coverage",
        "coverage.xml",
        "htmlcov",
        "dist",
        "build",
        ".mypy_cache",
        "mutants",
        ".mutmut-cache",
    ):
        candidate = APP_ROOT / name
        if candidate.exists():
            safe_remove(candidate)
