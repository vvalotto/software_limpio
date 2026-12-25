# Changelog

Todos los cambios notables de este proyecto se documentarán en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

---

## [Unreleased]

---

## [0.5.1] - 2026-12-25

### 🐛 ArchitectAnalyst

#### Fix #77: dependencias internas ignoradas con imports `from src.<pkg>`

`DependencyGraphBuilder` quitaba el prefijo `src` del nombre de los archivos pero no del de los imports. En los proyectos que importan desde la raíz del repositorio (`from src.pkg.mod import X`) no se registraba ninguna dependencia interna: Ca, Ce e I quedaban en 0, D en `1 - A` ("Zone of Pain" casi garantizada), y no se detectaban ciclos ni violaciones de capas. También afectaba a la cohesión relacional.

**Al actualizar:** en esos proyectos cambian los valores de todas estas métricas y pueden aparecer hallazgos que antes no se veían. La comparación con snapshots anteriores no refleja un cambio del código.

### 🔧 Paquete

- `quality_agents.__version__` informa la versión real (había quedado en `0.1.0`).

---

## [0.5.0] - 2026-09-05

### ✨ CodeGuard — 10 checks (antes 9)

#### Feat #69: `DocstringCheck`

Nuevo check basado en `ast` (sin dependencia externa) que mide cobertura de docstrings en funciones, clases y módulos públicos. Config: `checks.docstrings`, `min_docstring_coverage`.

#### Fix #70 / #71: mypy sin `--cache-dir` y `checks_executed` incorrecto

`TypeCheck` invocaba mypy sin `--cache-dir`, causando timeouts falsos en CI. El campo `summary.checks_executed` no reflejaba la selección real de checks del orquestador (contaba todos los registrados, no los efectivamente ejecutados según prioridad/contexto).

### ✨ DesignReviewer — 17 analyzers (antes 14) + SOLID Scorecard

#### Feat #75: SOLID Scorecard agregado al reporte

Nueva sección `by_solid_principle` en el JSON (siempre las 5 letras S/O/L/I/D con `count` y `analyzers`) y panel Rich "🧭 SOLID Scorecard" en modo texto, agregando los resultados que tienen `solid_principle` asignado.

#### Feat #72: `RefusedBequestAnalyzer` (LSP)

Detecta subclases que vacían el contrato de un método heredado (`pass`/`...`/`raise NotImplementedError`) mientras la clase base tiene una implementación real. Excluye `@abstractmethod`, `ABC`/`Protocol`/`metaclass=ABCMeta` y métodos dunder.

#### Feat #73: `FatInterfaceAnalyzer` (ISP)

Detecta `ABC`/`Protocol` con demasiados métodos abstractos (default 5 → WARNING, x2 → CRITICAL). Para `ABC` cuenta solo `@abstractmethod`; para `Protocol` cuenta todos los métodos del cuerpo.

#### Feat #74: `ConcreteDependencyAnalyzer` (DIP)

Detecta clases que instancian sus propios colaboradores en `__init__` (`self.x = ClaseImportada()`) en vez de recibirlos inyectados. Heurística de confianza baja-media, documentada explícitamente en el mensaje del resultado y en la guía de usuario.

#### Chore #76: limpieza de tags SOLID forzados

`LawOfDemeterAnalyzer` (OCP→`None`) y `LongParameterListAnalyzer` (ISP→`None`) dejan de tagear principios SOLID semánticamente débiles, para no mezclar señales en el SOLID Scorecard ahora que `RefusedBequestAnalyzer`/`FatInterfaceAnalyzer`/`ConcreteDependencyAnalyzer` cubren LSP/ISP/DIP de forma real.

---

## [0.4.0] - 2026-05-27

### ✨ CodeGuard — 10 checks (antes 6)

#### Feat #50 / #51 / #52: `DeadCodeCheck`, `MaintainabilityCheck`, `SpellingCheck`

- **`DeadCodeCheck`** (vulture) — detecta funciones, variables e imports sin usar. WARNING con confianza 60–79%, ERROR con confianza ≥80% (`min_dead_code_confidence`, default: 60).
- **`MaintainabilityCheck`** (radon MI) — índice de mantenibilidad. INFO si MI ≥ umbral, WARNING si 10 ≤ MI < umbral, ERROR si MI < 10.
- **`SpellingCheck`** (codespell) — errores de ortografía en comentarios, docstrings y strings. WARNING, con `spelling_ignore_words` configurable.

### ✨ DesignReviewer — 14 analyzers (antes 12)

#### Feat #54 / #55: `LawOfDemeterAnalyzer`, `PrimitiveObsessionAnalyzer`

- **`LawOfDemeterAnalyzer`** — detecta cadenas de acceso (`a.b.c`) que exceden `max_demeter_depth` (default: 1), violando el principio "solo hablar con los vecinos directos". WARNING.
- **`PrimitiveObsessionAnalyzer`** — detecta uso excesivo de tipos primitivos donde deberían usarse Value Objects (≥3 params del mismo tipo primitivo, default `max_primitive_params`), o paso de `dict`/`Dict` en métodos públicos. WARNING.

### ✨ ArchitectAnalyst — 10 métricas (antes 7)

#### Feat #47 / #48 / #57 / #58 / #49: `layer_roles`, `analysis_depth`, `RelationalCohesionAnalyzer`, `GodPackageAnalyzer`, `CoverageAnalyzer`

- **`layer_roles`** (#47) — calibra `InstabilityAnalyzer` para módulos con comportamiento esperado distinto del patrón estándar (ej. módulos "leaf" en CQRS que no deberían tener dependientes).
- **`analysis_depth`** (#48) — controla la granularidad del paquete usada por `DistanceAnalyzer` y `RelationalCohesionAnalyzer` (default: 1 = primer componente del módulo; 2 = dos componentes, útil en arquitecturas hexagonales).
- **`RelationalCohesionAnalyzer`** (#57) — métrica de Martin H = (R+1)/N (relaciones internas / clases del paquete). WARNING si H < `min_relational_cohesion` (default: 1.5). Rango esperado: 1.5–4.0.
- **`GodPackageAnalyzer`** (#58) — detecta paquetes con demasiada concentración (análogo arquitectónico del God Object): por tamaño (`n_clases > max_package_classes`, default: 20) o por acoplamiento aferente (`Ca > max_package_ca`, default: 10). WARNING.
- **`CoverageAnalyzer`** (#49) — lee `coverage.json` (`pytest --cov --cov-report=json`) y reporta cobertura. WARNING si < `min_coverage` (default: 80%) o si el archivo no existe/es inválido; INFO si cumple el umbral.

### 🏗️ Infrastructure

#### Fix #66: configuración completa de los 3 agentes en `pyproject.toml` (PR #68)

Todas las opciones de `[tool.codeguard]`, `[tool.designreviewer]` y `[tool.architectanalyst]` (incluyendo `checks`, `ai`, `layers`, `layer_roles`) documentadas y con defaults consistentes en `pyproject.toml`.

### ✨ Improvements — Incremento 1: Fundamentos de UX y Configuración

#### Fix #53 / #56: Output agrupado por módulo (`directorio/archivo.py`)

Los formatters de CodeGuard y DesignReviewer agrupaban por paquete (directorio padre), lo que causaba colisiones cuando archivos `__init__.py` de distintos directorios se fusionaban bajo la misma clave.

**Fix:** la clave de agrupación ahora es `directorio/archivo.py` — combinación del directorio padre con el nombre del archivo. Esto garantiza unicidad y mejora la navegabilidad del output.

```
# Antes
📦  codeguard  (24 issues)   ← mezclaba archivos de tres directorios

# Ahora
📄  codeguard/formatter.py  (3 issues)
📄  codeguard/config.py     (1 issue)
📄  shared/__init__.py      (2 issues)
```

En JSON: la sección `by_package` pasó a llamarse `by_module`, con claves `"directorio/archivo.py"`.

#### Fix #60: CodeGuard — toggles por verificación en `[tool.codeguard.checks]`

Las verificaciones individuales (pep8, pylint, security, complexity, types, imports) solo podían habilitarse o deshabilitarse con campos de primer nivel en `[tool.codeguard]`. Esto mezclaba configuración de umbrales con toggles booleanos y no seguía el patrón estándar de subsecciones TOML.

**Fix:** los toggles se movieron a la subsección `[tool.codeguard.checks]`:

```toml
[tool.codeguard.checks]
pep8 = true
pylint = true
security = false   # deshabilitar bandit
complexity = true
types = true
imports = true
```

En YAML:
```yaml
checks:
  security: false
```

> **Nota de migración:** los campos `check_pep8`, `check_pylint`, etc. en `[tool.codeguard]` ya no son válidos. Moverlos a `[tool.codeguard.checks]` sin el prefijo `check_`.

#### Fix #61: DesignReviewer — toggles por analyzer en `[tool.designreviewer.checks]`

```toml
[tool.designreviewer.checks]
cbo = true
fan_out = true
circular_imports = true
lcom = true
wmc = true
dit = true
nop = true
god_object = true
long_method = true
long_parameter_list = true
feature_envy = false   # deshabilitar para este proyecto
data_clumps = false
```

#### Fix #62: ArchitectAnalyst — toggles por métrica en `[tool.architectanalyst.checks]`

```toml
[tool.architectanalyst.checks]
coupling = true
abstractness = true
instability = true
distance = true
dependency_cycles = true
layer_violations = false   # solo si no se declaran capas
```

---

## [0.3.1] - 2026-03-08

### 🐛 Bug Fixes — CodeGuard y DesignReviewer

#### Fix #36 / #39: `exclude_patterns` no se aplicaba en `collect_files`

`collect_files()` de CodeGuard y DesignReviewer ignoraba la configuración `exclude_patterns` porque evaluaba los patrones sobre el path **absoluto** del archivo. En sistemas donde el path del proyecto contiene una carpeta cuyo nombre coincide con un patrón (ej. un usuario llamado `venv`, o un path que incluye `test`), los archivos se excluían incorrectamente.

**Fix:** aplicar `exclude_patterns` sobre la **ruta relativa** al directorio raíz analizado (`f.relative_to(path)`), igual que ya hacía ArchitectAnalyst tras el fix #32.

### ✨ Improvements — CodeGuard y DesignReviewer

#### Fix #38 / #41: CLI acepta múltiples paths como argumentos

`codeguard` y `designreviewer` solo aceptaban un único `PATH`. En proyectos donde el código productivo está distribuido en varios paquetes de primer nivel, era necesario analizar directorio a directorio o desde la raíz (incluyendo `.venv/` y dependencias).

**Fix:** el CLI de ambos agentes ahora acepta uno o más paths (`nargs=-1`). El parent común se calcula automáticamente con `_common_parent()` y se usa como raíz del proyecto para la configuración.

```bash
# Antes (solo un path)
codeguard src/
designreviewer src/

# Ahora (múltiples paquetes explícitos)
codeguard entidades servicios configurador
designreviewer entidades servicios configurador
```

#### Fix #37 / #40: output agrupa resultados por paquete

Los formatters (text y JSON) listaban todos los resultados juntos, mezclando problemas de distintos módulos o paquetes del proyecto. En proyectos con varios paquetes, era difícil priorizar qué módulo atacar primero.

**Fix:** los formatters de CodeGuard y DesignReviewer ahora agrupan los resultados por **paquete** (directorio padre del archivo). En el output text se muestra un encabezado `📦 nombre_paquete (N issues)` antes de cada grupo; en el JSON se agrega la sección `by_package` con resultados indexados por nombre de directorio.

```
📦  servicios  (3 issues)
 ──────────────────────────────────────────────
  Errores (1)     ...
  Advertencias (2) ...

📦  entidades  (1 issue)
 ──────────────────────────────────────────────
  Advertencias (1) ...
```

```json
"by_package": {
  "entidades": [...],
  "servicios": [...]
}
```

### 🐛 Bug Fixes — ArchitectAnalyst

#### Fix #32: `exclude_patterns` no se aplicaba en `collect_files`

`collect_files()` ignoraba completamente la configuración `exclude_patterns`, analizando virtualenvs, `__pycache__` y directorios de tests. En proyectos con `.venv/` dentro del directorio raíz, esto generaba miles de violaciones falsas provenientes de las dependencias instaladas.

**Fix:** filtrar los archivos encontrados usando `exclude_patterns` sobre la **ruta relativa** al directorio raíz (no la ruta absoluta, para evitar falsos positivos en nombres de paths del sistema).

#### Fix #35: clases con `metaclass=ABCMeta` no se detectaban como abstractas

`_is_abstract()` solo revisaba `class_node.bases`, ignorando `class_node.keywords` donde vive el argumento `metaclass=ABCMeta`. Clases definidas con este patrón (Python 3.5+ para compatibilidad con sistemas sin soporte de `ABC` como base directa) reportaban A=0.00, causando D=1.00 CRITICAL en cascade.

**Fix:** revisar también `class_node.keywords` para detectar `metaclass=ABCMeta`. Aplicado en `AbstractnessAnalyzer` y `DistanceAnalyzer`.

### ✨ Improvements — ArchitectAnalyst

#### Fix #33: métricas de Martin (D) calculadas a nivel de paquete

`DistanceAnalyzer` calculaba D por archivo `.py` individual. Cualquier clase concreta tenía A=0, I=0 → D=1.00 → CRITICAL, generando decenas de falsos positivos en proyectos con Clean Architecture.

**Fix:** D se calcula ahora a nivel de **paquete** (directorio de primer nivel), agregando clases y contando dependencias inter-paquete. Alineado con la definición original de Robert C. Martin.

Impacto: proyectos con Clean Architecture pasan de ~33 falsos CRITICAL a métricas accionables.

#### Fix #34: CLI acepta múltiples paquetes como argumentos

`architectanalyst` solo aceptaba un único `PATH`. En proyectos donde los módulos fuente conviven con `.venv/` y herramientas de desarrollo, era imposible analizar solo el código productivo sin workarounds.

**Fix:** el CLI ahora acepta uno o más paths como argumentos. El parent común se usa como raíz del proyecto.

```bash
# Antes (solo un path)
architectanalyst src/

# Ahora (múltiples paquetes explícitos)
architectanalyst entidades servicios_dominio gestores_entidades configurador
```

---

## [0.3.0] - 2026-03-01

### 🎉 ArchitectAnalyst — Análisis Arquitectónico de Fin de Sprint

Tercera release de **Software Limpio**: el agente **ArchitectAnalyst** completamente funcional. Analiza la salud arquitectónica del sistema completo al finalizar un sprint. A diferencia de los otros agentes, **nunca bloquea** — es informativo y estratégico.

### ✨ Added — Funcionalidades Nuevas

#### ArchitectAnalyst — Agente de Arquitectura (Fin de Sprint)

**Infraestructura Modular:**
- Arquitectura de métricas project-wide con auto-discovery (`MetricOrchestrator`)
- Tipos propios: `ArchitectureSeverity` (INFO/WARNING/CRITICAL), `MetricTrend` (IMPROVING/STABLE/DEGRADING), `ArchitectureResult`
- `ProjectMetric` — clase base para métricas cross-module (vs. `Verifiable` que trabaja archivo por archivo)
- `ArchitectAnalystConfig` con umbrales configurables vía `[tool.architectanalyst]`

**5 Métricas de Martin + 2 Estructurales:**

*Métricas de Robert C. Martin:*
- `CouplingAnalyzer` — Ca (Afferent Coupling) y Ce (Efferent Coupling) por módulo (INFO)
- `InstabilityAnalyzer` — I = Ce / (Ca + Ce) por módulo (WARNING si I > 0.8)
- `AbstractnessAnalyzer` — A = clases abstractas / total clases (INFO)
- `DistanceAnalyzer` — D = |A + I - 1| (WARNING si D > 0.3, CRITICAL si D > 0.5)

*Análisis Estructural:*
- `DependencyCyclesAnalyzer` — ciclos en el grafo de imports, algoritmo de Tarjan (CRITICAL)
- `LayerViolationsAnalyzer` — imports que violan la arquitectura en capas declarada en config (CRITICAL)

**Tendencias Históricas:**
- `SnapshotStore` — persiste snapshots en SQLite (`.quality_control/architecture.db`)
- `TrendCalculator` — calcula ↑↓= comparando snapshot actual vs. anterior
- Cada `ArchitectureResult` incluye `MetricTrend` con su símbolo de tendencia

**CLI Completo:**
- Comando `architectanalyst` con opciones `--format`, `--config`, `--sprint-id`
- Exit code **siempre 0** (nunca bloquea — agente informativo)
- Output Rich: tabla con métricas de Martin + columna Trend (↑↓=), sección CRÍTICAS separada
- Output JSON estructurado con `summary.should_block = false` y `trend_available`

### 🧪 Tests

- **271 tests nuevos — 788 tests totales pasando (100%)**
  - 211 tests unitarios de ArchitectAnalyst (infraestructura, métricas, tendencias, CLI)
  - 24 tests E2E con código sintético real (ciclos, capas, Martin metrics)
  - 3 tests de dogfooding sobre el propio proyecto

### 📚 Documentation

- `docs/guias/architectanalyst.md` — Guía de usuario completa (Main Sequence, tendencias, configuración de capas)
- `README.md` — Sección ArchitectAnalyst actualizada
- Diagramas del Main Sequence y tablas de métricas

### 🏗️ Infrastructure

- `pyproject.toml` actualizado a version `0.3.0`
- Entrada CLI `architectanalyst` en entry points
- `[tool.architectanalyst]` en pyproject.toml con umbrales por defecto
- Base de datos SQLite en `.quality_control/architecture.db`

---

## [0.2.0] - 2026-02-21

### 🎉 DesignReviewer — Análisis de Calidad de Diseño

Segunda release de **Software Limpio**: el agente **DesignReviewer** completamente funcional. Analiza el delta de un PR y **puede bloquear el merge** si detecta violaciones críticas de diseño.

### ✨ Added — Funcionalidades Nuevas

#### DesignReviewer — Agente de Diseño (PR Review)

**Infraestructura Modular:**
- Arquitectura de analyzers con auto-discovery (mismo patrón que CodeGuard)
- Tipos propios: `ReviewSeverity` (INFO/WARNING/CRITICAL) y `ReviewResult` con `estimated_effort`
- `AnalyzerOrchestrator` con manejo de errores por analyzer
- `DesignReviewerConfig` con umbrales configurables vía `[tool.designreviewer]`

**12 Analyzers implementados:**

*Acoplamiento:*
- `CBOAnalyzer` — Coupling Between Objects (umbral: 5, CRITICAL)
- `FanOutAnalyzer` — Fan-Out de módulos importados (umbral: 7, WARNING)
- `CircularImportsAnalyzer` — Ciclos de dependencias (CRITICAL)

*Cohesión y Herencia:*
- `LCOMAnalyzer` — Lack of Cohesion of Methods — LCOM4 via AST (umbral: 1, WARNING)
- `WMCAnalyzer` — Weighted Methods per Class via radon (umbral: 20, CRITICAL)
- `DITAnalyzer` — Depth of Inheritance Tree (umbral: 5, CRITICAL)
- `NOPAnalyzer` — Number of Parents / herencia múltiple (umbral: 1, CRITICAL)

*Code Smells + SOLID:*
- `GodObjectAnalyzer` — Clases con demasiados métodos (SRP)
- `LongMethodAnalyzer` — Métodos demasiado largos (SRP)
- `LongParameterListAnalyzer` — Listas de parámetros excesivas (ISP)
- `FeatureEnvyAnalyzer` — Envidia de funcionalidad entre clases (SRP/DIP)
- `DataClumpsAnalyzer` — Grupos de parámetros repetidos (SRP)

**CLI Completo:**
- Comando `designreviewer` con opciones `--format`, `--config`, `--no-ai`
- Exit code 1 si hay violaciones CRITICAL, 0 si no
- Output Rich: panel 🚫 BLOCKING ISSUES separado de ⚠ Advertencias
- Panel ⏱ Deuda Técnica con `estimated_effort` total del changeset
- Output JSON estructurado con `summary.should_block` para CI/CD

**`estimated_effort`:**
- Cada resultado incluye estimación de horas de refactoring
- El reporte muestra el total acumulado del changeset

### 🧪 Tests

- **517 tests pasando (100%)**
  - 20 tests E2E con código sintético real (sin mocks)
  - 18 tests de integración del CLI
  - 15 tests unitarios del formatter
  - 111 tests unitarios de los 12 analyzers
- Dogfooding: `designreviewer src/` corre sin crash sobre el propio proyecto

### 📚 Documentation

- `docs/guias/designreviewer.md` — Guía de usuario completa
- `README.md` — Sección DesignReviewer actualizada
- Tablas de métricas con umbrales y severidades

### 🏗️ Infrastructure

- `pyproject.toml` actualizado a version `0.2.0`
- Entrada CLI `designreviewer` en entry points
- `[tool.designreviewer]` en pyproject.toml con umbrales por defecto

---

## [0.1.0] - 2026-02-18

### 🎉 Primera Release - MVP CodeGuard

Esta es la primera versión pública de **Software Limpio**, incluyendo el agente **CodeGuard** completamente funcional.

### ✨ Added - Funcionalidades Nuevas

#### CodeGuard - Agente de Control de Calidad Pre-commit

**Arquitectura Modular:**
- Sistema modular de checks con auto-discovery
- Clase base `Verifiable` + `ExecutionContext`
- `CheckOrchestrator` con selección contextual inteligente
- 6 checks modulares independientes:
  - `PEP8Check` - Verificación de estilo (flake8)
  - `SecurityCheck` - Detección de vulnerabilidades (bandit)
  - `ComplexityCheck` - Análisis de complejidad ciclomática (radon)
  - `PylintCheck` - Score general de calidad (pylint)
  - `TypeCheck` - Verificación de tipos (mypy)
  - `ImportCheck` - Detección de imports sin usar (pylint)

**CLI Completo:**
- Comando `codeguard` con múltiples opciones
- `--analysis-type` (pre-commit, pr-review, full)
- `--time-budget` para límites de tiempo
- `--format` (text, json)
- `--config` para configuración personalizada

**Configuración Moderna:**
- Soporte `pyproject.toml` → `[tool.codeguard]` (PEP 518)
- Fallback a `.codeguard.yml` (YAML legacy)
- Auto-discovery de configuración
- Configuración de IA opcional (`[tool.codeguard.ai]`)

**Output Profesional:**
- Rich formatter con colores y tablas
- Output JSON estructurado con metadata completa
- Sugerencias contextuales (black, autoflake, etc.)
- Resumen ejecutivo con estadísticas

**Integración con Git:**
- Framework pre-commit con 3 hooks:
  - `codeguard` - Análisis rápido (< 5s)
  - `codeguard-pr` - Análisis PR (~10-15s)
  - `codeguard-full` - Análisis completo (~20-30s)
- Archivo `.pre-commit-hooks.yaml` incluido
- Ejemplo `.pre-commit-config.yaml.example`

**Documentación Completa:**
- Guía de usuario exhaustiva (`docs/guias/codeguard.md`)
- README técnico para contribuidores (`src/quality_agents/codeguard/README.md`)
- Documentación de mantenimiento (`docs/agentes/MANTENIMIENTO_CODEGUARD.md`)
- QUICKSTART.md - Guía de inicio rápido
- Ejemplo funcional completo (`examples/sample_project/`)

**Framework Teórico:**
- Documentación completa de 6 principios fundamentales
- Marco filosófico (4 virtudes, antifragilidad, sistemas complejos)
- Trilogía limpia (Código, Diseño, Arquitectura)
- Nuevo paradigma profesional (4 competencias)

### 🔧 Fixed - Correcciones

- **AIConfig:** Eliminado campo `model` inexistente que causaba errores de configuración

### 🧪 Tests

- **300 tests pasando (100% cobertura)**
  - 245 tests unitarios
  - 39 tests de integración
  - 16 tests end-to-end
- Tests de configuración (pyproject.toml, YAML, defaults)
- Tests de orquestación contextual
- Tests de IA (habilitada/deshabilitada, sin API key)
- Tests de pre-commit framework

### 📚 Documentation

**Documentación de Usuario:**
- `QUICKSTART.md` - Inicio en 5 minutos
- `docs/guias/codeguard.md` - Guía completa (~900 líneas)
- `README.md` - Quick start del proyecto
- `examples/sample_project/` - Proyecto de ejemplo con 23+ problemas

**Documentación Técnica:**
- `src/quality_agents/codeguard/README.md` - Arquitectura técnica (434 líneas)
- `docs/agentes/MANTENIMIENTO_CODEGUARD.md` - Guía de mantenimiento (588 líneas)
- `docs/agentes/decision_arquitectura_checks_modulares.md` - Decisión arquitectónica
- `docs/agentes/guia_implementacion_agentes.md` - Guía para implementadores

**Documentación Teórica:**
- `docs/teoria/fundamentos/` - 6 principios fundamentales
- `docs/teoria/marco_filosofico/` - Marco conceptual
- `docs/teoria/trilogia_limpia/` - Código, Diseño, Arquitectura
- `docs/teoria/nuevo_paradigma/` - Nuevo rol profesional

### 🏗️ Infrastructure

- Estructura de paquete instalable completa
- `pyproject.toml` con build-system moderno
- Entry points CLI para 3 agentes
- Configuración de herramientas (black, isort, mypy, pytest)
- `.pre-commit-hooks.yaml` para framework pre-commit
- MANIFEST.in para distribución
- LICENSE MIT

### 📦 Dependencies

**Core:**
- flake8 >= 6.0.0
- pylint >= 3.0.0
- bandit >= 1.7.5
- mypy >= 1.7.0
- radon >= 6.0.1
- anthropic >= 0.8.0 (IA opcional)
- rich >= 13.7.0 (output profesional)
- click >= 8.1.7 (CLI)
- pyyaml >= 6.0.1
- jinja2 >= 3.1.2
- plotly >= 5.17.0

**Development:**
- pytest >= 7.4.0
- pytest-cov >= 4.1.0
- black >= 23.0.0
- isort >= 5.12.0
- ruff >= 0.1.0

### 🎯 Performance

- Análisis pre-commit: **< 5 segundos** (6 archivos promedio)
- Análisis PR-review: **~10-15 segundos**
- Análisis full: **~20-30 segundos**
- Auto-discovery de checks: **< 0.1 segundos**

### 🚀 Distribution

- Paquete `quality-agents` listo para PyPI
- Versión: 0.1.0
- Python: >= 3.11
- Licencia: MIT

---

## Notas de Versión

### v0.1.0 - CodeGuard MVP

**Estado:** ✅ Completo y listo para producción

**Horas de desarrollo:** ~43 horas

**Commits:** ~50 commits en branch `fase-6-documentacion`

**Líneas de código:**
- Código fuente: ~3,500 líneas
- Tests: ~5,000 líneas
- Documentación: ~8,000 líneas

**Cobertura de tests:** 100% en módulos core

**Compatibilidad:** Python 3.11, 3.12, 3.13

**Plataformas:** macOS, Linux, Windows (experimental)

---

## Links

- [Repositorio](https://github.com/vvalotto/software_limpio)
- [Documentación](https://github.com/vvalotto/software_limpio/tree/main/docs)
- [Issues](https://github.com/vvalotto/software_limpio/issues)
- [PyPI](https://pypi.org/project/quality-agents/) (próximamente)

---

**Software Limpio** - Control de Calidad Automatizado para Python 🚀
