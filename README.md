# Rebobinado

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/logos/horizontal-color-dark.svg">
    <img src="brand/logos/horizontal-color-light.svg" alt="Rebobinado" width="320">
  </picture>
</p>

**El año de tu grupo de chat, contado con humor.** Rebobinado convierte la exportación
de un chat de grupo de WhatsApp en una página web con historias verticales, como las de
las apps de música a final de año: una historia del grupo y otra para cada persona, con
sus números, su personaje, su frase del año y sus premios.

Las estadísticas se calculan en tu ordenador. Para el humor, un agente de IA de terminal
(Claude Code, Codex, OpenCode…) lee **solo una muestra limitada** de mensajes.

[English version](README.en.md) · [Demo con un chat inventado](https://jaet32.github.io/rebobinado/)

<p align="center">
  <img src="docs/img/demo.gif" alt="Animación de la demo: portada con una tarjeta por persona e historias del grupo" width="300">
</p>

<p align="center">
  <img src="docs/img/historias.jpg" alt="Cinco tarjetas de ejemplo: portada del año, tema del año, día más movido, ticket del año y «tu estado con…»">
</p>

## 1. Exporta el chat

Desde el móvil, en el grupo que quieras:

- **Android**: abre el grupo → menú ⋮ → **Más** → **Exportar chat** → **Sin archivos multimedia**.
- **iPhone**: abre el grupo → toca el nombre del grupo arriba → **Exportar chat** → **Sin archivos multimedia**.

Envíate el fichero al ordenador (correo, Drive, AirDrop…). Vale el `.zip` tal cual o el
`.txt` que hay dentro. Funciona con exportaciones de Android e iOS en español y en inglés.

¿Sin el móvil a mano? También puedes exportar desde
[WhatsApp Web en el navegador](docs/export-whatsapp-web.md); el `.zip` que descarga se
usa igual.

## 2. Genera tu Rebobinado

Hay dos formas. Las dos hacen lo mismo y comparten las instrucciones para el agente
([`instrucciones.md`](.claude/skills/rebobinado/instrucciones.md)).

### Opción A: lanzador local (cualquier agente)

Necesitas Python 3.9 o superior y al menos un agente de terminal instalado.

```bash
git clone https://github.com/jaet32/rebobinado.git
cd rebobinado
./rebobinado ~/Descargas/"Chat de WhatsApp con Los del pueblo.zip"
```

El lanzador:

1. Calcula las estadísticas en local y te enseña un resumen.
2. Detecta qué agentes tienes instalados y te deja elegir (o usa `--agent claude`).
3. Te avisa de cuántos mensajes y caracteres pasarán por el modelo de ese agente y te
   pide confirmación (`--yes` para no preguntar).
4. Ejecuta el agente en modo no interactivo y con permisos mínimos para que escriba
   `humor.json`; si tiene errores, le pide que los corrija (hasta dos veces).
5. Genera `rebobinado-AÑO/rebobinado-AÑO.html` y lo abre en el navegador.

Opciones útiles:

| Opción | Para qué |
| --- | --- |
| `--agent claude\|codex\|opencode\|agy` | Elegir agente sin preguntar |
| `--yes` | No pedir confirmación antes de enviar la muestra |
| `--year 2025` | Analizar otro año (por defecto, el del último mensaje) |
| `--merge "Ana R=Ana"` | Unir dos nombres (repetible) |
| `--alias "Contacto 1=Ainara"` | Poner nombre a un contacto sin nombre (repetible; ver abajo) |
| `--exclude "Nombre"` | Dejar fuera a alguien (repetible) |
| `--budget 30000` | Tamaño máximo de la muestra, en caracteres (60 000 por defecto) |
| `--no-agent` | Sin IA: página solo con estadísticas y textos automáticos |
| `--list-agents` | Ver qué agentes hay instalados |

**Contactos sin nombre.** Si alguien del grupo no está en tus contactos, WhatsApp exporta
su número de teléfono como nombre. Rebobinado lo cambia por «Contacto 1», «Contacto 2»…
(por orden de mensajes, también cuando el número aparece dentro de un mensaje o en una
mención) antes de escribir `stats.json` y `muestra.txt`, así que el número no llega al
modelo ni a la página. Al empezar te dice cuántos hay. Para que salga su nombre:

```bash
./rebobinado chat.zip --alias "Contacto 1=Ainara" --alias "Contacto 2=Iker"
```

El alias se puede usar también en `--exclude "Contacto 2"`. Con la skill, díselo a Claude
(«Contacto 1 es Ainara») y repetirá el paso con `--alias`.

#### Agentes compatibles

| Agente | Binario | Cómo se ejecuta | Estado |
| --- | --- | --- | --- |
| Claude Code | `claude` | `claude -p … --restricted --tools Read,Write,Edit --permission-mode acceptEdits`: sin shell ni web, ficheros solo en la carpeta de trabajo | Probado de punta a punta |
| Codex CLI | `codex` | `codex exec --sandbox read-only … -o respuesta -`: no toca ficheros; recibe estadísticas y muestra por stdin y responde con el JSON | Probado de punta a punta |
| OpenCode | `opencode` | `opencode run --dir …` con permisos por `OPENCODE_CONFIG_CONTENT`: editar sí; shell, web y carpetas externas, no | Probado de punta a punta |
| Antigravity CLI | `agy` | `agy --settings '{…deny…}' --output-format text -p "<prompt>"`: ficheros, comandos y MCP denegados solo para esa sesión; recibe estadísticas y muestra en el prompt y responde con el JSON | Probado de punta a punta |
| GitHub Copilot CLI | `copilot` | `copilot` con el prompt por stdin y la respuesta por stdout: deniega en limpio shell, ficheros, web y memoria (`--deny-tool` explícito, que gana sobre cualquier permiso), sin MCP integrados, sin instrucciones personalizadas ni plugins, y neutralizando permisos heredados del entorno; recibe estadísticas y muestra en el prompt y responde con el JSON | Probado de punta a punta con la CLI 1.0.123-2 (stdin y `--deny-tool` verificados en esa versión) |

Solo aparecen los agentes que se han probado de principio a fin. Si usas otro, abre una
*issue* o un PR con la prueba.

> Codex y Antigravity van en «modo en línea»: no tocan ficheros. Codex, porque su sandbox
> de Linux (bubblewrap) no funciona en Ubuntu 24.04 con la configuración por defecto.
> Antigravity, porque sus reglas por carpeta no se pueden combinar con una denegación
> general. Antigravity recibe el prompt como argumento: si no cabe (Linux limita cada
> argumento a 128 KiB), el lanzador reduce la muestra. Su búsqueda web no se puede
> desactivar por configuración; el prompt le pide que no la use.

### Opción B: skill de Claude Code

Si abres Claude Code **dentro de este repositorio**, la skill ya está disponible
(`.claude/skills/rebobinado/`). Para tenerla en cualquier carpeta, instálala en tu usuario:

```bash
./install.sh          # copia la skill en ~/.claude/skills/rebobinado
./install.sh --link   # o un enlace simbólico, que se actualiza con git pull
./install.sh --uninstall
```

O a mano: copia la carpeta `.claude/skills/rebobinado` en `~/.claude/skills/`.

Luego, en Claude Code:

> Hazme el rebobinado de este chat: ~/Descargas/Chat de WhatsApp con Los del pueblo.zip

La skill calcula las estadísticas, te pregunta si quieres unir o renombrar a alguien,
**te pide permiso antes de leer ningún mensaje**, escribe el humor, valida y genera la
página. Si le dices que no, genera la página solo con estadísticas.

### Opción C: a mano, con cualquier otro asistente

```bash
S=.claude/skills/rebobinado/scripts/rebobinado.py
python3 $S prepare chat.zip --out salida      # stats.json + muestra.txt
# Pásale a tu asistente salida/stats.json, salida/muestra.txt y
# .claude/skills/rebobinado/instrucciones.md, y guarda su respuesta en salida/humor.json
python3 $S validate --out salida
python3 $S build --out salida                 # salida/rebobinado-AÑO.html
```

## Qué sale

Una sola página HTML (unos 60-100 KB), sin dependencias ni conexión: el CSS y el JS van
dentro. Una portada con una tarjeta para la historia del grupo y otra por persona. Cada
historia se puede enlazar directamente (`pagina.html#grupo`, `pagina.html#ana`).

- **Historia del grupo**: total de mensajes, tema del año, top de temas, los días más
  movidos y qué pasó, ritmo por meses, horas y días de la semana, ticket del año
  (multimedia, risas, emoji estrella, rachas), quién escribe más, frases del año,
  premios del grupo y resumen.
- **Historia de cada persona**: su personaje, mensajes y puesto, de qué habla, su frase
  del año, su hora punta (y si abre el día o escribe de madrugada), «tu estado con…»,
  su ticket, lo que más brilla y su premio.

Toca a la derecha para avanzar, a la izquierda para volver y mantén pulsado para pausar.
Con teclado: ← →, espacio y Esc. Respeta `prefers-reduced-motion`.

Al pie aparece «Hecho con ♥ Rebobinado» junto a los avatares de los participantes del
chat (iniciales, sin recursos externos). El nombre de la aplicación es el hipervínculo y
lleva el lockup horizontal oficial de la marca (el «R» multicolor + nombre de
[`brand/`](brand/), incrustado en línea), sin mostrar el nombre del repositorio. Para cambiar
el enlace: `--credit-url https://…` o la variable de entorno `REBOBINADO_URL`.
Para usar otro logo en lugar del lockup (con el nombre escrito al lado): `--logo logo.svg`
(SVG limpio, sin `<script>`).
La identidad visual completa (paleta, tipografía, tokens) está en [`DESIGN.md`](DESIGN.md).

Así ha quedado el pie, con capturas reales del demo:

<table>
  <tr>
    <td align="center" width="33%"><img src="docs/img/footer/footer-antes.png" alt="Pie de página antes" width="240"></td>
    <td align="center" width="33%"><img src="docs/img/footer/footer-despues.png" alt="Pie rediseñado con avatares de participantes" width="240"></td>
    <td align="center" width="33%"><img src="docs/img/footer/footer-despues-marca.png" alt="Pie con el lockup de marca" width="240"></td>
  </tr>
  <tr>
    <td align="center"><sub>Antes</sub></td>
    <td align="center"><sub>Rediseño: avatares de participantes</sub></td>
    <td align="center"><sub>Con el kit de marca: lockup oficial enlazado</sub></td>
  </tr>
</table>

El resto de la web se conserva (la portada es idéntica) y en el reproductor solo cambia el
pie «.made», que incorpora el lockup:

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/img/reproductor-antes.png" alt="Reproductor antes del kit de marca" width="200"></td>
    <td align="center" width="50%"><img src="docs/img/reproductor-despues.png" alt="Reproductor con el kit de marca" width="200"></td>
  </tr>
  <tr>
    <td align="center"><sub>Reproductor: antes</sub></td>
    <td align="center"><sub>Reproductor: con el kit de marca</sub></td>
  </tr>
</table>

Captura completa de la portada: [docs/img/portada.png](docs/img/portada.png).

¿Quieres cambiar algún texto? Edita `humor.json` y vuelve a ejecutar `build`.
El formato está descrito en [`instrucciones.md`](.claude/skills/rebobinado/instrucciones.md)
y en [`esquema-humor.json`](.claude/skills/rebobinado/esquema-humor.json).

## Privacidad

- **El análisis es local.** Leer el chat, las estadísticas y la página se hacen con
  Python en tu ordenador. Nada se sube a ningún servidor de Rebobinado (no hay).
- **Solo la muestra pasa por el modelo.** El agente lee `stats.json` (números y palabras
  frecuentes) y `muestra.txt`: unos 60 000 caracteres como máximo, sin teléfonos, correos
  ni enlaces (los autores que solo son un número pasan a ser «Contacto 1», «Contacto 2»…), sin multimedia ni mensajes borrados. Ese texto se envía al proveedor de IA
  del agente que elijas, con sus condiciones. Puedes revisar `muestra.txt` antes de
  confirmar, reducirla con `--budget` o no usar IA (`--no-agent`).
- **El agente no ve el chat original.** Se ejecuta en la carpeta de trabajo, con los
  permisos más estrechos que permite su CLI (ver tabla de agentes).
- **La página no carga nada de fuera** (ni fuentes, ni scripts, ni analítica) y lleva
  `noindex`. Pero contiene frases del grupo: compártela solo con el grupo.
- Cuando acabes, puedes borrar la carpeta de trabajo (`stats.json`, `muestra.txt`,
  `agente.log`). El `.gitignore` del repo ignora `*.zip`, `chats/` y `rebobinado-*/`.

Las instrucciones al agente piden humor cariñoso y **prohíben** salud, fallecimientos,
temas íntimos, conflictos serios y política dura sobre personas concretas. Aun así, es
IA: **lee la página antes de compartirla**.

## Por qué Python (y sin dependencias)

Python 3 viene instalado en macOS y en casi todas las distribuciones de Linux, y su
biblioteca estándar trae todo lo necesario: `zipfile` para el `.zip`, `re` y `datetime`
para el parser, `json`, `argparse`, `unittest` y `webbrowser`. Así no hay que instalar
nada (ni `pip`, ni `npm`), la skill se puede copiar tal cual y el código que toca tus
mensajes es corto y fácil de auditar. Node solo se usa, opcionalmente, para la prueba en
Chrome headless.

## Limitaciones

- Solo exportaciones de WhatsApp en texto (no copias de seguridad ni otras apps).
- Formatos probados: Android e iOS, en español e inglés, 12 y 24 h. Otros idiomas
  pueden funcionar (la fecha se detecta por números), pero los avisos del sistema y la
  multimedia omitida solo se reconocen en español e inglés.
- Si todas las fechas del chat son ambiguas (día y mes ≤ 12), el orden se deduce de la
  secuencia; en casos raros podría confundir día y mes.
- WhatsApp a veces limita la exportación de chats muy largos; solo se analiza lo exportado.
- La página usa fuentes del sistema para no cargar nada externo: la tipografía cambia
  un poco entre dispositivos.
- El humor depende del modelo y de la muestra: con chats enormes, la muestra es una
  pequeña parte del año. Y puede equivocarse: revísalo.
- Las personas que WhatsApp exporta con su número salen como «Contacto 1», «Contacto 2»…
  salvo que uses `--alias` o el agente les ponga `display_name`.

## Desarrollo

```bash
tests/run.sh                                 # tests de Python + verificación en Chrome headless
python3 -m unittest discover -s tests        # solo Python
node tests/browser_check.mjs docs/index.html --shots /tmp/capturas   # Node ≥ 22 + Chrome
examples/regenerar-demo.sh                   # regenera el chat inventado y docs/index.html
```

- `.claude/skills/rebobinado/`: la skill (autocontenida: `SKILL.md`, `instrucciones.md`,
  `esquema-humor.json` y `scripts/`).
  - `scripts/rebobinado.py`: CLI (`prepare`, `stats`, `sample`, `validate`, `build`).
  - `scripts/rebo/`: parser, estadísticas, muestra, humor, render, agentes y lanzador.
  - `scripts/rebo/assets/`: CSS y JS de la página (se incrustan al generar).
- `rebobinado`: el lanzador local.
- `examples/`: chat de ejemplo **inventado** (7 personas ficticias), su `humor.json` y
  lo que vería el agente (`examples/demo/`).
- `docs/`: la demo generada, lista para GitHub Pages.
- `tests/`: tests y fixtures inventadas de cada formato.

## Licencia

[MIT](LICENSE) © 2026 Jon Andoni Ezquerra.

Rebobinado es un proyecto independiente, sin relación con WhatsApp, Meta ni ninguna
plataforma de música.
