# ai_software_architect

[English](README.md) | Português (Brasil)

Um arquiteto de software com IA que você chama passando os requisitos do produto. Ele analisa os requisitos, modela o domínio, escolhe a arquitetura a partir de atributos de qualidade ranqueados, registra as decisões, faz o modelo de ameaças, desenha diagramas C4, escreve um documento arc42 e passa tudo por um revisor independente. Também pode publicar os diagramas no Lucidchart, draw.io ou Miro e o documento no Google Docs, Confluence ou Notion.

É o irmão focado em arquitetura do `ai_autonomous_development`: mesmo contrato neutro de modelo (`AGENTS.md`), mesmo layout de Agent Skills, mesma disciplina de gates, especializado para arquitetos.

O projeto inteiro (skills, agentes, comandos, templates e ferramentas) está em inglês. Só este arquivo está em português.

## Início rápido

1. Abra este repositório, ou copie `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.claude/`, `tools/`, `mcp/` e `.mcp.json` para o seu projeto.
2. No Claude Code, rode `/architect <requisitos do produto, caminho de arquivo ou link do Google Docs>`.
3. O arquiteto cria `architecture/<slug>/` com requisitos, modelo de domínio (DDD), decisão, ADRs, modelo de ameaças, diagramas C4, documento arc42 e uma revisão com veredito.
4. No final, ele pergunta se deve publicar no Lucidchart, draw.io, Miro, Google Docs, Confluence ou Notion. Nada é publicado sem o seu "sim".
5. Adicione outras ferramentas com `python tools/archkit.py connect lucid google-docs`.

Os requisitos podem ser escritos em qualquer idioma. Os arquivos gerados seguem os templates em inglês.

## O que você recebe

```text
architecture/<slug>/
  requirements.source.md   sua entrada, sem alteração
  requirements.md          objetivos, stakeholders, casos de uso, cenários de atributos de qualidade, utility tree, estimativas
  domain.md                subdomínios, bounded contexts, context map, agregados, eventos, glossário
  decision.md              Decision, Forces, Style, Patterns, Rejected, Data, Integration, Fitness, Risks...
  adr/NNNN-*.md            um registro MADR por decisão significativa
  threat-model.md          fluxo de dados com fronteiras de confiança, ameaças STRIDE / LINDDUN
  guidelines.md            entrega para os desenvolvedores: princípios, padrões, clean code, twelve-factor,
                           testes, secure coding, entrega, definition of done, por contêiner, com IDs do catálogo
  diagrams/*.mmd           C4 de contexto, de contêineres e outros, em Mermaid
  diagrams/workspace.dsl   o mesmo modelo em Structurizr DSL
  arc42.md                 o documento de arquitetura, nas 12 seções do arc42
  review.md                Verdict: accept | changes required, com achados que citam os checks AR-nn
```

## O pipeline

```mermaid
flowchart LR
  in[/Requisitos do produto/] --> ra[requirements-analyst]
  ra -->|perguntas, uma vez| user((Você))
  ra --> dm[domain-modeler]
  dm --> sa[solution-architect]
  sa --> sec[security-architect]
  sec -->|crítica ou alta aberta| sa
  sec --> gw[guidelines-writer]
  gw --> dg[diagrammer]
  dg --> dw[documentation-writer]
  dw --> rv[architecture-reviewer]
  rv -->|changes required, até 3 ciclos| sa
  rv --> chk{archkit check --final}
  chk --> pub[/Publica com o seu sim: Lucid, draw.io, Miro, Google Docs, Confluence, Notion/]
```

Cada gate é um subagente do Claude Code em `.claude/agents/` e é dono de um único arquivo. Outros hosts (Cursor, Codex, Copilot, Gemini CLI) executam a mesma skill, `.agents/skills/architect-workflow/SKILL.md`, numa única sessão.

## Diretrizes para desenvolvedores

O arquiteto não para nas caixas e setas. A etapa 6 escreve `guidelines.md`, a entrega para os times que vão construir o sistema. Para cada contêiner e stack, ele indica os princípios, os padrões de projeto, as regras de clean code, os fatores twelve-factor, o portfólio de testes, os controles de secure coding e as práticas de entrega a aplicar. Cada linha cita um ID do catálogo (por exemplo `DES-SRP`, `TF-03`, `TST-...`, `SCD-...`, `DEL-...`) ou um padrão pelo nome, diz onde se aplica e qual força, requisito ou ameaça o exige. O `archkit check` rejeita um ID que nenhum catálogo define. O documento publicado inclui as diretrizes, e o contrato de agente diz ao time qual template de `stacks/` copiar para o repositório da aplicação como `AGENTS.md`.

## Comandos (Claude Code)

| Comando | O que faz |
| --- | --- |
| `/architect <requirements> [--slug s] [--autonomous]` | Pipeline completo |
| `/adr <package> <decision>` | Um registro de decisão |
| `/guidelines <package> [container]` | Diretrizes para desenvolvedores de um pacote ou contêiner |
| `/diagram <package> [lucid\|drawio\|miro]` | Diagramas, com envio opcional para a ferramenta |
| `/review-architecture <package \| doc \| repo>` | Revisão independente |
| `/publish <package> <targets>` | Publica após confirmação |

`--autonomous` pula as perguntas: o que ficar sem resposta vira premissa registrada.

## Conhecimento

Cada skill diz quando usá-la, o procedimento de decisão, as regras com sinais de violação, os trade-offs, os antipadrões, as linhas que ela acrescenta à decisão e as fontes.

| Área | Skills |
| --- | --- |
| Requisitos | `requirements-analysis`: ISO/IEC 25010, cenários de atributos de qualidade em seis partes, utility tree, ASRs, estimativas, perguntas de esclarecimento |
| Estilos | `architecture-patterns`: em camadas, hexagonal, onion, clean, monólito modular, microsserviços, service-based, SOA, event-driven, space-based, microkernel, pipeline, serverless, cell-based, micro-frontends |
| Domínio | `domain-driven-design`: estratégico (subdomínios, contextos, context maps), tático (agregados, eventos), EventStorming, Domain Storytelling, Event Modeling |
| Dentro de um serviço | `hexagonal-architecture`: ports and adapters, onion, clean architecture, princípios de componentes, verificação por stack |
| Distribuição | `microservices`, `event-driven` (outbox, sagas, event sourcing, CQRS, brokers, CloudEvents, AsyncAPI), `api-design` (REST, gRPC, GraphQL, versionamento, RFC 9457) |
| Dados e nuvem | `data-architecture` (CAP/PACELC, escolha de armazenamento, cache, data mesh, privacidade e LGPD), `cloud-well-architected` (frameworks AWS, Azure e Google Cloud, SLOs, DR, FinOps), `twelve-factor` |
| Escala | `resilience-at-scale`: planos de controle e de dados, static stability, constant work, shuffle sharding, load shedding por prioridade, concorrência adaptativa, hedged requests, retry budgets, deterministic simulation testing |
| IA e ML | `ai-llm-systems` (escada de complexidade, variantes de RAG, LLM gateway, padrões de agentes, tools e MCP, fronteiras contra prompt injection, avaliação), `ml-systems` (maturidade de MLOps, feature store, modos de serving, rollout com shadow e A/B, ranking em dois estágios, monitoramento de drift) |
| Padrões de código | `design-patterns`: os 23 do Gang of Four e padrões posteriores |
| Segurança | `security-architecture` (zero trust, STRIDE, LINDDUN, identidade, ReBAC, multi-tenancy, cadeia de suprimentos), `cybersecurity` (OWASP Top 10:2025, API, LLM, Agentic) |
| Regulação | `regulatory-compliance`: UE (GDPR, NIS2, DORA, AI Act, Data Act, CRA), Reino Unido, leis federais e estaduais dos EUA (HIPAA, GLBA, COPPA, CCPA/CPRA e outras), Canadá, LGPD e América Latina, Ásia-Pacífico (PIPL, DPDP, APPI), Oriente Médio e África; PCI DSS, SOC 2, ISO 27001/27701/42001; matriz obrigação → controle |
| Mudança e qualidade | `evolution-migration` (strangler fig, branch by abstraction, 7 Rs), `architecture-evaluation` (ATAM, CBAM, fitness functions, checklist AR-01..AR-57) |
| Organização | `enterprise-sociotechnical`: TOGAF ADM, ArchiMate, mapas de capacidades, Team Topologies, Lei de Conway, Wardley maps |
| Princípios | `engineering-principles`: SOLID, DRY, KISS, YAGNI, Lei de Demeter, GRASP, CUPID e outros, com IDs |
| Entrega para desenvolvedores | `developer-guidelines` escreve `guidelines.md` a partir de `clean-code` (Clean Code, Four Rules of Simple Design, Object Calisthenics, code smells, refatorações), `design-patterns`, `twelve-factor` (e além), `testing-strategy` (TDD, BDD, portfólio de testes, contrato, mutação, property-based), `secure-coding` (OWASP ASVS, Proactive Controls, CWE Top 25), `delivery-practices` (trunk-based, Conventional Commits, SemVer, CI/CD, DORA, observabilidade) |
| Stacks | `kotlin-spring`, `java-spring`, `react-frontend`, `rust-backend`, `python-backend`, `go-backend`, mais `stacks/<stack>/AGENTS.template.md` para o repositório da aplicação |
| Saída | `architecture-documentation` (arc42, C4, ISO 42010, ADRs, publicação), `architecture-diagrams` (C4 em Mermaid, Structurizr, PlantUML; conectores) |

## Conectores

Todos os conectores estão listados uma única vez em [mcp/connectors.json](mcp/connectors.json).

| Conector | Uso | Padrão |
| --- | --- | --- |
| `drawio` | Abre Mermaid, C4, CSV ou XML do draw.io no editor draw.io (local, os dados ficam no fragmento da URL) | sim |
| `lucid` | Cria, busca, exporta e compartilha diagramas do Lucidchart (OAuth) | sim |
| `context7` | Documentação atualizada de frameworks e serviços de nuvem | sim |
| `lucid-readonly`, `drawio-hosted`, `miro` | Lucid só leitura, draw.io inline, quadros do Miro | não |
| `google-docs`, `google-drive`, `google-slides`, `google-sheets` | Ler PRDs, escrever o documento de arquitetura, apresentações de revisão, planilhas de custo | não |
| `atlassian`, `notion` | Páginas no Confluence, links com o Jira, páginas no Notion | não |

```powershell
python tools/archkit.py connect --list
```

```powershell
python tools/archkit.py connect lucid miro atlassian notion --scope user
```

Os servidores do Google Workspace exigem um OAuth client do seu projeto no Google Cloud. Ative a API do Docs, Drive, Slides ou Sheets e o serviço MCP correspondente, e cadastre o redirect URI `http://localhost:8765/callback`. Defina `GOOGLE_OAUTH_CLIENT_ID` e `MCP_CLIENT_SECRET` no seu ambiente e rode:

```powershell
python tools/archkit.py connect google-docs google-drive --scope user
```

Depois rode `/mcp` no Claude Code para fazer login. No app desktop ou web do Claude, você também pode adicionar Lucid, Miro, Notion, Atlassian e Google Docs pelo diretório de conectores.

Segurança: nada é publicado sem o seu "sim" no chat; documentos novos são privados; segredos e dados pessoais são removidos antes; o repositório continua sendo a fonte da verdade.

## Ferramentas

```powershell
python tools/archkit.py new checkout --title "Checkout" --requirements prd.md
```

```powershell
python tools/archkit.py adr checkout "Use an outbox for order events"
```

```powershell
python tools/archkit.py check architecture/checkout --final
```

```powershell
python tools/archkit.py validate
```

```powershell
python -m unittest discover -s tests
```

O `check` falha quando encontra:

- qualquer placeholder `TODO(architect)`;
- uma linha de decisão faltando;
- mais de três forças;
- lacunas na numeração dos ADRs ou seções faltando neles;
- tipo de diagrama Mermaid desconhecido;
- nenhum cenário de atributo de qualidade.

Com `--final`, também falha quando a decisão não está aprovada, quando há uma ameaça crítica ou alta aberta, ou quando a revisão não aceitou.

## Estrutura do repositório

```text
AGENTS.md                     o contrato que todo host segue
CLAUDE.md                     roteador do Claude Code: comandos, skills, subagentes
.agents/skills/               conhecimento e procedimentos (Agent Skills)
.claude/agents/               um subagente por gate
.claude/commands/             /architect, /adr, /diagram, /review-architecture, /publish
mcp/connectors.json           todos os conectores MCP, uma vez
.mcp.json, .cursor/, .vscode/ conectores padrão por host
stacks/                       templates de AGENTS.md para os repositórios das aplicações
tools/archkit.py              scaffold, check, connect, validate (Python stdlib)
tests/                        testes unitários e o único pacote de exemplo
memory/                       regras aprendidas
docs/architecture.md          decisões sobre este repositório
```

Requer Python 3.10+ e, para os conectores stdio, Node.js (`npx`).
