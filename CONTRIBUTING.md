# Cómo contribuir

¡Gracias! Issues y PR en español o en inglés.

## La regla de oro: cero datos reales

Nunca subas al repositorio (ni pegues en una issue) mensajes, nombres, teléfonos ni
capturas de un chat de verdad. Para probar algo, añade líneas inventadas a un fixture de
`tests/fixtures/` o al generador del chat de ejemplo (`examples/generar_chat_ejemplo.py`).
El `.gitignore` ya ignora `*.zip`, `chats/`, `private/` y las carpetas `rebobinado-*`.

## Preparar el entorno

Solo hace falta Python 3.9 o superior: no hay dependencias. Para la comprobación en
navegador, Node 22 o superior y Google Chrome o Chromium (o `CHROME=/ruta/al/binario`).

```bash
sh tests/run.sh                 # tests unitarios + Chrome headless a tamaño de móvil
sh examples/regenerar-demo.sh   # si tocas el HTML, el CSS o el JS, regenera docs/
```

## Estructura

- `.claude/skills/rebobinado/SKILL.md`: la skill de Claude Code.
- `.claude/skills/rebobinado/instrucciones.md`: el prompt común de la skill y del lanzador.
- `.claude/skills/rebobinado/scripts/rebo/`: parser, estadísticas, muestra, validación,
  generador HTML (`render.py` y `assets/`), agentes y lanzador.
- `tests/`: tests con `unittest` y `browser_check.mjs`.

## Añadir un agente al lanzador

Solo se publican agentes **probados de principio a fin** con la CLI real. En el PR, cuenta:

1. la versión de la CLI y el comando exacto;
2. cómo se limitan los permisos (lo mínimo: leer `stats.json` y `muestra.txt` y escribir
   `humor.json`, o el «modo en línea», sin ficheros);
3. qué has comprobado que **no** puede hacer (leer fuera de la carpeta, ejecutar comandos…);
4. que la ejecución con `examples/chat-ejemplo.txt` termina con un `humor.json` válido.

Y añade sus tests en `tests/test_agents.py` con un binario falso en un `PATH` simulado.

## Estilo

Código y comentarios en español, sin dependencias externas y sin cargar nada de internet
desde la página generada. Commits pequeños y con un mensaje que explique el porqué.

Al participar aceptas el [código de conducta](CODE_OF_CONDUCT.md).
