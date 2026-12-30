"""Gate de trazabilidad: cada criterio de una fase cerrada tiene un test con su número.

Uso, desde la raíz del repo: python .github/gates/trazabilidad.py

Mira las fases con la casilla marcada en specs/backlog.md. Un criterio de API necesita un test
test_r<n>_... en tests/; uno de pantalla ([UI]), un test «r<n>: ...» en frontend/e2e/. Solo cuentan
los archivos de esa fase, porque los R<n> se repiten entre fases. Las reglas de lectura son las de
cerrar-fase: se importan de verificar_cierre.py para que haya una sola versión.

Compara nombres y no corre los tests: eso lo hacen los otros gates. Que un test pruebe de verdad lo
que dice su criterio lo mira quien revisa el PR.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude' / 'skills' / 'cerrar-fase'))
import verificar_cierre as cierre  # noqa: E402

# Los tests de estas fases son anteriores al acuerdo de nombrar la fase en el archivo.
ARCHIVOS_ANTERIORES = {
    'MDA-1': ['test_alta.py', 'test_authz.py', 'test_consulta.py', 'test_listado.py', 'test_sesion.py'],
    'MDA-4': ['test_sla.py'],
    'MDA-5': ['test_escalamiento.py'],
}
CASILLA_MARCADA = re.compile(r'^\s*- \[x\].*$', re.M | re.I)
TEST_DE_PANTALLA = re.compile(r'^\s*test\(\s*[\'"`]r(\d+)\b', re.M | re.I)


def fases_cerradas(backlog):
    """La fase de una línea es la primera MDA-n que nombra."""
    claves = (cierre.CLAVE.search(linea) for linea in CASILLA_MARCADA.findall(backlog))
    return [clave.group().upper() for clave in claves if clave]


def numeros(patron, archivos):
    return {int(n) for archivo in archivos for n in patron.findall(archivo.read_text(encoding='utf-8'))}


def controlar(root, clave):
    """Devuelve (cantidad de criterios, motivo). El motivo es None si no falta nada."""
    clave_re = re.compile(re.escape(clave), re.I)
    specs = [p for p in (root / 'specs').glob('*/spec.md') if cierre.nombra_fase(p, clave_re)]
    if len(specs) != 1:
        return 0, f'se esperaba un spec y hay {len(specs)}'
    texto = specs[0].read_text(encoding='utf-8')
    criterios = {int(n) for n in cierre.CRITERIO.findall(texto)}
    if not criterios:
        return 0, 'el spec no tiene criterios R<n>'
    pantalla = {int(n) for n in cierre.CRITERIO_UI.findall(texto)}

    anteriores = (root / 'tests' / nombre for nombre in ARCHIVOS_ANTERIORES.get(clave, []))
    archivos_api = cierre.archivos_de_fase(root / 'tests', 'test*.py', clave_re)
    archivos_api += [archivo for archivo in anteriores if archivo.is_file()]
    archivos_ui = cierre.archivos_de_fase(root / 'frontend' / 'e2e', '*.spec.ts', clave_re)

    faltan_api = criterios - pantalla - numeros(cierre.TEST_POR_NOMBRE, archivos_api)
    faltan_ui = pantalla - numeros(TEST_DE_PANTALLA, archivos_ui)
    partes = []
    if faltan_api:
        partes.append(f'sin test de API: {cierre.lista(faltan_api)}')
    if faltan_ui:
        partes.append(f'sin test de pantalla: {cierre.lista(faltan_ui)}')
    return len(criterios), '; '.join(partes) or None


def main():
    root = Path.cwd()
    cerradas = fases_cerradas((root / 'specs' / 'backlog.md').read_text(encoding='utf-8'))
    fallo = False
    for clave in cerradas:
        cantidad, motivo = controlar(root, clave)
        fallo = fallo or motivo is not None
        print(f'FALTA  {clave}: {motivo}' if motivo else f'OK     {clave}: {cantidad} criterios, todos con test')
    if not cerradas:
        print('No hay fases cerradas en el backlog.')
    return 1 if fallo else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
