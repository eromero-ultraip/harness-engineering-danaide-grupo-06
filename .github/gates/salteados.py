"""Gate de tests salteados: falla si pytest no ejecutó algún test o lo dio por fallado de antemano.

Uso: python .github/gates/salteados.py <reporte JUnit de pytest>

Con skip o xfail pytest termina bien y trazabilidad.py, que compara nombres, cuenta el criterio como
cubierto. En el reporte los dos figuran como «skipped».
"""
import sys
import xml.etree.ElementTree as ET


def main(reporte):
    try:
        casos = list(ET.parse(reporte).iter('testcase'))
    except (OSError, ET.ParseError) as exc:
        print(f'FALTA  no se pudo leer el reporte de pytest: {exc}')
        return 1
    if not casos:
        print('FALTA  el reporte de pytest no tiene tests')
        return 1
    salteados = [(caso, caso.find('skipped')) for caso in casos if caso.find('skipped') is not None]
    for caso, marca in salteados:
        nombre = '::'.join(filter(None, (caso.get('classname'), caso.get('name'))))
        print(f"SALTEADO  {nombre}: {marca.get('message') or 'sin motivo'}")
    if not salteados:
        print(f'OK     {len(casos)} tests, ninguno salteado')
    return 1 if salteados else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2:
        sys.exit('Uso: python .github/gates/salteados.py <reporte JUnit de pytest>')
    sys.exit(main(sys.argv[1]))
