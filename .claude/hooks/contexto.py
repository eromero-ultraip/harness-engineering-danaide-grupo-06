"""Hook PreToolUse de Claude Code: el agente no abre archivos con secretos.

Todo lo que el agente lee viaja al proveedor del modelo. Frena leer, buscar y editar .env (salvo
.env.example), claves, certificados, credentials.json y la carpeta secrets/. Esos archivos los abre
una persona, fuera de la sesión.

Es un control de seguridad y falla cerrado: en settings.json lleva onFailure «block», así que si el
script se rompe, la acción se frena. Mira la ruta que recibe la herramienta; no cambia los permisos
del sistema ni ve lo que un programa lee por su cuenta.
"""
import json
import re
import sys

# Un nombre de archivo sensible, solo o adentro de una ruta o de un comando.
SENSIBLE = re.compile(
    r'''(?:^|[\s/'"=:@(<>`,])
        (?: \.env(?!\.example(?![\w.-]))(?:\.[\w-]+)*\*?
          | [\w.*-]+\.(?:pem|key|p12|pfx)
          | id_(?:rsa|ed25519|ecdsa)
          | credentials\.json
          | secrets/[^\s'"]*
        )
        (?=$|[\s'"),;:`<>|&}])''',
    re.X | re.I)


def nombra_secreto(texto):
    return bool(SENSIBLE.search(texto.replace('\\', '/')))


def responder(decision, motivo):
    print(json.dumps({'hookSpecificOutput': {
        'hookEventName': 'PreToolUse',
        'permissionDecision': decision,
        'permissionDecisionReason': motivo,
    }}))


def main():
    entrada = json.load(sys.stdin)['tool_input']
    rutas = [entrada.get(campo) or '' for campo in ('file_path', 'notebook_path', 'path', 'glob')]
    if any(nombra_secreto(ruta) for ruta in rutas):
        responder('deny', 'Freno «contexto»: ese archivo puede tener secretos y lo que lee el agente sale de la '
                          'máquina. Lo abre una persona. Para saber qué variables hay, usá .env.example.')


if __name__ == '__main__':
    main()
