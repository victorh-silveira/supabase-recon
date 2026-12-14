"""Garante que a matriz agent-coverage aponta para arquivos existentes e valida o harness canônico genérico."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[3]
MANIFEST = REPO_ROOT / "AGENTS.md"
GEMINI = REPO_ROOT / "GEMINI.md"
MATRIX = REPO_ROOT / "docs" / "agent-coverage.md"
AGENTS_DIR = REPO_ROOT / ".agents"
RULES_DIR = AGENTS_DIR / "rules"
SKILLS_DIR = AGENTS_DIR / "skills"
MCP_CONFIG = AGENTS_DIR / "mcp.json"
SKILLS_HEADING = "## Skills Globais e Economia de Tokens"
SKILL_NAME = re.compile(r"`([a-z0-9]+(?:-[a-z0-9]+)*)`")


@pytest.mark.unit
def test_agent_coverage_matrix_files_exist():
    """As regras da matriz devem existir no repositório."""
    text = MATRIX.read_text(encoding="utf-8")
    rules = set(re.findall(r"`([a-z0-9-]+\.mdc)`", text))
    assert rules, "matriz deve listar regras"

    missing_rules = sorted(name for name in rules if not (RULES_DIR / name).is_file())
    assert not missing_rules, f"regras ausentes: {missing_rules}"


@pytest.mark.unit
def test_agent_coverage_uses_global_skills():
    """A matriz usa o catálogo declarado e, quando configurado, instalado."""
    text = MANIFEST.read_text(encoding="utf-8")
    assert SKILLS_HEADING in text.splitlines(), "seção de skills globais ausente"
    section = re.split(r"^## ", text.split(SKILLS_HEADING + "\n", 1)[1], maxsplit=1, flags=re.M)[0]
    declared_skills = set(SKILL_NAME.findall("\n".join(line for line in section.splitlines() if line.startswith("- "))))

    rows = MATRIX.read_text(encoding="utf-8").split("## Matriz de Rastreabilidade\n", 1)[1].split("\n## ", 1)[0]
    matrix_skills = {
        name for row in rows.splitlines() if row.startswith("|") for name in SKILL_NAME.findall(row.rsplit("|", 2)[1])
    }
    assert matrix_skills, "matriz deve listar skills globais"
    assert matrix_skills <= declared_skills, f"skills não declaradas: {sorted(matrix_skills - declared_skills)}"

    catalog_dir = os.environ.get("AGENT_GLOBAL_SKILLS_DIR")
    if catalog_dir is not None:
        root = Path(catalog_dir)
        assert catalog_dir.strip() and root.is_dir(), (
            f"AGENT_GLOBAL_SKILLS_DIR deve apontar para um diretório: {catalog_dir!r}"
        )
        missing = sorted(name for name in declared_skills if not (root / name / "SKILL.md").is_file())
        assert not missing, f"skills ausentes no catálogo global {root}: {missing}"


@pytest.mark.unit
def test_agent_manifests_are_identical():
    """Os manifestos do harness devem ter o mesmo conteúdo."""
    assert MANIFEST.read_bytes() == GEMINI.read_bytes()


@pytest.mark.unit
def test_all_agent_rules_are_always_apply_true():
    """Toda rule versionada em .agents/rules deve declarar alwaysApply true."""
    files = sorted(RULES_DIR.glob("*.mdc"))
    assert files, "deve haver rules em .agents/rules"
    for path in files:
        content = path.read_text(encoding="utf-8")
        assert "alwaysApply: true" in content, f"{path.name} sem alwaysApply: true"


@pytest.mark.unit
def test_local_skills_directory_contains_only_readme():
    """O diretório legado deve conter apenas o README de migração."""
    assert (SKILLS_DIR / "README.md").is_file(), "README de migração ausente"
    assert {path.name for path in SKILLS_DIR.iterdir()} == {"README.md"}, "skills locais encontradas"


@pytest.mark.unit
def test_mcp_config_exists_and_is_valid_json():
    """Manifesto .agents/mcp.json deve existir e conter JSON valido."""
    assert MCP_CONFIG.is_file(), "arquivo .agents/mcp.json deve existir"
    data = json.loads(MCP_CONFIG.read_text(encoding="utf-8"))
    assert isinstance(data, dict), "mcp.json deve ser um objeto JSON"
    assert "mcpServers" in data, "mcp.json deve conter chave mcpServers"
