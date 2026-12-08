# Cómo contribuir

¡Gracias por echar una mano! Issues y PR, en español o en inglés.
*English: [CONTRIBUTING.en.md](CONTRIBUTING.en.md).*

Antes de nada, lo más importante: **cero datos reales**. Más abajo está el detalle.

## Preparar el entorno

Solo hace falta **Python 3.9 o superior**. No hay dependencias: nada de `pip` ni `npm`.

```bash
git clone https://github.com/jaet32/rebobinado.git
cd rebobinado
python3 -m unittest discover -s tests -v   # la suite de Python
sh tests/run.sh                            # la suite + la prueba en navegador, si puede
```

La prueba en navegador abre `docs/index.html` en Chrome headless a tamaño de móvil
(390×844) y comprueba que la página funciona. Necesita **Node 22 o superior** y Google
Chrome o Chromium (o la ruta en `CHROME=/ruta/al/binario`). Si no los tienes,
`tests/run.sh` la salta y avisa.

El CI ([`tests.yml`](.github/workflows/tests.yml)) hace esto en cada PR:

1. La suite de Python con 3.9, 3.12 y 3.13.
2. `sh examples/regenerar-demo.sh` y comprueba con `git diff --exit-code` que
   `docs/index.html` y `examples/` no cambian. Si cambian, es que se te olvidó regenerar.
3. `node tests/browser_check.mjs docs/index.html` en Chrome headless.

> En Windows, los tests de agentes fallan de momento (los binarios falsos llevan
> *shebang*). Está en la [#9](https://github.com/jaet32/rebobinado/issues/9).

## Dónde está cada cosa

- `.claude/skills/rebobinado/SKILL.md`: la skill de Claude Code.
- `.claude/skills/rebobinado/instrucciones.md`: el prompt común de la skill y del lanzador.
- `.claude/skills/rebobinado/scripts/rebo/`: parser, estadísticas, muestra, validación del
  humor, generador HTML (`render.py` y `assets/`), agentes y lanzador.
- `examples/`: el chat de ejemplo **inventado** y su `humor.json`.
- `docs/`: la demo publicada en GitHub Pages (se genera, no se edita a mano).
- `tests/`: tests con `unittest`, fixtures inventadas y `browser_check.mjs`.

## Reglas del proyecto

### Cero datos reales

Nada de un chat de verdad entra en el repositorio ni en una issue: ni mensajes, ni
nombres, ni teléfonos, ni capturas, ni exportaciones (aunque sean «solo unas líneas»).
Las fixtures y los chats de ejemplo son siempre **inventados**: nombres ficticios y frases
escritas para la ocasión. Si un fallo solo se ve con tu chat, inventa dos o tres líneas con
el mismo formato que lo reproduzcan.

El `.gitignore` ya ignora `*.zip`, `chats/`, `private/`, `salida/` y las carpetas
`rebobinado-*`, pero revisa `git status` antes de cada commit.

### Sin dependencias externas

Solo la biblioteca estándar de Python. La página generada tampoco carga nada de fuera: ni
fuentes, ni scripts, ni analítica. Node solo se usa para la prueba en navegador.

### Un PR por cambio

Un arreglo, una mejora o un agente por PR. Si de paso ves otra cosa, abre otro PR o una
issue. Commits pequeños, con un mensaje que explique el porqué.

### Tests

Cualquier cambio en el parser, las estadísticas, la muestra o el render lleva sus tests:

- **Nuevo formato de exportación** (otro idioma, otro sistema, WhatsApp Web…): añade un
  fragmento inventado en `tests/fixtures/` (por ejemplo, `android_fr.txt`) y una clase en
  `tests/test_parser.py` que compruebe fechas, autores, avisos del sistema y multimedia.
- **Estadísticas o muestra**: `tests/test_stats.py` y `tests/test_sample.py`.
- **Render o validación del humor**: `tests/test_humor_render.py`.
- **Agentes y lanzador**: `tests/test_agents.py`, con un binario falso en un `PATH` simulado.

### Si tocas el CSS, el JS o el render

Regenera la demo y súbela en el mismo PR:

```bash
sh examples/regenerar-demo.sh
```

Esto reescribe `docs/index.html` (y `examples/demo/`) a partir del chat inventado. No
edites `docs/index.html` a mano: el CI lo regenera y falla si no coincide.

## Privacidad: qué sale hacia el modelo

Si tu cambio toca qué ve el agente, tenlo claro y dilo en el PR. Hoy, al modelo del
agente le llegan tres cosas:

- **`instrucciones.md`**, el prompt.
- **`stats.json`**: números del año, el nombre del chat, los nombres de las personas tal
  como salen en la exportación (o como los dejes con `--merge`), palabras y emojis más
  usados y los días más movidos.
- **`muestra.txt`**: una muestra recortada de mensajes de texto, con 60 000 caracteres como
  máximo (`--budget` para menos) y cada mensaje cortado a 280. Se quitan los teléfonos,
  correos y enlaces que aparecen dentro de los mensajes (con expresiones regulares), y no
  entran multimedia, mensajes borrados ni avisos del sistema.

Los **nombres y las frases sí van**, literales. Y si alguien aparece en la exportación con
su número en vez de con un nombre, ese número va como autor salvo que se una con `--merge`.
Por eso no la llamamos «anonimizada»: es una muestra **recortada y sin teléfonos, correos
ni enlaces en el texto**. Usa esa misma descripción en docs y mensajes.

Si encuentras algo que se escapa (un formato de teléfono que no se detecta, un dato que
llega al agente por otra vía…), no abras una issue pública: sigue [SECURITY.md](SECURITY.md).

## Nuevos agentes

Solo se aceptan agentes **probados de punta a punta** con la CLI real: lanzador →
`humor.json` válido → página. En el PR, cuenta:

1. la versión de la CLI y el comando exacto que lanza el lanzador;
2. cómo se limitan los permisos, **lo más estrechos posible**: leer `stats.json` y
   `muestra.txt` y escribir `humor.json`, o el «modo en línea», sin ficheros;
3. qué has comprobado que **no** puede hacer (leer fuera de la carpeta, ejecutar
   comandos, buscar en la web…), y lo que no se pueda desactivar;
4. que con `examples/chat-ejemplo.txt` termina con un `humor.json` válido.

Añade sus tests en `tests/test_agents.py` y su fila en la tabla de agentes de los dos
README.

## Tono del humor

Si tocas `instrucciones.md`, `humor-ejemplo.json` o los textos automáticos: humor
**cariñoso**, de amigos que se quieren, y nada hiriente. Fuera siempre la salud y las
enfermedades, los fallecimientos, la política dura sobre personas concretas y los temas
íntimos. La prueba: ¿se podría leer en voz alta en la cena del grupo sin que nadie se
sienta mal?

## Idioma

- **Docs** en español. Si cambias algo de `README.md`, cambia también `README.en.md`.
- **Código, comentarios y commits** en español, como el resto del repo.
- Issues y PR, en el idioma que prefieras.

## Cómo se fusiona

El mantenedor revisa cada PR y lo fusiona con **squash and merge**: todos tus commits
quedan en uno, con el título del PR. Por eso conviene que el título diga bien qué cambia.

Al participar aceptas el [código de conducta](CODE_OF_CONDUCT.md).
