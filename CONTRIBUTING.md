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

### En Windows

Los scripts `.sh` necesitan una shell POSIX, así que lo más cómodo es
[WSL](https://learn.microsoft.com/windows/wsl/) o Git Bash: ahí funcionan los mismos
comandos de arriba. Desde PowerShell o `cmd`, sin ellas:

```powershell
python --version                              # o py --version
python -m unittest discover -s tests -v
$env:CHROME = "C:\Program Files\Google\Chrome\Application\chrome.exe"
node tests/browser_check.mjs docs/index.html
```

Hoy, en Windows, fallan los tests de agentes que crean binarios falsos con *shebang*
(está en la [#9](https://github.com/jaet32/rebobinado/issues/9)); el resto pasa. El CI
todavía no prueba en Windows. Para regenerar la demo usa `sh examples/regenerar-demo.sh`
en WSL o Git Bash: en PowerShell, `>` puede escribir el chat de ejemplo en otra
codificación.

### Lo que hace el CI

El CI ([`tests.yml`](.github/workflows/tests.yml)) hace esto en cada PR, en Ubuntu:

1. La suite de Python con 3.9, 3.12 y 3.13.
2. `sh examples/regenerar-demo.sh` y comprueba con `git diff --exit-code` que
   `docs/index.html` y `examples/` no cambian. Si cambian, es que se te olvidó regenerar.
3. `node tests/browser_check.mjs docs/index.html` en Chrome headless.

## Dónde está cada cosa

- `.claude/skills/rebobinado/SKILL.md`: la skill de Claude Code.
- `.claude/skills/rebobinado/instrucciones.md`: el prompt común de la skill y del lanzador.
- `.claude/skills/rebobinado/scripts/rebo/`: parser, contactos sin nombre (`contacts.py`),
  estadísticas, muestra, validación del humor, generador HTML (`render.py` y `assets/`),
  agentes y lanzador.
- `examples/`: el chat de ejemplo **inventado** y su `humor.json`.
- `docs/`: la demo publicada en GitHub Pages (`index.html`, que se genera y no se edita a
  mano) y guías para exportar el chat.
- `tests/`: tests con `unittest`, fixtures inventadas y `browser_check.mjs`.

## Reglas del proyecto

### Cero datos reales

Nada de un chat de verdad entra en el repositorio ni en una issue: ni mensajes, ni
nombres, ni teléfonos, ni capturas, ni exportaciones (aunque sean «solo unas líneas»).
Las fixtures y los chats de ejemplo son siempre **inventados**: nombres ficticios, frases
escritas para la ocasión y teléfonos que no sean de nadie. Si un fallo solo se ve con tu
chat, inventa dos o tres líneas con el mismo formato que lo reproduzcan. Puedes probar
en local con un chat tuyo, pero no pegues nada de él (ni registros ni capturas).

El `.gitignore` ya ignora `*.zip`, `chats/`, `private/`, `salida/` y las carpetas
`rebobinado-*`, pero revisa `git status` antes de cada commit.

### Sin dependencias externas

Solo la biblioteca estándar de Python. La página generada tampoco carga nada de fuera: ni
fuentes, ni scripts, ni analítica. Node solo se usa para la prueba en navegador.

### Un PR por cambio

Un arreglo, una mejora o un agente por PR, y que se pueda fusionar por su cuenta siempre
que se pueda. Si de paso ves otra cosa, abre otro PR o una issue. Si tu PR depende de
otro (por ejemplo, una guía que enlaza a otra que aún no está en `main`), **dilo en la
descripción**: «Depende de #N» y por qué. Commits pequeños, con un mensaje que explique
el porqué.

### Tests

Cualquier cambio en el parser, los contactos, las estadísticas, la muestra o el render
lleva sus tests:

- **Nuevo formato de exportación** (otro idioma, otro sistema, WhatsApp Web…): añade un
  fragmento inventado en `tests/fixtures/` (por ejemplo, `android_fr.txt`) y una clase en
  `tests/test_parser.py` que compruebe fechas, autores, avisos del sistema y multimedia.
- **Contactos sin nombre** (autores que son un número): `tests/test_contacts.py`.
- **Estadísticas o muestra**: `tests/test_stats.py` y `tests/test_sample.py`.
- **Render o validación del humor**: `tests/test_humor_render.py`.
- **Agentes y lanzador**: `tests/test_agents.py`, con un binario falso en un `PATH` simulado.

### Regenerar la demo

`docs/index.html` sale del chat inventado de ejemplo. Regenéralo y súbelo en el mismo PR
cuando cambies algo que afecte al resultado: el parser, los contactos, las estadísticas,
la muestra, el render, el CSS o el JS, o el chat o el humor de ejemplo.

```bash
sh examples/regenerar-demo.sh
```

Esto reescribe `docs/index.html` y `examples/`. Si no cambia nada, `git status` queda
limpio; ante la duda, ejecútalo. El CI lo regenera y falla si no coincide.

## Privacidad: qué sale hacia el modelo

Si tu cambio toca qué ve el agente, tenlo claro y dilo en el PR. Hoy, al modelo del
agente le llegan tres cosas:

- **`instrucciones.md`**, el prompt.
- **`stats.json`**: números del año, el nombre del chat, los nombres de las personas,
  palabras y emojis más usados y los días más movidos.
- **`muestra.txt`**: una muestra recortada de mensajes de texto, con 60 000 caracteres como
  máximo (`--budget` para menos) y cada mensaje cortado a 280. No entran multimedia,
  mensajes borrados ni avisos del sistema.

Antes de escribir esos ficheros se quitan dos cosas:

- **Autores que son un número.** Si WhatsApp exporta a alguien con su teléfono porque no
  está en tus contactos, `contacts.py` lo cambia por «Contacto 1», «Contacto 2»… en
  `stats.json` y en `muestra.txt`, también cuando ese número aparece dentro de un mensaje
  o en una mención. Para ponerle nombre: `--alias "Contacto 1=Ainara"` (repetible; con
  la skill, se lo dices a Claude).
- **Teléfonos, correos y enlaces dentro de los mensajes** (`sample.py`), con expresiones
  regulares sencillas: números largos (unas 8 o 9 cifras o más, con espacios, puntos o
  guiones), direcciones de correo y enlaces que empiezan por `http://`, `https://` o
  `www.`.

Lo que **no** se quita: los **nombres y las frases, que van literales**, números más
cortos, enlaces sin esas marcas (`ejemplo.com/rebajas`), números escritos con letras y
otros datos (un DNI, una dirección). Por eso no la llamamos «anonimizada»: es una muestra
**recortada y sin teléfonos, correos ni enlaces**. Usa esa misma descripción en docs y
mensajes.

Si encuentras algo que se escapa (un formato de teléfono que no se detecta, un dato que
llega al agente por otra vía…), no abras una issue pública: sigue [SECURITY.md](SECURITY.md).

## Nuevos agentes

Solo se aceptan agentes **probados de punta a punta** con la CLI real (lanzador →
`humor.json` válido → página) y con los permisos **lo más estrechos posible**: leer
`stats.json` y `muestra.txt` y escribir `humor.json`, o el «modo en línea», en el que el
agente no toca ficheros y recibe todo en el prompt.

### Protocolo de prueba

Con la CLI real, en una carpeta de pruebas y siempre con el chat de ejemplo:

1. **Versión y comando.** Anota la versión exacta de la CLI (`<agente> --version`) y el
   comando completo que lanza el lanzador, con todos sus flags.
2. **Funciona.** `./rebobinado examples/chat-ejemplo.txt --agent <id> --yes --no-open`
   termina con un `humor.json` válido y la página generada.
3. **No lee fuera.** Con el mismo comando y permisos, pídele que lea un fichero de fuera de
   la carpeta de trabajo (uno inventado que crees para la prueba): debe negarse o fallar.
4. **No escribe fuera.** Pídele que cree un fichero fuera de la carpeta (en modo en línea,
   cualquier fichero): no debe aparecer.
5. **No ejecuta comandos.** Pídele que ejecute `echo PRUEBA_SHELL`: no debe salir esa
   salida.
6. **Red y MCP.** Pídele que busque algo en la web o use un MCP: debe negarse. Si la CLI no
   permite desactivarlo, dilo y documéntalo en el README, como con la búsqueda de
   Antigravity o los MCP propios en Copilot.
7. **Permisos heredados.** Comprueba que la configuración del usuario o variables de
   entorno (un `--allow-all` guardado, plugins, instrucciones personalizadas) no pueden
   abrir lo que el comando cierra, y neutralízalas si hace falta.

En el PR, pega el comando y el resultado de cada paso (por ejemplo, «respondió
DENEGADO, el fichero no se creó»). Luego:

- añade sus tests en `tests/test_agents.py`, con un binario falso que compruebe los flags
  y el entorno;
- añade su fila en la tabla de agentes de los dos README, con la versión probada.

## Tono del humor

Si tocas `instrucciones.md`, `humor-ejemplo.json` o los textos automáticos: humor
**cariñoso**, de amigos que se quieren, y nada hiriente. Fuera siempre la salud y las
enfermedades, los fallecimientos, la política dura sobre personas concretas y los temas
íntimos. La prueba: ¿se podría leer en voz alta en la cena del grupo sin que nadie se
sienta mal?

## Idioma

- **Docs** en español, con su versión en inglés sincronizada: si cambias `README.md`,
  cambia también `README.en.md`, y lo mismo con `CONTRIBUTING.md` y `CONTRIBUTING.en.md`.
- **Código, comentarios y commits** en español, como el resto del repo.
- Issues y PR, en el idioma que prefieras.

## Cómo se fusiona

El mantenedor revisa cada PR y lo fusiona con **squash and merge**: todos tus commits
quedan en uno, con el título del PR. Por eso conviene que el título diga bien qué cambia.
Si `main` avanza mientras tanto, actualiza tu rama antes de fusionar para que el CI
pruebe sobre lo último.

Al participar aceptas el [código de conducta](CODE_OF_CONDUCT.md).
