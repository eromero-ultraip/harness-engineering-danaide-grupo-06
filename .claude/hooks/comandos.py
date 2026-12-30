"""Hook PreToolUse de Claude Code: tres carriles para los comandos de terminal.

- Nunca (deny): push a main, push forzado, --no-verify, borrado recursivo forzado, ejecutar algo
  bajado de internet, tocar archivos con secretos y mergear un PR.
- Con OK (ask): cualquier otro push y los borrados recursivos sin forzar. Pregunta a la persona.
- Solo: el resto. El hook no opina y siguen los permisos normales de Claude Code.

Es un control de seguridad y falla cerrado: en settings.json lleva onFailure «block». Lee el texto
del comando, así que no ve lo que hace por dentro un script ni un comando armado para esconderse.
Tampoco frena bajar un archivo y ejecutarlo en otro paso. main además está protegido en GitHub.
"""
import json
import re
import shlex
import subprocess
import sys

from contexto import nombra_secreto, responder

SEPARADORES = ';&|()<>{}\n'
SHELLS = {'bash', 'sh', 'zsh', 'dash', 'pwsh', 'powershell', 'cmd', 'eval', 'iex', 'invoke-expression'}
INTERPRETES = {'python', 'python3', 'py', 'node', 'perl', 'ruby'}
DESCARGAS = {'curl', 'wget', 'irm', 'iwr', 'invoke-restmethod', 'invoke-webrequest'}
BORRAR = {'rm', 'remove-item', 'ri', 'rd', 'rmdir', 'del', 'erase'}
# Comandos que nombran un archivo sin abrirlo.
SOLO_NOMBRAN = {'echo', 'printf', 'ls', 'test', 'write-output', 'write-host', 'test-path'}
PROTEGIDAS = {'main', 'master'}
HEREDOC = re.compile(r'''<<-?\s*(['"]?)(\w+)\1([^\n]*)\n.*?^\s*\2\b''', re.S | re.M)
SUSTITUCION = re.compile(r'\$\(([^()]*)\)|`([^`]*)`')


def partir(texto):
    """Lista de (separador anterior, palabras) de cada comando simple."""
    try:
        lexer = shlex.shlex(texto, posix=True, punctuation_chars=SEPARADORES)
        lexer.whitespace, lexer.whitespace_split, lexer.commenters = ' \t\r', True, ''
        palabras = list(lexer)
    except ValueError:  # comillas sin cerrar: se mira igual, sin interpretarlas
        palabras = [p.strip('\'"') for p in re.findall(r'[;&|()<>{}\n]+|[^\s;&|()<>{}]+', texto)]
    comandos, separador, actual = [], '', []
    for palabra in palabras:
        if palabra and not palabra.strip(SEPARADORES):
            if actual:
                comandos.append((separador, actual))
                separador, actual = '', []
            separador += palabra
        else:
            actual.append(palabra)
    return comandos + ([(separador, actual)] if actual else [])


def nombre(palabra):
    return re.sub(r'\.exe$', '', palabra.replace('\\', '/').rsplit('/', 1)[-1].lower())


def rama_actual(cwd):
    r = subprocess.run(['git', 'branch', '--show-current'], cwd=cwd or None, capture_output=True, text=True)
    return r.stdout.strip()


def mirar_git(args, cwd):
    while args and args[0].startswith('-'):  # opciones de git antes del subcomando
        args = args[2:] if args[0] in ('-C', '-c', '--git-dir', '--work-tree') else args[1:]
    if not args:
        return None
    sub, args = args[0], args[1:]
    if '--no-verify' in args or (sub == 'commit' and any(re.match(r'-[^-mFCcStu]*n', a) for a in args)):
        return 'deny', 'no se saltean los hooks de Git (--no-verify).'
    if sub != 'push':
        return None
    destinos = [a for a in args if not a.startswith('-')][1:]
    if any(a.startswith('--force') or re.match(r'-[^-]*f', a) for a in args) or any(d[0] == '+' for d in destinos if d):
        return 'deny', 'un push forzado pisa la historia remota. Si hace falta, lo hace una persona.'
    if '--all' in args or '--mirror' in args:
        return 'deny', 'ese push incluye main, que se cambia solo por PR.'
    ramas = {d.rsplit(':', 1)[-1].replace('refs/heads/', '') for d in destinos}
    if not ramas or ramas & {'HEAD', '@'}:
        ramas.add(rama_actual(cwd))
    if ramas & PROTEGIDAS:
        return 'deny', 'main se cambia solo por PR. Subí una rama y abrí el PR.'
    return 'ask', 'esto sube cambios a GitHub.'


def mirar_borrado(args):
    cortas = ''.join(a[1:] for a in args if re.fullmatch(r'-[rRfivdI]+', a))
    largas = [a.lower() for a in args if a.startswith(('-', '/'))]
    recursivo = 'r' in cortas.lower() or any(re.match(r'--?rec|/s$', a) for a in largas)
    forzado = 'f' in cortas or any(re.match(r'--?fo|/q$', a) for a in largas)
    if recursivo and forzado:
        return 'deny', 'borra una carpeta entera sin preguntar. Si hace falta, lo corre una persona.'
    return ('ask', 'esto borra una carpeta entera.') if recursivo else None


def mirar(texto, cwd, nivel=0):
    """Todas las decisiones que corresponden a un texto de terminal."""
    if nivel > 5:
        return [('deny', 'el comando tiene demasiados comandos anidados para revisarlo.')]
    # El cuerpo de un heredoc es texto, salvo que se lo pase a un shell.
    texto = HEREDOC.sub(lambda m: m.group(3) + '\n' if not re.search(r'\b(?:ba|z|da)?sh\b[^\n|;&]*$', texto[:m.start()])
                        else m.group(0), texto)
    texto = re.sub(r'(?<!\S)\d*>&\d', ' ', texto)  # 2>&1 no es un argumento
    halladas, baja = [], False
    for separador, palabras in partir(texto):
        if '|' not in separador.replace('||', ''):
            baja = False
        nombres = [nombre(p) for p in palabras]
        shell = next((i for i, n in enumerate(nombres) if n in SHELLS), None)
        interprete = nombres[0] in INTERPRETES and set(palabras[1:]) <= {'-'}
        if baja and (shell is not None or interprete):
            halladas.append(('deny', 'ejecuta algo bajado de internet sin que nadie lo lea antes.'))
        baja = baja or bool(DESCARGAS & set(nombres))

        es_texto = nombres[0] in SOLO_NOMBRAN or nombres[:2] in (['git', 'commit'], ['git', 'check-ignore'])
        if not es_texto and any(nombra_secreto(p) for p in palabras):
            halladas.append(('deny', 'toca un archivo que puede tener secretos. Lo abre una persona; usá .env.example.'))
        if nombres[:3] == ['gh', 'pr', 'merge']:
            halladas.append(('deny', 'el PR lo mergea otra persona del grupo, no el agente.'))
        if nombres[0] not in SOLO_NOMBRAN | {'grep', 'rg'}:
            for i, n in enumerate(nombres):
                # El programa va primero o detrás de otro que lo lanza (sudo, timeout, xargs, find -exec).
                if n == 'git' and 'git' not in nombres[:i]:
                    halladas.append(mirar_git(palabras[i + 1:], cwd))
                elif n in BORRAR and 'git' not in nombres[:i]:
                    halladas.append(mirar_borrado(palabras[i + 1:]))
            if nombres[0] == 'find' and '-delete' in palabras:
                halladas.append(('ask', 'esto borra todo lo que encuentre la búsqueda.'))
        if shell is not None:
            for palabra in palabras[shell + 1:]:
                if re.match(r'\$\(\s*(?:curl|wget)\b', palabra):
                    halladas.append(('deny', 'ejecuta algo bajado de internet sin que nadie lo lea antes.'))
                if ' ' in palabra:
                    halladas += mirar(palabra, cwd, nivel + 1)
        for palabra in palabras:
            for interno in SUSTITUCION.findall(palabra):
                halladas += mirar(interno[0] or interno[1], cwd, nivel + 1)
    # Un shell que lee de una descarga: bash <(curl ...), iex (irm ...).
    if re.search(r'(?:^|[\s;&|(])(?:bash|sh|zsh|source|iex|invoke-expression)\s+<?\(\s*(?:curl|wget|irm|iwr)\b', texto, re.I):
        halladas.append(('deny', 'ejecuta algo bajado de internet sin que nadie lo lea antes.'))
    return [h for h in halladas if h]


def main():
    evento = json.load(sys.stdin)
    comando = evento['tool_input']['command']
    if evento.get('tool_name') == 'PowerShell':
        comando = comando.replace('\\', '/')
    halladas = mirar(comando.replace('\\\n', ' '), evento.get('cwd'))
    for carril in ('deny', 'ask'):
        motivos = [motivo for decision, motivo in halladas if decision == carril]
        if motivos:
            responder(carril, f'Freno «comandos»: {motivos[0]}')
            return


if __name__ == '__main__':
    main()
