"""Verifica la fase y marca el backlog solo si cada criterio tiene un test aprobado.

Uso: python .claude/skills/cerrar-fase/verificar_cierre.py
Un criterio de API se cubre con un test de pytest llamado test_r<N>_... Un criterio de pantalla,
marcado [UI] en el spec, se cubre con un test de Playwright llamado «r<N>: ...». En los dos casos
solo cuentan los archivos de test que nombran la fase (MDA-n) en sus primeras cinco líneas: los
R<N> se repiten entre fases. La revisión humana sigue siendo necesaria para verificar el contenido
de cada test.

Un spec sin criterios [UI] tiene que decir por qué en una línea «Sin pantalla: <motivo>».

En este repo corre con el Python del venv (.venv) contra Postgres del compose
(docker compose up -d db). Si existe frontend/, corre además Vitest (npm test) y Playwright
(npm run e2e), después de reconstruir y levantar la app con Docker Compose. Si pytest no corre o falla, el verificador
igual lista qué criterios tienen un test con su nombre y cuáles no, y no marca nada.

Se puede volver a correr con la casilla ya marcada: si todo sigue aprobado, sale bien sin tocar
el backlog; si algo ya no pasa, desmarca la casilla de la fase y lo avisa.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

# Comando de tests. El verificador le agrega --junitxml=<archivo> al final.
# Corre con el Python que ejecuta el script (.venv/Scripts/python) y la base en localhost:5432.
# Con Docker, por ejemplo: ['docker', 'compose', 'run', '--rm', '-v', '{tmp}:/tmp/cierre', 'api',
# 'pytest', 'tests', '-q'] y REPORTE_EN_CONTENEDOR = '/tmp/cierre/pytest.xml'.
COMANDO_TESTS = [sys.executable, '-m', 'pytest', 'tests', '-q']
CARPETA_TESTS = 'tests'
REPORTE_EN_CONTENEDOR = None  # ruta del reporte vista desde el comando, si no corre local

CARPETA_FRONT = 'frontend'
CARPETA_E2E = 'e2e'  # dentro de frontend/; es el testDir de Playwright
# Reconstruye y levanta la app antes de Playwright.
LEVANTAR = ['docker', 'compose', 'up', '-d', '--build', '--wait']

# Un criterio es una línea que empieza con R<n> seguido de punto, dos puntos, guion o negrita:
# «- **R1.** …», «- R1. …», «**R1. Creación:** …», «- **R1 — H4:** …», «R1. …».
CRITERIO = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)(?:\*\*|\s*[.:)–—-])', re.M | re.I)
CRITERIO_UI = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?R(\d+)\b.*\[UI\]', re.M | re.I)
CLAVE = re.compile(r'(?<![\w-])MDA-\d+(?!\d)', re.I)
SIN_PANTALLA = re.compile(r'^\s*(?:[-*]\s+)?(?:\*\*)?Sin pantalla(?:\*\*)?[.:][ \t*]*\w', re.M | re.I)
TEST_POR_NOMBRE = re.compile(r'^\s*(?:async\s+)?def\s+test_r(\d+)(?:_|\()', re.M | re.I)


def fail(message):
    print(f"NO SE CIERRA: {message}", file=sys.stderr)
    return 1


def lista(numeros):
    return ', '.join(f'R{n}' for n in sorted(numeros)) or 'ninguno'


def nombra_fase(path, key_re):
    """La fase de un archivo es la primera que nombra en sus cinco primeras líneas."""
    lines = path.read_text(encoding='utf-8', errors='ignore').splitlines()[:5]
    primera = CLAVE.search('\n'.join(lines))
    return bool(primera and key_re.fullmatch(primera.group()))


def archivos_de_fase(carpeta, patron, key_re):
    return [path for path in carpeta.rglob(patron) if nombra_fase(path, key_re)]


def tests_por_nombre(archivos):
    """Criterios que tienen al menos un test con su id en el nombre (sin correrlos)."""
    encontrados = set()
    for archivo in archivos:
        texto = archivo.read_text(encoding='utf-8', errors='ignore')
        encontrados.update(int(n) for n in TEST_POR_NOMBRE.findall(texto))
    return encontrados


def resultados(report):
    """(classname, nombre, pasó) de cada test del reporte JUnit. test.fail() no cuenta como pasar."""
    for case in ET.parse(report).iter('testcase'):
        paso = not any(case.find(tag) is not None for tag in ('failure', 'error', 'skipped'))
        esperado_que_falle = any(p.get('name') == 'fail' for p in case.iter('property'))
        yield case.get('classname', ''), case.get('name', ''), paso and not esperado_que_falle


def controlar_api(root, key_re, expected):
    """Corre pytest. Devuelve None si cada criterio de API tiene un test aprobado, o el motivo."""
    carpeta = root / CARPETA_TESTS
    if not carpeta.is_dir():
        return f'falta la carpeta {CARPETA_TESTS}; criterios sin test: {lista(expected)}'
    archivos = archivos_de_fase(carpeta, 'test*.py', key_re)
    con_nombre = tests_por_nombre(archivos) & expected
    detalle = f'con test por nombre: {lista(con_nombre)}; sin test: {lista(expected - con_nombre)}'
    modulos = {'.'.join(path.relative_to(root).with_suffix('').parts) for path in archivos}
    with tempfile.TemporaryDirectory(prefix='cierre-fase-') as tmp:
        report = Path(tmp) / 'pytest.xml'
        destino = REPORTE_EN_CONTENEDOR or str(report)
        comando = [parte.replace('{tmp}', tmp) for parte in COMANDO_TESTS] + [f'--junitxml={destino}']
        try:
            result = subprocess.run(comando, cwd=root, check=False)
        except OSError as exc:
            return f'no se pudo correr los tests ({exc}). Sin correr: {detalle}'
        if result.returncode != 0 or not report.is_file():
            return (f'los tests fallaron o no produjeron reporte (código {result.returncode}). '
                    f'Sin correr: {detalle}')
        passed, sin_pasar = set(), set()
        try:
            for clase, nombre, paso in resultados(report):
                match = re.match(r'test_r(\d+)(?:_|\[|$)', nombre, re.I)
                if match and any(clase == m or clase.startswith(m + '.') for m in modulos):
                    (passed if paso else sin_pasar).add(int(match.group(1)))
        except (ET.ParseError, OSError) as exc:
            return f'reporte de pytest inválido: {exc}'
    missing = expected - (passed - sin_pasar)
    if missing:
        return f'sin test aprobado, de API: {lista(missing)}'
    return None


def controlar_front(root, key_re, expected):
    """Corre Vitest y Playwright. Devuelve None si cada criterio [UI] tiene un test aprobado."""
    front = root / CARPETA_FRONT
    if not (front / 'package.json').is_file():
        if expected:
            return f'falta {CARPETA_FRONT}/package.json; criterios de pantalla sin test: {lista(expected)}'
        return None
    npm = shutil.which('npm')
    if not npm:
        return 'no se encontró npm para correr los tests del front'
    e2e = front / CARPETA_E2E
    archivos = {path.relative_to(e2e).as_posix() for path in archivos_de_fase(e2e, '*.spec.ts', key_re)}
    if (root / 'compose.yaml').is_file():
        # Playwright prueba lo que está levantado: que sea el código de la rama y no una imagen vieja.
        try:
            levantar = subprocess.run(LEVANTAR, cwd=root, check=False).returncode
        except OSError as exc:
            return f'no se pudo levantar la app con Docker ({exc})'
        if levantar != 0:
            return 'la app no levantó con Docker Compose'
    if subprocess.run([npm, 'test'], cwd=front, check=False).returncode != 0:
        return 'los tests de componentes (Vitest) fallaron'
    with tempfile.TemporaryDirectory(prefix='cierre-fase-') as tmp:
        report = Path(tmp) / 'playwright.xml'
        entorno = {**os.environ, 'PLAYWRIGHT_JUNIT_OUTPUT_FILE': str(report)}
        comando = [npm, 'run', 'e2e', '--', '--reporter=junit', '--forbid-only', '--retries=0']
        result = subprocess.run(comando, cwd=front, env=entorno, check=False)
        if result.returncode != 0 or not report.is_file():
            return ('los tests de pantalla (Playwright) fallaron o no produjeron reporte '
                    f'(código {result.returncode})')
        passed, sin_pasar = set(), set()
        try:
            for clase, nombre, paso in resultados(report):
                # El nombre trae los describe adelante («grupo › r7: ...»).
                match = re.match(r'r(\d+)\b', nombre.split(' › ')[-1], re.I)
                if match and clase.replace('\\', '/') in archivos:
                    (passed if paso else sin_pasar).add(int(match.group(1)))
        except (ET.ParseError, OSError) as exc:
            return f'reporte de Playwright inválido: {exc}'
    missing = expected - (passed - sin_pasar)
    if missing:
        return f'sin test aprobado, de pantalla: {lista(missing)}'
    return None


def controles(root, key, key_re):
    """Devuelve None si la fase cumple todo, o el motivo por el que no se cierra."""
    specs = [path for path in (root / 'specs').glob('*/spec.md') if nombra_fase(path, key_re)]
    if len(specs) != 1:
        return f'se esperaba un spec de {key}; encontrados: {len(specs)}'
    spec = specs[0].read_text(encoding='utf-8')
    numbers = [int(n) for n in CRITERIO.findall(spec)]
    if not numbers or len(numbers) != len(set(numbers)):
        return 'no hay criterios R<n> válidos o hay identificadores repetidos'
    pantalla = {int(n) for n in CRITERIO_UI.findall(spec)}
    if not pantalla and not SIN_PANTALLA.search(spec):
        return 'el spec no tiene criterios [UI] ni una línea «Sin pantalla: <motivo>»'
    # De a uno: pytest y Playwright usan la misma base.
    return (controlar_api(root, key_re, set(numbers) - pantalla)
            or controlar_front(root, key_re, pantalla))


def casillas(lines, key_re, marca):
    """Índices de las líneas del backlog de la fase con la casilla en el estado indicado."""
    patron = re.compile(rf'^\s*- \[{marca}\]', re.I)
    return [i for i, line in enumerate(lines) if patron.match(line) and key_re.search(line)]


def escribir(backlog, lines):
    backlog.write_text(''.join(lines), encoding='utf-8', newline='')


def main():
    root = Path.cwd()
    branch = subprocess.run(['git', 'branch', '--show-current'], cwd=root, text=True,
                            capture_output=True, check=False)
    key_match = re.search(r'(?<![\w-])MDA-\d+(?!\d)', branch.stdout, re.I)
    if branch.returncode or not key_match:
        return fail('la rama actual no identifica una fase MDA-n')
    key = key_match.group().upper()
    key_re = re.compile(rf'(?<![\w-]){re.escape(key)}(?!\d)', re.I)
    backlog = root / 'specs' / 'backlog.md'
    lines = backlog.read_text(encoding='utf-8').splitlines(keepends=True) if backlog.is_file() else []
    abiertas = casillas(lines, key_re, ' ')
    cerradas = casillas(lines, key_re, 'x')

    motivo = controles(root, key, key_re)
    if motivo:
        if len(cerradas) == 1 and not abiertas:
            i = cerradas[0]
            lines[i] = re.sub(r'^(\s*- )\[x\]', r'\1[ ]', lines[i], count=1, flags=re.I)
            escribir(backlog, lines)
            motivo += f'. La casilla de {key} estaba marcada y quedó desmarcada en specs/backlog.md'
        return fail(motivo)

    if not backlog.is_file():
        return fail('falta specs/backlog.md')
    if len(abiertas) + len(cerradas) != 1:
        return fail(f'se esperaba una casilla de {key} en el backlog; encontradas: '
                    f'{len(abiertas)} abiertas y {len(cerradas)} marcadas')
    if cerradas:
        print(f'{key}: ya estaba cerrada y sigue con los tests aprobados y un test aprobado por criterio; '
              'backlog sin cambios.')
        return 0
    i = abiertas[0]
    lines[i] = re.sub(r'^(\s*- )\[ \]', r'\1[x]', lines[i], count=1)
    escribir(backlog, lines)
    print(f'{key}: tests aprobados y un test aprobado por criterio; backlog marcado. Revisar los tests antes del PR.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
