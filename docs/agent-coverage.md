# Matriz de Cobertura do Agente de IA (100%)

Esta matriz estabelece a rastreabilidade bidirecional exaustiva entre todas as superfícies da aplicação, seus documentos de arquitetura, suas regras de governança e suas habilidades operacionais.

O ponto de entrada canônico do repositório é o [`AGENTS.md`](../AGENTS.md).
O harness canônico universal reside em [`.agents/`](../.agents/) e é **versionado** no git.

---

## Matriz de Rastreabilidade

| Superfície | Documento de Referência | Regra Canônica (`.agents/rules/`) | Skill global |
|---|---|---|---|
| Engenharia por camada | [Contrato do projeto](../AGENTS.md) | `engenharia-senior.mdc` | `verification-before-completion` |
| Doutrina e Ética LLM | [llm-doctrine.md](llm-doctrine.md) | `recon-llm-doctrine.mdc` | `verification-before-completion` |
| Perfil Sênior de Engenharia | [engineering-senior-profile.md](engineering-senior-profile.md) | `recon-senior-profile.mdc` | `code-review` |
| Personas e Agentes | [agents/README.md](agents/README.md) | `recon-senior-profile.mdc` | `api-security-best-practices` |
| Trilha de Formação Sênior | [courses/senior-appsec-path.md](courses/senior-appsec-path.md) | `recon-senior-profile.mdc` | `api-security-best-practices` |
| Engenharia e Quality Gates | [engineering-standards.md](engineering-standards.md) | `recon-engineering.mdc` + `recon-testing.mdc` | `zero-defect-quality-gate` |
| Domínio Puro (DDD) | [arquitetura.md](arquitetura.md) + [structure.md](structure.md) | `recon-domain-pure.mdc` | — |
| Arquitetura Hexagonal e Portas | [arquitetura.md](arquitetura.md) + [structure.md](structure.md) | `recon-hexagonal.mdc` | `systematic-debugging` |
| Observabilidade e Logging | [engineering-logging.md](engineering-logging.md) | `recon-logging.mdc` | `systematic-debugging` |
| Segurança em Transporte HTTP e YAML | [engineering-http-yaml-security.md](engineering-http-yaml-security.md) | `recon-http-yaml-security.mdc` | `api-security-best-practices` |
| Apresentação Terminal e Rich | [engineering-http-yaml-security.md](engineering-http-yaml-security.md) | `recon-presentation-rich.mdc` | `code-review` |
| Integração Contínua e Release | [engineering-ci-release.md](engineering-ci-release.md) | `recon-ci-release.mdc` | `github-actions-advanced` |
| Configurações SSOT e .env | [engineering-settings-ssot.md](engineering-settings-ssot.md) | `recon-settings-ssot.mdc` | `python-pro` |
| Governança de Dependências Python | [engineering-python-deps.md](engineering-python-deps.md) | `recon-python-deps.mdc` | `python-pro` |
| Higienização e Limpeza do Repo | [engineering-repo-hygiene.md](engineering-repo-hygiene.md) | `recon-repo-hygiene.mdc` | `zero-defect-quality-gate` |
| Sincronização de Superfícies | [engineering-surface-sync.md](engineering-surface-sync.md) | `recon-surface-sync.mdc` | `verification-before-completion` |
| Contrato Prompt-Modelo | [prompt-model.md](../prompt-model.md) | `recon-engineering.mdc` | `verification-before-completion` |
| Automação de Scripts e Makefile | [engineering-python.md](engineering-python.md) + [structure.md](structure.md) | `recon-scripts.mdc` | `verification-before-completion` |
| Interface CLI e Bootstrap | [engineering-python.md](engineering-python.md) | `recon-cli.mdc` | `verification-before-completion` |
| Pipeline de Análise de Aplicação | [arquitetura.md](arquitetura.md) | `recon-hexagonal.mdc` | `systematic-debugging` |
| Engenharia Reversa de Bundle e Swagger | [arquitetura.md](arquitetura.md) | `recon-hexagonal.mdc` + `recon-testing.mdc` | `test-driven-development` |
| Auditoria e Testes de Confiabilidade | [arquitetura.md](arquitetura.md) | `recon-testing.mdc` + `recon-http-yaml-security.mdc` | `pytest-skill` |
| Adaptador de Rede HTTP | [engineering-logging.md](engineering-logging.md) + [engineering-http-yaml-security.md](engineering-http-yaml-security.md) | `recon-hexagonal.mdc` + `recon-http-yaml-security.mdc` | `api-security-best-practices` |

---

## Mapeamento Estrutural: Camadas DDD ↔ Matriz

| Diretório no Código-Fonte | Superfície Correspondente na Matriz |
|---|---|
| `app/src/domain/` | Domínio Puro (DDD) + Engenharia Reversa de Bundle e Swagger |
| `app/src/application/ports/` | Arquitetura Hexagonal e Portas |
| `app/src/application/use_cases/` | Pipeline de Análise de Aplicação + Auditoria e Testes de Confiabilidade |
| `app/src/infrastructure/adapters/` | Adaptador de Rede HTTP |
| `app/src/infrastructure/config/` | Configurações SSOT e .env |
| `app/src/infrastructure/logging/` | Observabilidade e Logging |
| `app/src/presentation/` | Interface CLI e Bootstrap + Apresentação Terminal e Rich |
| `app/scripts/operations/` | Automação de Scripts e Makefile |
| `app/tests/` | Engenharia e Quality Gates |
| `.env.example` | Configurações SSOT e .env |

---

## Verificação Automatizada

Todas as regras em `.agents/rules/*.mdc` declaram obrigatoriamente `alwaysApply: true`.
Os testes em `app/tests/unit/test_agent_coverage_matrix.py` verificam as regras, as declarações de skills em `AGENTS.md` e o espelho `GEMINI.md`. Defina `AGENT_GLOBAL_SKILLS_DIR` para exigir a presença de cada `SKILL.md` no catálogo instalado. O CI sem essa variável valida as declarações versionadas.

## Perfis de engenharia

O [catálogo em AGENTS.md](../AGENTS.md#perfis-e-fluxo-de-trabalho) relaciona responsabilidades e stacks locais. A [regra comum](../.agents/rules/engenharia-senior.mdc) e a skill global `verification-before-completion` orientam a verificação por camada.

O [CI/CD-Senior](../.agents/agents/ci-cd-senior.md) verifica a paridade entre `make ci-local` e os jobs obrigatórios do GitHub Actions.

## Execução do CI local

A triagem do Gitleaks confirmou seis ocorrências de constantes sintéticas em dois testes unitários históricos. As mesmas constantes permanecem nos testes atuais. O arquivo [`.gitleaksignore`](../.gitleaksignore) registra apenas os seis fingerprints históricos correspondentes.

Para executar uma única etapa do runner, use `make clean-workspace AREA=python STAGE=test`. O Makefile resolve o caminho do script no projeto.

Na raiz do projeto, execute `make ci-local` em WSL/Linux. Cada job remoto chama o mesmo alvo de área disponível no Makefile. Para reproduzir apenas o job Python, execute `make ci-python`. A variável `CI_PYTHON` permite indicar o executável do ambiente. O verificador de paridade bloqueia divergências entre o conjunto local e as dependências da publicação.

Use um ambiente Python isolado com as dependências de `app/requirements.txt` e `app/requirements-dev.txt`. O gate de segurança audita os pacotes instalados nesse ambiente e exige Gitleaks. O gate de workflows exige actionlint.

Os alvos `app-lint`, `app-validate`, `app-security`, `app-test` e `app-build` chamam a mesma matriz de gates que os jobs do GitHub Actions. A matriz fica no `Makefile` e o contrato comum em `linters/quality.mk`. Uma etapa isolada pode ser executada com `make clean-workspace AREA=python STAGE=test`.

O hook de pre-commit executa `make ci-quality` em todo commit. O hook de commit-msg valida a mensagem. Use `make app-clean` para limpar o workspace explicitamente.

O CI valida os commits e o título do PR com a configuração de Commitlint do repositório. Editar o título dispara uma nova verificação. O título precisa atender às regras de assunto, tipo e escopo. O corpo continua sujeito às regras próprias dos commits.
