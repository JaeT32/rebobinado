---
name: rebobinado
description: Convierte un chat de grupo exportado de WhatsApp (.zip o .txt) en un resumen del año con humor, en una página HTML con historias tipo «stories» (una del grupo y una por persona). Úsala cuando alguien quiera «el resumen del año», un «wrapped», «rebobinado» o algo parecido de su grupo de WhatsApp a partir de una exportación del chat.
---

# Rebobinado

Convierte la exportación de un chat de grupo de WhatsApp en una página HTML con el año
del grupo contado con humor. Las estadísticas se calculan en local con Python (solo
biblioteca estándar); tú solo lees una **muestra limitada** de mensajes para escribir
los textos con gracia.

`SKILL_DIR` es la carpeta de este fichero. Los scripts están en `SKILL_DIR/scripts/`.

## Flujo

### 1. Pide el chat

Si el usuario no ha dado la ruta, pídesela. Si no sabe exportarlo, explícaselo:

- **Android**: abre el grupo → ⋮ → Más → Exportar chat → **Sin archivos multimedia**.
- **iPhone**: abre el grupo → toca el nombre del grupo → Exportar chat → **Sin archivos multimedia**.

Vale el `.zip` tal cual o el `.txt` de dentro.

### 2. Estadísticas (local, sin leer mensajes)

Elige una carpeta de trabajo nueva junto al chat, por ejemplo `rebobinado-<año>/`, y ejecuta:

```bash
python3 SKILL_DIR/scripts/rebobinado.py stats "<ruta al chat>" --out "<carpeta>"
```

Opciones útiles: `--year 2025` (por defecto, el año del último mensaje),
`--merge "Ana R=Ana"` para unir nombres, `--exclude "Nombre"` y
`--alias "Contacto 1=Ainara"` para poner nombre a un contacto sin nombre.
Enseña al usuario el resumen (personas y mensajes) y pregúntale si quiere unir o
renombrar a alguien antes de seguir.

**Contactos sin nombre.** Si alguien del grupo no está en los contactos de quien exportó
el chat, WhatsApp pone su número de teléfono como autor. El script lo sustituye (como
autor y dentro de los mensajes) por «Contacto 1», «Contacto 2»… por orden de mensajes,
y avisa de cuántos hay («Hay N contactos sin nombre…»). Tú nunca ves el número. Si sale
ese aviso, díselo al usuario: cuántos contactos sin nombre hay, cuántos mensajes tiene
cada uno, y que si quiere que en la página salga su nombre puede decírtelo; entonces
repite este paso con `--alias "Contacto 1=Nombre"` (una vez por contacto). Si no, la
página usará «Contacto N». No le pidas el número ni intentes adivinarlo.

### 3. Pide permiso antes de leer mensajes

**No leas ningún mensaje sin confirmación explícita.** Explica, con estas ideas:

> Para escribir el humor (personajes, frases del año, premios…) necesito leer una
> muestra de unos 60 000 caracteres de mensajes (sin teléfonos, correos ni enlaces).
> Ese texto pasará por el modelo de IA de esta sesión. El resto del chat no sale de tu
> ordenador. ¿Sigo? También puedo generar la página solo con estadísticas, sin leer nada.

- Si dice que no: salta al paso 6 sin `humor.json` (la página llevará textos automáticos).
- Si quiere menos texto: usa `--budget 30000` (o lo que pida) en el paso 4.

### 4. Muestra

```bash
python3 SKILL_DIR/scripts/rebobinado.py sample "<ruta al chat>" --out "<carpeta>" [--year …] [--merge …] [--budget 60000]
```

Usa las mismas opciones `--year`, `--merge`, `--alias` y `--exclude` que en el paso 2,
para que los alias de la muestra coincidan con los de `stats.json`.
No abras el chat original: solo `stats.json` y `muestra.txt`.

### 5. Escribe el humor

Lee y sigue **`SKILL_DIR/instrucciones.md`** al pie de la letra (tono, temas prohibidos,
esquema y límites). Escribe `<carpeta>/humor.json` y valida:

```bash
python3 SKILL_DIR/scripts/rebobinado.py validate --out "<carpeta>"
```

Corrige los errores hasta que sea válido. Los avisos de longitud conviene arreglarlos.

### 6. Genera la página

```bash
python3 SKILL_DIR/scripts/rebobinado.py build --out "<carpeta>"
```

Crea `<carpeta>/rebobinado-<año>.html`: un único fichero que funciona sin conexión.
Dale al usuario la ruta y ofrécele abrirlo (`xdg-open`, `open` o `start`).

### 7. Opcional: vídeos para WhatsApp

Un HTML no se entiende enviado por WhatsApp. Si el usuario lo quiere compartir por
ahí, ofrece convertirlo a MP4 (uno por historia, vertical, ~1 MB cada uno):

```bash
node SKILL_DIR/scripts/make_video.mjs "<carpeta>/rebobinado-<año>.html" --out "<carpeta>/videos"
```

Necesita Node ≥ 22, Chrome y ffmpeg (sin paquetes de Node; usa `CHROME=` y `FFMPEG=`
si los binarios no están en el PATH). Opciones: `--segundos N` (duración de cada
tarjeta, por defecto 5), `--story ID` (una sola historia, repetible) y `--alto N`
(píxeles de alto, por defecto 1280). Explica que los vídeos llevan las frases del
grupo: compartir solo con el grupo.

### 8. Cierra

Recuérdale al usuario que la página contiene frases del grupo: que la comparta solo
con el grupo, y que puede borrar la carpeta de trabajo (`stats.json` y `muestra.txt`)
cuando acabe. Si quiere cambiar algún texto, edita `humor.json` y repite el paso 6.
