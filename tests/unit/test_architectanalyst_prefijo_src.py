"""
Tests del prefijo `src` en los imports internos (issue #77).

Un proyecto puede importar sus propios módulos desde la raíz del repositorio
(`from src.mipkg.core import X`) o desde la raíz del paquete
(`from mipkg.core import X`). Las métricas deben dar lo mismo en los dos casos.

Ticket: #77
Fecha: 2026-12-25
"""

from pathlib import Path
from typing import Dict, Set

import pytest

from quality_agents.architectanalyst.config import ArchitectAnalystConfig, LayersConfig
from quality_agents.architectanalyst.metrics.coupling_analyzer import CouplingAnalyzer
from quality_agents.architectanalyst.metrics.dependency_cycles_analyzer import (
    DependencyCyclesAnalyzer,
)
from quality_agents.architectanalyst.metrics.dependency_graph import (
    DependencyGraph,
    DependencyGraphBuilder,
)
from quality_agents.architectanalyst.metrics.distance_analyzer import DistanceAnalyzer
from quality_agents.architectanalyst.metrics.layer_violations_analyzer import (
    LayerViolationsAnalyzer,
)

PREFIJOS = ["", "src."]


def _crear_proyecto(raiz: Path, archivos: Dict[str, str]) -> Path:
    for ruta, contenido in archivos.items():
        archivo = raiz / "src" / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(contenido, encoding="utf-8")
    return raiz


def _proyecto_en_capas(raiz: Path, prefijo: str) -> Path:
    """`web` depende de `dominio`; `dominio` no depende de nadie."""
    return _crear_proyecto(
        raiz,
        {
            "dominio/__init__.py": "",
            "dominio/core.py": "class Core:\n    pass\n",
            "web/__init__.py": "",
            "web/api.py": f"from {prefijo}dominio.core import Core\nclass Api:\n    pass\n",
        },
    )


def _grafo(project_path: Path) -> DependencyGraph:
    return DependencyGraphBuilder().build(project_path, list(project_path.rglob("*.py")))


@pytest.mark.parametrize("prefijo", PREFIJOS)
@pytest.mark.parametrize("desde_src", [False, True])
def test_registra_la_dependencia_con_y_sin_prefijo(
    tmp_path: Path, prefijo: str, desde_src: bool
) -> None:
    raiz = _proyecto_en_capas(tmp_path, prefijo)
    grafo = _grafo(raiz / "src" if desde_src else raiz)

    assert grafo.efferent_coupling("web.api") == {"dominio.core"}
    assert grafo.afferent_coupling("dominio.core") == {"web.api"}


@pytest.mark.parametrize(
    ("sentencia", "esperado"),
    [
        ("import src.dominio.core", {"dominio.core"}),
        ("from src import dominio", {"dominio"}),
        ("from src import dominio as d, web", {"dominio", "web"}),
        ("from src import *", set()),
        ("import src", set()),
        ("from srcset.dominio import x", set()),
        ("from externa.src.dominio import x", set()),
    ],
)
def test_formas_de_importar(tmp_path: Path, sentencia: str, esperado: Set[str]) -> None:
    raiz = _proyecto_en_capas(tmp_path, "src.")
    (raiz / "src" / "main.py").write_text(f"{sentencia}\n", encoding="utf-8")

    assert _grafo(raiz).efferent_coupling("main") == esperado


@pytest.mark.parametrize("prefijo", PREFIJOS)
def test_acoplamiento_informa_ca_y_ce(tmp_path: Path, prefijo: str) -> None:
    raiz = _proyecto_en_capas(tmp_path, prefijo)
    resultados = CouplingAnalyzer().analyze(raiz, list(raiz.rglob("*.py")))
    mensajes = {str(r.module_path): r.message for r in resultados}

    assert "Ca=1, Ce=0" in mensajes["dominio/core"]
    assert "Ca=0, Ce=1" in mensajes["web/api"]


@pytest.mark.parametrize("prefijo", PREFIJOS)
def test_distancia_no_marca_un_paquete_inestable_y_concreto(tmp_path: Path, prefijo: str) -> None:
    """`web` tiene A=0 e I=1: está sobre la secuencia principal (D=0)."""
    raiz = _proyecto_en_capas(tmp_path, prefijo)
    analyzer = DistanceAnalyzer()
    analyzer.should_run(ArchitectAnalystConfig())
    paquetes = {
        str(r.module_path): r.value for r in analyzer.analyze(raiz, list(raiz.rglob("*.py")))
    }

    assert paquetes == {"dominio": 1.0}


@pytest.mark.parametrize("prefijo", PREFIJOS)
def test_detecta_violacion_de_capas(tmp_path: Path, prefijo: str) -> None:
    raiz = _proyecto_en_capas(tmp_path, prefijo)
    analyzer = LayerViolationsAnalyzer()
    config = ArchitectAnalystConfig(layers=LayersConfig(rules={"web": [], "dominio": []}))

    assert analyzer.should_run(config)
    assert len(analyzer.analyze(raiz, list(raiz.rglob("*.py")))) == 1


@pytest.mark.parametrize("prefijo", PREFIJOS)
def test_detecta_ciclos(tmp_path: Path, prefijo: str) -> None:
    raiz = _crear_proyecto(
        tmp_path,
        {
            "a/uno.py": f"from {prefijo}b.dos import x\n",
            "b/dos.py": f"from {prefijo}a.uno import y\n",
        },
    )

    assert len(DependencyCyclesAnalyzer().analyze(raiz, list(raiz.rglob("*.py")))) == 1
