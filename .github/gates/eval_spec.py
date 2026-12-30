"""Eval de los specs: puntúa de 0 a 100 la forma de cada specs/*/spec.md.

Uso, desde la raíz del repo: python .github/gates/eval_spec.py

Falla si un spec saca menos de UMBRAL. Los de ANTERIORES se puntúan pero no frenan: son fases
cerradas antes de que existiera este control y no se reescriben para subir el puntaje.

Mide la forma, no la calidad: un spec puede sacar 100 y no decir nada útil. Eso lo mira una persona.
Los códigos HTTP no restan, porque los specs del equipo los usan como contrato de la API.
"""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.claude' / 'skills' / 'cerrar-fase'))
from verificar_cierre import CRITERIO, lista  # noqa: E402

UMBRAL = 70
MAX_CRITERIOS = 12
ANTERIORES = {'001-tickets'}
TECNOLOGIAS = ['FastAPI', 'SQLAlchemy', 'Pydantic', 'PostgreSQL', 'Postgres', 'Next.js', 'React',
               'TypeScript', 'pytest', 'Vitest', 'Playwright']

SUJETO = re.compile(r'\b(?:el sistema|the system)\b', re.I)
OBLIGACION = re.compile(r'\b(?:debe|shall)\b', re.I)


def criterios(texto):
    """[número, texto] de cada criterio. El texto llega hasta una línea en blanco, un título u otro criterio."""
    encontrados, abierto = [], False
    for linea in texto.splitlines():
        inicio = CRITERIO.match(linea)
        if inicio:
            encontrados.append([int(inicio.group(1)), linea])
            abierto = True
        elif not linea.strip() or linea.startswith('#'):
            abierto = False
        elif abierto:
            encontrados[-1][1] += ' ' + linea.strip()
    return encontrados


def tiene_seccion(texto, titulo):
    return bool(re.search(rf'^##+\s+{titulo}\s*$', texto, re.M | re.I))


def evaluar(texto):
    """Lista de (qué se mira, puntos, si cumple, detalle). Los puntos suman 100."""
    encontrados = criterios(texto)
    ids = [n for n, _ in encontrados]
    hay = bool(ids)
    mal_escritos = [n for n, t in encontrados if not SUJETO.search(t) or len(OBLIGACION.findall(t)) != 1]
    nombradas = [t for t in TECNOLOGIAS if re.search(rf'(?<!\w){re.escape(t)}(?!\w)', texto, re.I)]
    cantidad = f'{len(ids)} criterios'
    return [
        ('Criterios numerados R1, R2... sin saltos', 20, hay and ids == list(range(1, len(ids) + 1)), cantidad),
        ('Cada criterio dice «el sistema» y un solo «debe»', 25, hay and not mal_escritos,
         f'revisar {lista(mal_escritos)}' if mal_escritos else ''),
        (f'Hasta {MAX_CRITERIOS} criterios', 20, 0 < len(ids) <= MAX_CRITERIOS, cantidad),
        ('Sección «Fuera de alcance»', 10, tiene_seccion(texto, 'Fuera de alcance'), ''),
        ('Sección «Preguntas abiertas»', 10, tiene_seccion(texto, 'Preguntas abiertas'), ''),
        ('Sin nombrar tecnologías', 15, hay and not nombradas, ', '.join(nombradas)),
    ]


def main():
    informe, fallo = [f'## Eval de los specs (mínimo {UMBRAL})', ''], False
    for spec in sorted(Path('specs').glob('*/spec.md')):
        resultados = evaluar(spec.read_text(encoding='utf-8'))
        puntaje = sum(puntos for _, puntos, cumple, _ in resultados if cumple)
        if puntaje >= UMBRAL:
            estado = 'pasa'
        elif spec.parent.name in ANTERIORES:
            estado = 'no llega, pero es anterior al control y no frena'
        else:
            estado, fallo = 'NO PASA', True
        informe.append(f'- **{spec.parent.name}: {puntaje}/100**, {estado}')
        informe += [f'  - {que} (-{puntos})' + (f': {detalle}' if detalle else '')
                    for que, puntos, cumple, detalle in resultados if not cumple]
    print('\n'.join(informe))
    if resumen := os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(resumen, 'a', encoding='utf-8') as archivo:
            archivo.write('\n'.join(informe) + '\n')
    return 1 if fallo else 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
