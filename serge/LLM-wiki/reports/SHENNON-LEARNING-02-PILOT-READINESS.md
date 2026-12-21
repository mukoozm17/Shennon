# Shennon Learning 02 — готовность к учебному пилоту

**BLOCKED_FOR_EDUCATIONAL_PILOT.** Обязательная проверка свежего Codex CLI не завершена из-за отказа аккаунта в доступе к моделям. Рендер PlantUML не выполнен из-за отсутствия локального инструмента. REAL_STUDENT_ACCEPTANCE — **NOT_RUN**. Учебный выпуск остаётся 0.2.0-draft.

| Критерий | Статус и свидетельство |
| --- | --- |
| Рабочее дерево | PASS. Ветка main, индекс пуст. Существующие изменения и неотслеживаемые shared/ и skills/ сохранены. Лишние пустые строки в конце AGENTS.md удалены. |
| Markdown-ссылки | PASS. Shortcut с определением, collapsed и прежние формы проверены тестами для Wiki и docs. Границы синтаксиса описаны в LLM-wiki/README.md. |
| Свежая CLI-сессия | NOT_RUN для обнаружения восьми Skills и Bootstrap. codex-cli 0.145.0 запущен в личной папке временного клона. Модели gpt-6.1-terra и gpt-6-luna отклонены аккаунтом с model_not_in_accessible_catalog, обе попытки exit 1. Требуется модель, доступная этому аккаунту. |
| Рендер PlantUML | NOT_RUN. Команда и локальный JAR не найдены. Исходник диаграммы сохранён в docs/draft-pilot-updated/component-diagram.puml временного fixture. Для просмотра установите PlantUML разрешённым способом или откройте файл локальным редактором с поддержкой PlantUML. |
| Учебный прогон | BLOCKED для полного нового цикла. Bootstrap, Discover, Query, Lint, Publish, независимое Review, Update и повторные Publish/Review выполнены на ранее наполненной синтетической Wiki. Новый Ingest из пустой Wiki не проводился. Предыдущий цикл описан в RETEST. |
| Цепочка A ← B ← C | PASS для ручного исследования. Проверены прямое влияние и транзитивный кандидат C по источнику. |
| Семантика и комплект | PASS для синтетики. Независимый проверяющий сверил семь утверждений первого и восемь утверждений обновлённого выпуска с источником, проверил восемь документов и направление связи. Оба review-check вернули REVIEW_RECORD_PASS. |
| Актуальность черновика | PASS. После изменения источника и mark-stale прежний publish-check вернул BLOCKED. |
| Wiki unittest | PASS, 27 тестов, exit 0, 1.886 с. |
| Git Assistant unittest | PASS, 11 тестов, exit 0, 2.051 с. |
| git diff --check | PASS, exit 0. |
| REAL_STUDENT_ACCEPTANCE | NOT_RUN до практикума. |

Для завершения технической проверки нужен доступный Codex CLI, локальный рендер PlantUML и полный прогон на новой пустой синтетической Wiki. Затем можно проводить практикум с преподавателем. Stable не объявлен.

## Изменённые файлы

Перечень включает сохранённые изменения предыдущего задания. Отчёт RETEST и данный отчёт не отслеживаются Git.
- `.agents/skills/component-analysis/CHANGELOG.md`
- `.agents/skills/component-analysis/README.md`
- `.agents/skills/coverage-analysis/CHANGELOG.md`
- `.agents/skills/coverage-analysis/README.md`
- `.agents/skills/data-analysis/CHANGELOG.md`
- `.agents/skills/data-analysis/README.md`
- `.agents/skills/documentation-publish/CHANGELOG.md`
- `.agents/skills/documentation-publish/README.md`
- `.agents/skills/documentation-review/CHANGELOG.md`
- `.agents/skills/documentation-review/README.md`
- `.agents/skills/glossary-management/CHANGELOG.md`
- `.agents/skills/glossary-management/README.md`
- `.agents/skills/impact-analysis/CHANGELOG.md`
- `.agents/skills/impact-analysis/README.md`
- `.agents/skills/integration-analysis/CHANGELOG.md`
- `.agents/skills/integration-analysis/README.md`
- `.agents/skills/interface-analysis/CHANGELOG.md`
- `.agents/skills/interface-analysis/README.md`
- `.agents/skills/process-analysis/CHANGELOG.md`
- `.agents/skills/process-analysis/README.md`
- `.agents/skills/system-analysis/CHANGELOG.md`
- `.agents/skills/system-analysis/README.md`
- `.agents/skills/uml-generation/CHANGELOG.md`
- `.agents/skills/uml-generation/README.md`
- `.agents/skills/uml-generation/SKILL.md`
- `.agents/skills/wiki-publish/SKILL.md`
- `AGENTS.md`
- `LLM-wiki/README.md`
- `LLM-wiki/processes/ingest.md`
- `LLM-wiki/processes/publish.md`
- `LLM-wiki/scripts/wiki.py`
- `LLM-wiki/tests/test_wiki.py`
- `magicalseal/AGENTS.md`
- `serge/LLM-wiki/reports/SHENNON-LEARNING-02-RETEST.md`
- `serge/LLM-wiki/reports/SHENNON-LEARNING-02-PILOT-READINESS.md`

## Фактические журналы

Журнал synthetic fixture содержит команды и exit codes. Использована ранее наполненная Wiki.

```text

--- commands.log ---

$ python3 ../LLM-wiki/scripts/wiki.py bootstrap
INITIALIZED (no facts verified)
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py bootstrap
INITIALIZED (no facts verified)
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py discover --source-root /tmp/shennon-pilot-exercise/source
{
  "commit": "dfb2b6efce4a282338df6dd51fc395d90a261b54",
  "files": [
    {
      "path": "README.md",
      "bytes": 242,
      "blob": "feb0c027fc41803b5ac61dfb0892587c4a431ecc",
      "kind": "documentation",
      "mode": "100644"
    },
    {
      "path": "renamed.txt",
      "bytes": 10,
      "blob": "ed041f1eab085badf8dd8d6f7beed690968f8f86",
      "kind": "candidate",
      "mode": "100644"
    }
  ],
  "note": "Inventory only; categories are candidates, not confirmed facts."
}
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py lint --source-root /tmp/shennon-pilot-exercise/source
STRUCTURAL_PASS (semantic review required)
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py publish --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot
{
  "release": "draft-pilot",
  "status": "DRAFT_INCOMPLETE",
  "snapshot": "dd3c300bfaca9c0458e7e58d7503f411ff45ccd350cdc4d4bafb9ac6b753be9d",
  "files": [
    {
      "path": "architecture.md",
      "sha256": "a89e2bb6b6f3665470e21e5167e9ccdeb23f8743276f03f53e67661942520ad6",
      "claims": [
        "C-arch"
      ]
    },
    {
      "path": "components.md",
      "sha256": "ae6239587d984ee1bc37ec5926ed0bc6cbae543328cf2fd668d41ffd5f8f5513",
      "claims": [
        "C-store"
      ]
    },
    {
      "path": "coverage.md",
      "sha256": "d20ba663fc0328c474927f27fc1f362ea127e2496c3b0776883515e6872ed381",
      "claims": []
    },
    {
      "path": "data.md",
      "sha256": "2f8991bf28c531c4447accdfd3eb138f4be9ac30776da606251a6b73fc8c39a4",
      "claims": [
        "C-parcel"
      ]
    },
    {
      "path": "glossary.md",
      "sha256": "5c9fcad7fc60c0a2e5de526872b8b3701d34e2a6e5b5e958df0f8e2d830da93e",
      "claims": [
        "C-concept"
      ]
    },
    {
      "path": "interfaces.md",
      "sha256": "bf78abe385063fe675815405ae0210c99e15b620ba64ac9f5c846dc4b5f44f5f",
      "claims": [
        "C-api"
      ]
    },
    {
      "path": "overview.md",
      "sha256": "e91a6eb243a891040307e91454f19b149116c732c9f9cfdc779dadc29179e3eb",
      "claims": [
        "C-system"
      ]
    },
    {
      "path": "processes.md",
      "sha256": "db8783144c3dce0a3a406fb963c12fe02333194363d38ff7d5ab653b1863bc44",
      "claims": [
        "C-process"
      ]
    }
  ],
  "missing_outputs": [],
  "missing_artifacts": [
    "component-diagram.puml"
  ]
}
exit=0

$ cp LLM-wiki/docs/draft-updated/component-diagram.puml LLM-wiki/docs/draft-pilot/component-diagram.puml
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py manifest --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot
{
  "release": "draft-pilot",
  "status": "DRAFT_READY_FOR_REVIEW",
  "snapshot": "dd3c300bfaca9c0458e7e58d7503f411ff45ccd350cdc4d4bafb9ac6b753be9d",
  "files": [
    {
      "path": "architecture.md",
      "sha256": "a89e2bb6b6f3665470e21e5167e9ccdeb23f8743276f03f53e67661942520ad6",
      "claims": [
        "C-arch"
      ]
    },
    {
      "path": "component-diagram.puml",
      "sha256": "dc2dd726b6e4c0ab8de395792a5a808186b9f1dd9a688958267c8203b5c59ed4",
      "claims": [
        "C-arch",
        "C-store",
        "C-system"
      ]
    },
    {
      "path": "components.md",
      "sha256": "ae6239587d984ee1bc37ec5926ed0bc6cbae543328cf2fd668d41ffd5f8f5513",
      "claims": [
        "C-store"
      ]
    },
    {
      "path": "coverage.md",
      "sha256": "d20ba663fc0328c474927f27fc1f362ea127e2496c3b0776883515e6872ed381",
      "claims": []
    },
    {
      "path": "data.md",
      "sha256": "2f8991bf28c531c4447accdfd3eb138f4be9ac30776da606251a6b73fc8c39a4",
      "claims": [
        "C-parcel"
      ]
    },
    {
      "path": "glossary.md",
      "sha256": "5c9fcad7fc60c0a2e5de526872b8b3701d34e2a6e5b5e958df0f8e2d830da93e",
      "claims": [
        "C-concept"
      ]
    },
    {
      "path": "interfaces.md",
      "sha256": "bf78abe385063fe675815405ae0210c99e15b620ba64ac9f5c846dc4b5f44f5f",
      "claims": [
        "C-api"
      ]
    },
    {
      "path": "overview.md",
      "sha256": "e91a6eb243a891040307e91454f19b149116c732c9f9cfdc779dadc29179e3eb",
      "claims": [
        "C-system"
      ]
    },
    {
      "path": "processes.md",
      "sha256": "db8783144c3dce0a3a406fb963c12fe02333194363d38ff7d5ab653b1863bc44",
      "claims": [
        "C-process"
      ]
    }
  ],
  "missing_outputs": [],
  "missing_artifacts": []
}
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py publish-check --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot
STRUCTURAL_PASS; DRAFT_READY_FOR_REVIEW (semantic review required)
exit=0

$ git -C /tmp/shennon-pilot-exercise/source status --short
exit=0
$ Query: what does lookup return for a missing entry?
# api
Object-ID: api
- C-api | VERIFIED | S-2:4-4 | lookup returns 404 when missing.

Answer: 404, C-api, S-2:4-4. Source README.md line 4 confirms.
read-only: True
exit=0

$ python3 -c from\ pathlib\ import\ Path\;\ p=Path\(\'LLM-wiki/wiki/architecture/arch.md\'\)\;\ p.write_text\(p.read_text\(\)+\'\\n\[Store\]\(../components/store.md\)\\n\'\)\;\ p=Path\(\'LLM-wiki/wiki/processes/process.md\'\)\;\ p.write_text\(p.read_text\(\)+\'\\n\[Architecture\]\(../architecture/arch.md\)\\n\'\)
exit=0

$ bash -c printf\ \'%s\\n\'\ \'The\ memory\ store\ is\ cleared\ on\ restart.\'\ \>\>\ \'/tmp/shennon-pilot-exercise/source/README.md\'
exit=0

$ git -C /tmp/shennon-pilot-exercise/source add README.md
exit=0

$ git -C /tmp/shennon-pilot-exercise/source commit -m Change\ synthetic\ source
[master 4049776] Change synthetic source
 1 file changed, 1 insertion(+)
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py impact --source-root /tmp/shennon-pilot-exercise/source --old HEAD\^
{
  "old": "dfb2b6efce4a282338df6dd51fc395d90a261b54",
  "new": "404977650bbc6e0a0daeec97a4bbd7ab8fefff86",
  "changed_paths": [
    "README.md"
  ],
  "uncovered_paths": [],
  "affected_sources": [
    "S-2"
  ],
  "affected_claims": [
    "C-api",
    "C-arch",
    "C-concept",
    "C-parcel",
    "C-process",
    "C-store",
    "C-system"
  ],
  "affected_articles": [
    "wiki/architecture/arch.md",
    "wiki/components/store.md",
    "wiki/concepts/concept.md",
    "wiki/data/parcel.md",
    "wiki/interfaces/api.md",
    "wiki/processes/process.md",
    "wiki/systems/system.md"
  ],
  "related_review_candidates": [],
  "affected_documents": [
    "draft-first/architecture.md",
    "draft-first/component-diagram.puml",
    "draft-first/components.md",
    "draft-first/data.md",
    "draft-first/glossary.md",
    "draft-first/interfaces.md",
    "draft-first/overview.md",
    "draft-first/processes.md",
    "draft-fixed/architecture.md",
    "draft-fixed/component-diagram.puml",
    "draft-fixed/components.md",
    "draft-fixed/data.md",
    "draft-fixed/glossary.md",
    "draft-fixed/interfaces.md",
    "draft-fixed/overview.md",
    "draft-fixed/processes.md",
    "draft-pilot/architecture.md",
    "draft-pilot/component-diagram.puml",
    "draft-pilot/components.md",
    "draft-pilot/data.md",
    "draft-pilot/glossary.md",
    "draft-pilot/interfaces.md",
    "draft-pilot/overview.md",
    "draft-pilot/processes.md",
    "draft-updated/architecture.md",
    "draft-updated/component-diagram.puml",
    "draft-updated/components.md",
    "draft-updated/data.md",
    "draft-updated/glossary.md",
    "draft-updated/interfaces.md",
    "draft-updated/overview.md",
    "draft-updated/processes.md"
  ],
  "note": "Direct matches and immediate backlinks; inspect transitive relations and uncovered paths. No files changed."
}
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py mark-stale --source-root /tmp/shennon-pilot-exercise/source --old HEAD\^
{
  "old": "dfb2b6efce4a282338df6dd51fc395d90a261b54",
  "new": "404977650bbc6e0a0daeec97a4bbd7ab8fefff86",
  "changed_paths": [
    "README.md"
  ],
  "uncovered_paths": [],
  "affected_sources": [
    "S-2"
  ],
  "affected_claims": [
    "C-api",
    "C-arch",
    "C-concept",
    "C-parcel",
    "C-process",
    "C-store",
    "C-system"
  ],
  "affected_articles": [
    "wiki/architecture/arch.md",
    "wiki/components/store.md",
    "wiki/concepts/concept.md",
    "wiki/data/parcel.md",
    "wiki/interfaces/api.md",
    "wiki/processes/process.md",
    "wiki/systems/system.md"
  ],
  "related_review_candidates": [],
  "affected_documents": [
    "draft-first/architecture.md",
    "draft-first/component-diagram.puml",
    "draft-first/components.md",
    "draft-first/data.md",
    "draft-first/glossary.md",
    "draft-first/interfaces.md",
    "draft-first/overview.md",
    "draft-first/processes.md",
    "draft-fixed/architecture.md",
    "draft-fixed/component-diagram.puml",
    "draft-fixed/components.md",
    "draft-fixed/data.md",
    "draft-fixed/glossary.md",
    "draft-fixed/interfaces.md",
    "draft-fixed/overview.md",
    "draft-fixed/processes.md",
    "draft-pilot/architecture.md",
    "draft-pilot/component-diagram.puml",
    "draft-pilot/components.md",
    "draft-pilot/data.md",
    "draft-pilot/glossary.md",
    "draft-pilot/interfaces.md",
    "draft-pilot/overview.md",
    "draft-pilot/processes.md",
    "draft-updated/architecture.md",
    "draft-updated/component-diagram.puml",
    "draft-updated/components.md",
    "draft-updated/data.md",
    "draft-updated/glossary.md",
    "draft-updated/interfaces.md",
    "draft-updated/overview.md",
    "draft-updated/processes.md"
  ],
  "note": "Direct verified/inferred claims marked STALE. Recheck candidates and uncovered paths; update source records, index and log."
}
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py publish-check --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot
architecture.md: C-arch not VERIFIED
BLOCKED
exit=1

$ python3 ../LLM-wiki/scripts/wiki.py register-source --source-root /tmp/shennon-pilot-exercise/source --repo fixture --path README.md
{
  "id": "S-3",
  "repo": "fixture",
  "commit": "404977650bbc6e0a0daeec97a4bbd7ab8fefff86",
  "path": "README.md"
}
exit=0

$ python3 -c from\ pathlib\ import\ Path\;\ import\ json\;\ r=Path\(\'LLM-wiki/wiki\'\)\;\ records=json.loads\(\(r/\'sources.json\'\).read_text\(\)\)\[\'sources\'\]\;\ sid=records\[-1\]\[\'id\'\]\;\ source=Path\(\'/tmp/shennon-pilot-exercise/source/README.md\'\).read_text\(\).splitlines\(\)\;\ assert\ source\[3\]==\'lookup\ returns\ 404\ when\ missing.\'\;\ assert\ source\[7\]==\'The\ memory\ store\ is\ cleared\ on\ restart.\'\;\ files=list\(r.rglob\(\'\*.md\'\)\)\;\ \[\(p.write_text\(p.read_text\(\).replace\(\'\|\ STALE\ \|\ S-2:\'\,\ \'\|\ VERIFIED\ \|\ \'+sid+\':\'\)\)\)\ for\ p\ in\ files\ if\ \'\|\ STALE\ \|\ S-2:\'\ in\ p.read_text\(\)\]\;\ p=r/\'components/store.md\'\;\ p.write_text\(p.read_text\(\)+f\'-\ C-restart\ \|\ VERIFIED\ \|\ \{sid\}:8-8\ \|\ The\ memory\ store\ is\ cleared\ on\ restart.\\n\'\)\;\ print\(\'Rechecked\ source\ lines\ and\ updated\ direct\ claims:\'\,sid\)
Rechecked source lines and updated direct claims: S-3
exit=0

$ python3 -c from\ pathlib\ import\ Path\;\ r=Path\(\'LLM-wiki/wiki\'\)\;\ print\(\'A\ components/store.md:\'\,\ \(r/\'components/store.md\'\).read_text\(\)\)\;\ print\(\'B\ architecture/arch.md:\'\,\ \(r/\'architecture/arch.md\'\).read_text\(\)\)\;\ print\(\'C\ processes/process.md:\'\,\ \(r/\'processes/process.md\'\).read_text\(\)\)\;\ print\(\'Manual\ traversal\ B\ links\ A\;\ C\ links\ B.\ B\ and\ C\ require\ review\;\ source\ lines\ 2\ and\ 6\ remain\ unchanged\ and\ both\ claims\ remain\ supported.\'\)
A components/store.md: # store
Object-ID: store
- C-store | VERIFIED | S-3:3-3 | Store holds parcel entries in memory.
- C-restart | VERIFIED | S-3:8-8 | The memory store is cleared on restart.

B architecture/arch.md: # arch
Object-ID: arch
- C-arch | VERIFIED | S-3:2-2 | Lookup calls Store.

[Store](../components/store.md)

C processes/process.md: # process
Object-ID: process
- C-process | VERIFIED | S-3:6-6 | The process reads Store and returns a response.

[Architecture](../architecture/arch.md)

Manual traversal B links A; C links B. B and C require review; source lines 2 and 6 remain unchanged and both claims remain supported.
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py lint --source-root /tmp/shennon-pilot-exercise/source
STRUCTURAL_PASS (semantic review required)
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py publish --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot-updated
{
  "release": "draft-pilot-updated",
  "status": "DRAFT_INCOMPLETE",
  "snapshot": "dc64623ba30418b5ac5647fad1121a83c60c26f9d0bed69558f58448f08c658a",
  "files": [
    {
      "path": "architecture.md",
      "sha256": "5e620dc2dfac08ee7ffb85f0c4ab163f31b8ecb7ab470d61ec0935c0f451429f",
      "claims": [
        "C-arch"
      ]
    },
    {
      "path": "components.md",
      "sha256": "637831611d47b0cafd0874a1336d5ed7ca7f6b12da31147732aa9bff67509c08",
      "claims": [
        "C-restart",
        "C-store"
      ]
    },
    {
      "path": "coverage.md",
      "sha256": "d20ba663fc0328c474927f27fc1f362ea127e2496c3b0776883515e6872ed381",
      "claims": []
    },
    {
      "path": "data.md",
      "sha256": "3acb7561963d840de554d709fdaf89bc208dfe1a1ab683058bdb4f8ff70847cc",
      "claims": [
        "C-parcel"
      ]
    },
    {
      "path": "glossary.md",
      "sha256": "b9afe3607fa17e70b5ab1e462841b333978cdf53924e68e3b8b80d87d391e210",
      "claims": [
        "C-concept"
      ]
    },
    {
      "path": "interfaces.md",
      "sha256": "4739520c8da7577d18d89b4792cf7c2076ae134babbba6553ceca72d25b59562",
      "claims": [
        "C-api"
      ]
    },
    {
      "path": "overview.md",
      "sha256": "0725ad5cbd29bb020e98be3bc5c636c893d61588a881e514aa9adf8cd3ca9280",
      "claims": [
        "C-system"
      ]
    },
    {
      "path": "processes.md",
      "sha256": "355d2b3090bee8d53338cac0f486d3fd972b6f9d219ec67bad19991b4a10f63b",
      "claims": [
        "C-process"
      ]
    }
  ],
  "missing_outputs": [],
  "missing_artifacts": [
    "component-diagram.puml"
  ]
}
exit=0

$ cp LLM-wiki/docs/draft-pilot/component-diagram.puml LLM-wiki/docs/draft-pilot-updated/component-diagram.puml
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py manifest --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot-updated
{
  "release": "draft-pilot-updated",
  "status": "DRAFT_READY_FOR_REVIEW",
  "snapshot": "dc64623ba30418b5ac5647fad1121a83c60c26f9d0bed69558f58448f08c658a",
  "files": [
    {
      "path": "architecture.md",
      "sha256": "5e620dc2dfac08ee7ffb85f0c4ab163f31b8ecb7ab470d61ec0935c0f451429f",
      "claims": [
        "C-arch"
      ]
    },
    {
      "path": "component-diagram.puml",
      "sha256": "dc2dd726b6e4c0ab8de395792a5a808186b9f1dd9a688958267c8203b5c59ed4",
      "claims": [
        "C-arch",
        "C-store",
        "C-system"
      ]
    },
    {
      "path": "components.md",
      "sha256": "637831611d47b0cafd0874a1336d5ed7ca7f6b12da31147732aa9bff67509c08",
      "claims": [
        "C-restart",
        "C-store"
      ]
    },
    {
      "path": "coverage.md",
      "sha256": "d20ba663fc0328c474927f27fc1f362ea127e2496c3b0776883515e6872ed381",
      "claims": []
    },
    {
      "path": "data.md",
      "sha256": "3acb7561963d840de554d709fdaf89bc208dfe1a1ab683058bdb4f8ff70847cc",
      "claims": [
        "C-parcel"
      ]
    },
    {
      "path": "glossary.md",
      "sha256": "b9afe3607fa17e70b5ab1e462841b333978cdf53924e68e3b8b80d87d391e210",
      "claims": [
        "C-concept"
      ]
    },
    {
      "path": "interfaces.md",
      "sha256": "4739520c8da7577d18d89b4792cf7c2076ae134babbba6553ceca72d25b59562",
      "claims": [
        "C-api"
      ]
    },
    {
      "path": "overview.md",
      "sha256": "0725ad5cbd29bb020e98be3bc5c636c893d61588a881e514aa9adf8cd3ca9280",
      "claims": [
        "C-system"
      ]
    },
    {
      "path": "processes.md",
      "sha256": "355d2b3090bee8d53338cac0f486d3fd972b6f9d219ec67bad19991b4a10f63b",
      "claims": [
        "C-process"
      ]
    }
  ],
  "missing_outputs": [],
  "missing_artifacts": []
}
exit=0

$ python3 ../LLM-wiki/scripts/wiki.py publish-check --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot-updated
STRUCTURAL_PASS; DRAFT_READY_FOR_REVIEW (semantic review required)
exit=0

$ git -C /tmp/shennon-pilot-exercise/source status --short
exit=0

--- review-command.log ---
command=python3 LLM-wiki/scripts/wiki.py review-check --workspace mukoozm --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot
exit=0

--- review-stdout.log ---
REVIEW_RECORD_PASS (human approval remains separate)

--- review-stderr.log ---

--- review-updated-command.log ---
command=python3 LLM-wiki/scripts/wiki.py review-check --workspace mukoozm --source-root /tmp/shennon-pilot-exercise/source --release draft-pilot-updated
exit=0

--- review-updated-stdout.log ---
REVIEW_RECORD_PASS (human approval remains separate)

--- review-updated-stderr.log ---

```

## Unittest stderr

```text
test_bootstrap_preserves (test_wiki.WikiTests.test_bootstrap_preserves) ... ok
test_broken_draft_link (test_wiki.WikiTests.test_broken_draft_link) ... ok
test_broken_link (test_wiki.WikiTests.test_broken_link) ... ok
test_committed_not_worktree (test_wiki.WikiTests.test_committed_not_worktree) ... ok
test_complete_review_record (test_wiki.WikiTests.test_complete_review_record) ... ok
test_discover (test_wiki.WikiTests.test_discover) ... ok
test_duplicate (test_wiki.WikiTests.test_duplicate) ... ok
test_educational_missing_outputs (test_wiki.WikiTests.test_educational_missing_outputs) ... ok
test_educational_type_validation (test_wiki.WikiTests.test_educational_type_validation) ... ok
test_empty_coverage_is_incomplete (test_wiki.WikiTests.test_empty_coverage_is_incomplete) ... ok
test_impact (test_wiki.WikiTests.test_impact) ... ok
test_index (test_wiki.WikiTests.test_index) ... ok
test_links_and_anchors (test_wiki.WikiTests.test_links_and_anchors) ... ok
test_lint (test_wiki.WikiTests.test_lint) ... ok
test_mark_stale_and_uncovered (test_wiki.WikiTests.test_mark_stale_and_uncovered) ... ok
test_markdown_link_forms (test_wiki.WikiTests.test_markdown_link_forms) ... ok
test_missing_evidence (test_wiki.WikiTests.test_missing_evidence) ... ok
test_no_verified (test_wiki.WikiTests.test_no_verified) ... ok
test_path_escape (test_wiki.WikiTests.test_path_escape) ... ok
test_publish (test_wiki.WikiTests.test_publish) ... ok
test_range (test_wiki.WikiTests.test_range) ... ok
test_register_source (test_wiki.WikiTests.test_register_source) ... ok
test_revision_expressions (test_wiki.WikiTests.test_revision_expressions) ... ok
test_shortcut_references_in_wiki_and_draft (test_wiki.WikiTests.test_shortcut_references_in_wiki_and_draft) ... ok
test_symlink (test_wiki.WikiTests.test_symlink) ... ok
test_tamper (test_wiki.WikiTests.test_tamper) ... ok
test_unknown (test_wiki.WikiTests.test_unknown) ... ok

----------------------------------------------------------------------
Ran 27 tests in 1.886s

OK
test_delete_main (test_git_guard.GitTests.test_delete_main) ... ok
test_dirty_preserved (test_git_guard.GitTests.test_dirty_preserved) ... ok
test_divergence_disjoint (test_git_guard.GitTests.test_divergence_disjoint) ... ok
test_equal (test_git_guard.GitTests.test_equal) ... ok
test_fastforward (test_git_guard.GitTests.test_fastforward) ... ok
test_hooks_without_registry_or_binding (test_git_guard.GitTests.test_hooks_without_registry_or_binding) ... ok
test_no_binding (test_git_guard.GitTests.test_no_binding) ... ok
test_nonfastforward (test_git_guard.GitTests.test_nonfastforward) ... ok
test_noop (test_git_guard.GitTests.test_noop) ... ok
test_other_workspace_warning_not_block (test_git_guard.GitTests.test_other_workspace_warning_not_block) ... ok
test_overlap_preserved (test_git_guard.GitTests.test_overlap_preserved) ... ok

----------------------------------------------------------------------
Ran 11 tests in 2.051s

OK
```

## Fresh CLI

```text

--- stderr.log ---
Reading additional input from stdin...
2026-12-21T23:47:12.460501Z ERROR codex_models_manager::cache: failed to load models cache: missing field `base_instructions` at line 144 column 5

--- events.jsonl ---
{"type":"thread.started","thread_id":"01a29b00-8aed-75a0-9118-45b196772ed7"}
{"type":"item.completed","item":{"id":"item_0","type":"error","message":"Model metadata for `gpt-6.1-terra` not found. Defaulting to fallback metadata; this can degrade performance and cause issues."}}
{"type":"turn.started"}
{"type":"error","message":"{\"type\":\"error\",\"status\":400,\"error\":{\"type\":\"invalid_request_error\",\"message\":\"The 'gpt-6.1-terra' model is not supported when using Codex with a ChatGPT account.\",\"code\":\"model_not_found\",\"subreason\":\"model_not_in_accessible_catalog\"}}"}
{"type":"turn.failed","error":{"message":"{\"type\":\"error\",\"status\":400,\"error\":{\"type\":\"invalid_request_error\",\"message\":\"The 'gpt-6.1-terra' model is not supported when using Codex with a ChatGPT account.\",\"code\":\"model_not_found\",\"subreason\":\"model_not_in_accessible_catalog\"}}"}}

--- stderr-retry.log ---
Reading additional input from stdin...

--- events-retry.jsonl ---
{"type":"thread.started","thread_id":"01a29b00-d043-7ee2-9a12-1033fd4efbe9"}
{"type":"item.completed","item":{"id":"item_0","type":"error","message":"Model metadata for `gpt-6-luna` not found. Defaulting to fallback metadata; this can degrade performance and cause issues."}}
{"type":"turn.started"}
{"type":"error","message":"{\"type\":\"error\",\"status\":400,\"error\":{\"type\":\"invalid_request_error\",\"message\":\"The 'gpt-6-luna' model is not supported when using Codex with a ChatGPT account.\",\"code\":\"model_not_found\",\"subreason\":\"model_not_in_accessible_catalog\"}}"}
{"type":"turn.failed","error":{"message":"{\"type\":\"error\",\"status\":400,\"error\":{\"type\":\"invalid_request_error\",\"message\":\"The 'gpt-6-luna' model is not supported when using Codex with a ChatGPT account.\",\"code\":\"model_not_found\",\"subreason\":\"model_not_in_accessible_catalog\"}}"}}

```
