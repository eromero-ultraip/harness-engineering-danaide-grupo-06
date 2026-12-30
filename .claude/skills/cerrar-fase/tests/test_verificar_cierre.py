"""Pruebas del cierre: requieren pytest en el Python activo, y Node con npm para las de pantalla."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'verificar_cierre.py'
SIN_PANTALLA = 'Sin pantalla: ensayo del verificador.\n'
# Hace de Playwright: escribe el reporte JUnit que le toque a cada prueba y sale con su código.
E2E_FALSO = """
const fs = require('fs');
fs.writeFileSync(process.env.PLAYWRIGHT_JUNIT_OUTPUT_FILE, fs.readFileSync('reporte.xml'));
process.exit(Number(fs.readFileSync('codigo.txt', 'utf8')));
"""


class CierreTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='prueba-cierre-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        subprocess.run(['git', 'init', '-q', '-b', 'MDA-2-prueba', str(self.root)], check=True)
        (self.root / 'specs' / '002').mkdir(parents=True)
        self.spec = self.root / 'specs' / '002' / 'spec.md'
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** Dos\n' + SIN_PANTALLA, encoding='utf-8')
        self.backlog = self.root / 'specs' / 'backlog.md'
        self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')

    def verificar(self, test_code, expected, encabezado='# MDA-2\n'):
        if test_code is not None:
            (self.root / 'tests').mkdir(exist_ok=True)
            (self.root / 'tests' / 'test_demo.py').write_text(encabezado + test_code, encoding='utf-8')
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root, capture_output=True)
        self.assertEqual(result.returncode == 0, expected, result.stderr.decode(errors='replace'))
        self.assertEqual('[x]' in self.backlog.read_text(encoding='utf-8'), expected)
        return result.stderr.decode(errors='replace')

    def test_sin_tests(self):
        self.verificar(None, False)

    def test_criterio_sin_test(self):
        self.verificar('def test_r1_ok(): assert True\n', False)

    def test_falla(self):
        self.verificar('def test_r1_ok(): assert True\ndef test_r2_error(): assert False\n', False)

    def test_omitido(self):
        self.verificar('import pytest\ndef test_r1_ok(): assert True\n@pytest.mark.skip(reason="no")\ndef test_r2_skip(): pass\n', False)

    def test_aprobados(self):
        self.verificar('def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n', True)

    def test_criterio_duplicado(self):
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R1.** Otro\n' + SIN_PANTALLA, encoding='utf-8')
        self.verificar('def test_r1_ok(): assert True\n', False)

    def test_formatos_de_criterio(self):
        aprobados = 'def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n'
        formatos = [
            '- R1. Uno\n- R2. Dos\n',
            '- **R1. Creación:** uno\n- **R2. Consulta:** dos\n',
            '- **R1 — H4:** uno\n- **R2 — H5:** dos\n',
            'R1. Uno\nR2. Dos\n\nR1 corresponde a crear y R2 a consultar.\n',
        ]
        for formato in formatos:
            with self.subTest(formato=formato):
                self.spec.write_text('# MDA-2\n' + formato + SIN_PANTALLA, encoding='utf-8')
                self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')
                self.verificar(aprobados, True)

    def test_sin_tests_lista_criterios(self):
        salida = self.verificar(None, False)
        self.assertIn('R1, R2', salida)

    def test_tests_que_no_corren_listan_criterios(self):
        salida = self.verificar('import modulo_que_no_existe\ndef test_r1_ok(): assert True\n', False)
        self.assertIn('con test por nombre: R1', salida)
        self.assertIn('sin test: R2', salida)

    def marcar_cerrada(self):
        self.backlog.write_text('- [x] [MDA-2](x) Ensayo\n', encoding='utf-8')

    def test_ya_cerrada_sigue_verde(self):
        self.marcar_cerrada()
        antes = self.backlog.read_bytes()
        self.verificar('def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n', True)
        self.assertEqual(self.backlog.read_bytes(), antes)

    def test_ya_cerrada_ya_no_pasa_se_desmarca(self):
        casos = {
            'test que falla': ('def test_r1_ok(): assert True\ndef test_r2_error(): assert False\n', None),
            'criterio sin test': ('def test_r1_ok(): assert True\n', None),
            'criterio repetido': ('def test_r1_ok(): assert True\n', '# MDA-2\n- **R1.** Uno\n- **R1.** Otro\n'),
            'sin spec': ('def test_r1_ok(): assert True\n', '# Otra fase\n- **R1.** Uno\n'),
        }
        for nombre, (codigo, spec) in casos.items():
            with self.subTest(caso=nombre):
                self.marcar_cerrada()
                if spec is not None:
                    self.spec.write_text(spec, encoding='utf-8')
                salida = self.verificar(codigo, False)
                self.assertIn('- [ ] [MDA-2](x) Ensayo', self.backlog.read_text(encoding='utf-8'))
                self.assertIn('desmarcada', salida)

    def test_rama_sin_fase_no_toca_casilla_cerrada(self):
        self.marcar_cerrada()
        subprocess.run(['git', 'checkout', '-q', '-b', 'otra-rama'], cwd=self.root, check=True)
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('[x]', self.backlog.read_text(encoding='utf-8'))

    def test_un_test_de_otra_fase_no_cubre(self):
        aprobados = 'def test_r1_ok(): assert True\ndef test_r2_ok(): assert True\n'
        for encabezado in ('', '# MDA-1\n', '# MDA-20\n'):
            with self.subTest(encabezado=encabezado):
                salida = self.verificar(aprobados, False, encabezado=encabezado)
                self.assertIn('R1, R2', salida)

    def test_sin_pantalla_exige_el_motivo(self):
        for final in ('', 'Sin pantalla:\n', 'Sin pantalla:\n\n## Fuera de alcance\n'):
            with self.subTest(final=final):
                self.spec.write_text('# MDA-2\n- **R1.** Uno\n' + final, encoding='utf-8')
                salida = self.verificar('def test_r1_ok(): assert True\n', False)
                self.assertIn('Sin pantalla', salida)

    def pantalla(self, casos, codigo=0, vitest=0, encabezado='// MDA-2\n'):
        """Spec con R1 de API y R2 de pantalla, y un frontend cuyo e2e reporta los casos dados."""
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** [UI] Dos\n', encoding='utf-8')
        front = self.root / 'frontend'
        (front / 'e2e').mkdir(parents=True, exist_ok=True)
        (front / 'package.json').write_text(json.dumps({'scripts': {
            'test': f'node -e "process.exit({vitest})"', 'e2e': 'node e2e.js'}}), encoding='utf-8')
        (front / 'e2e.js').write_text(E2E_FALSO, encoding='utf-8')
        (front / 'codigo.txt').write_text(str(codigo), encoding='utf-8')
        # Playwright en Windows separa las rutas del reporte con barra invertida.
        (front / 'e2e' / 'sub').mkdir(exist_ok=True)
        (front / 'e2e' / 'sub' / 'demo.spec.ts').write_text(
            encabezado + "test('r2: dos', () => {})\n", encoding='utf-8')
        cuerpo = ''.join(f'<testcase name="{n}" classname="sub\\demo.spec.ts">{hijo}</testcase>'
                         for n, hijo in casos)
        (front / 'reporte.xml').write_text(
            f'<testsuites><testsuite>{cuerpo}</testsuite></testsuites>', encoding='utf-8')

    API_OK = 'def test_r1_ok(): assert True\n'

    def test_pantalla_aprobada(self):
        for nombre in ('r2: dos', 'listado › r2: dos'):
            with self.subTest(nombre=nombre):
                self.pantalla([(nombre, '')])
                self.backlog.write_text('- [ ] [MDA-2](x) Ensayo\n', encoding='utf-8')
                self.verificar(self.API_OK, True)

    def test_pantalla_no_se_cubre_con_un_test_de_api(self):
        self.pantalla([('otra cosa', '')])
        salida = self.verificar(self.API_OK + 'def test_r2_ok(): assert True\n', False)
        self.assertIn('de pantalla: R2', salida)

    def test_api_no_se_cubre_con_un_test_de_pantalla(self):
        self.pantalla([('r1: uno', ''), ('r2: dos', '')])
        salida = self.verificar('def test_otro(): assert True\n', False)
        self.assertIn('de API: R1', salida)

    def test_pantalla_que_no_pasa(self):
        casos = {
            'salteado': dict(casos=[('r2: dos', '<skipped/>')]),
            'falla': dict(casos=[('r2: dos', '<failure/>')], codigo=1),
            'uno salteado de dos': dict(casos=[('r2: dos', ''), ('r2: otro', '<skipped/>')]),
            'marcado con test.fail': dict(casos=[
                ('r2: dos', '<properties><property name="fail" value=""/></properties>')]),
            'nombra otra fase primero': dict(casos=[('r2: dos', '')],
                                             encabezado='// MDA-1, amplía MDA-2\n'),
            'vitest falla': dict(casos=[('r2: dos', '')], vitest=1),
            'de otra fase': dict(casos=[('r2: dos', '')], encabezado='// MDA-1\n'),
        }
        for nombre, datos in casos.items():
            with self.subTest(caso=nombre):
                self.pantalla(**datos)
                self.verificar(self.API_OK, False)

    def test_la_marca_de_pantalla_vale_en_toda_la_linea(self):
        for criterio in ('- **R2. Consulta:** [UI] Dos', '- **R2 — H4:** [UI] Dos', 'R2. [ui] Dos'):
            with self.subTest(criterio=criterio):
                self.pantalla([('otra cosa', '')])
                self.spec.write_text(f'# MDA-2\n- **R1.** Uno\n{criterio}\n', encoding='utf-8')
                salida = self.verificar(self.API_OK + 'def test_r2_ok(): assert True\n', False)
                self.assertIn('de pantalla: R2', salida)

    def test_pantalla_sin_frontend(self):
        self.spec.write_text('# MDA-2\n- **R1.** Uno\n- **R2.** [UI] Dos\n', encoding='utf-8')
        salida = self.verificar(self.API_OK, False)
        self.assertIn('frontend', salida)


if __name__ == '__main__':
    unittest.main()
