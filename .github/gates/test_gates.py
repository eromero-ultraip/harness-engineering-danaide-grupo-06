"""Pruebas de los gates. Uso, desde la raíz del repo: python .github/gates/test_gates.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GATES = Path(__file__).resolve().parent
SPEC = """# MDA-20 — Ensayo

## Criterios
- **R1.** Cuando pasa algo, el sistema debe responder.
- **R2.** [UI] Cuando pasa algo, el sistema debe mostrarlo.

## Fuera de alcance
- Nada.

## Preguntas abiertas
Ninguna.
"""


class GatesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='prueba-gates-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.escribir('specs/020-ensayo/spec.md', SPEC)
        self.escribir('specs/backlog.md', '- [x] **[MDA-20](x)** Ensayo, sigue a MDA-1\n')
        self.escribir('tests/test_ensayo.py', '# MDA-20\ndef test_r1_responde(): pass\n')
        self.escribir('frontend/e2e/ensayo.spec.ts', "// MDA-20\ntest('r2: lo muestra', () => {});\n")

    def escribir(self, ruta, texto):
        archivo = self.root / ruta
        archivo.parent.mkdir(parents=True, exist_ok=True)
        archivo.write_text(texto, encoding='utf-8')

    def correr(self, gate, codigo, *argumentos):
        r = subprocess.run([sys.executable, str(GATES / gate), *argumentos], cwd=self.root,
                           capture_output=True, encoding='utf-8')
        self.assertEqual(r.returncode, codigo, r.stdout + r.stderr)
        return r.stdout

    def test_trazabilidad_completa(self):
        self.assertIn('OK     MDA-20: 2 criterios', self.correr('trazabilidad.py', 0))

    def test_trazabilidad_falta_test_de_api(self):
        self.escribir('tests/test_ensayo.py', '# MDA-20\n')
        self.assertIn('sin test de API: R1', self.correr('trazabilidad.py', 1))

    def test_trazabilidad_un_test_de_api_no_cubre_un_criterio_de_pantalla(self):
        self.escribir('frontend/e2e/ensayo.spec.ts', '// MDA-20\n')
        self.escribir('tests/test_ensayo.py', '# MDA-20\ndef test_r1_a(): pass\ndef test_r2_b(): pass\n')
        self.assertIn('sin test de pantalla: R2', self.correr('trazabilidad.py', 1))

    def test_trazabilidad_no_cuenta_tests_de_otra_fase(self):
        self.escribir('tests/test_ensayo.py', '# MDA-21\ndef test_r1_responde(): pass\n')
        self.assertIn('sin test de API: R1', self.correr('trazabilidad.py', 1))

    def test_trazabilidad_una_fase_abierta_no_frena(self):
        self.escribir('specs/backlog.md', '- [ ] **[MDA-20](x)** Ensayo\n')
        self.escribir('tests/test_ensayo.py', '# MDA-20\n')
        self.correr('trazabilidad.py', 0)

    def test_trazabilidad_fase_cerrada_sin_spec(self):
        self.escribir('specs/backlog.md', '- [x] **[MDA-22](x)** Otra\n')
        self.assertIn('se esperaba un spec', self.correr('trazabilidad.py', 1))

    def test_eval_spec_completo(self):
        self.assertIn('100/100', self.correr('eval_spec.py', 0))

    def test_eval_frena_un_spec_flojo(self):
        self.escribir('specs/020-ensayo/spec.md', '# MDA-20\n- R1. Que ande bien.\n')
        self.assertIn('NO PASA', self.correr('eval_spec.py', 1))

    def test_eval_un_spec_vacio_no_suma(self):
        self.escribir('specs/020-ensayo/spec.md', '# MDA-20\n')
        self.assertIn(' 0/100', self.correr('eval_spec.py', 1))

    def test_eval_marca_tamano_y_doble_debe(self):
        muchos = ''.join(f'- **R{n}.** El sistema debe hacer {n}.\n' for n in range(3, 14))
        spec = SPEC.replace('\n## Fuera', muchos + '\n## Fuera')
        self.escribir('specs/020-ensayo/spec.md', spec.replace('debe responder', 'debe responder y debe avisar'))
        salida = self.correr('eval_spec.py', 1)
        self.assertIn('revisar R1', salida)
        self.assertIn('Hasta 12 criterios', salida)

    def test_eval_un_spec_anterior_no_frena(self):
        self.escribir('specs/020-ensayo/spec.md', SPEC)
        self.escribir('specs/001-tickets/spec.md', '# MDA-1\n- R1. Que ande bien.\n')
        self.assertIn('no frena', self.correr('eval_spec.py', 0))

    def salteados(self, casos, codigo):
        self.escribir('pytest.xml', f'<testsuites><testsuite>{casos}</testsuite></testsuites>')
        return self.correr('salteados.py', codigo, 'pytest.xml')

    def test_salteados_ninguno(self):
        self.assertIn('OK', self.salteados('<testcase classname="tests.test_sla" name="test_r1_a"/>', 0))

    def test_salteados_frena_y_dice_cual_y_por_que(self):
        salida = self.salteados('<testcase classname="tests.test_sla" name="test_r1_a"/>'
                                '<testcase classname="tests.test_sla" name="test_r2_b">'
                                '<skipped type="pytest.skip" message="después lo veo"/></testcase>', 1)
        self.assertIn('tests.test_sla::test_r2_b: después lo veo', salida)
        self.assertNotIn('test_r1_a', salida)

    def test_salteados_frena_un_xfail(self):
        self.assertIn('test_r1_a', self.salteados('<testcase classname="t" name="test_r1_a">'
                                                  '<skipped type="pytest.xfail" message=""/></testcase>', 1))

    def test_salteados_un_reporte_sin_tests_no_pasa(self):
        self.assertIn('no tiene tests', self.salteados('', 1))

    def test_salteados_sin_reporte_no_pasa(self):
        self.assertIn('no se pudo leer', self.correr('salteados.py', 1, 'no-existe.xml'))


if __name__ == '__main__':
    unittest.main()
