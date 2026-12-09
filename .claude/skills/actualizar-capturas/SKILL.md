---
name: actualizar-capturas
description: Actualiza las capturas del README (portada, reproductor e historias.jpg) cuando cambia la web de Rebobinado — kit de marca, sonidos, iconos o nuevas pantallas. Úsala cuando alguien pida «actualizar las capturas», «regenerar el README», «refrescar historias.jpg» o similar.
---

# Actualizar capturas del README

Las imágenes del README viven en `docs/img/` y deben verse bien, pesar poco y
mostrar el estado actual de la web:

| Archivo | Contenido | Tamaño objetivo |
| --- | --- | --- |
| `historias.jpg` | 5 pantallazos de historias en franja horizontal (1500×649) | ≤ 150 KB |
| `portada.png` | Portada de la demo (780×1688, 256 colores) | ≤ 100 KB |
| `reproductor.png` | Reproductor abierto sobre una historia (390×844, 256 colores) | ≤ 250 KB |
| `demo.gif` | Grabación de pantalla (solo manual, ver más abajo) | — |

## Pasos

1. **Si cambió la web, regenera la demo** (los CI fallan si `docs/index.html`
   no está sincronizada con los scripts):

   ```sh
   sh examples/regenerar-demo.sh
   ```

2. **Captura portada y reproductor** (Chrome headless vía CDP, sin
   dependencias). El reproductor se obtiene tocando la tarjeta de una historia
   del grupo:

   ```sh
   CHROME="C:\Program Files\Google\Chrome\Application\chrome.exe" \
     node .claude/skills/actualizar-capturas/scripts/page_shot.mjs \
     docs/index.html /tmp/rebo/portada.png /tmp/rebo/reproductor.png
   ```

   En Windows, exporta antes `$env:CHROME` con la ruta de Chrome.

3. **Captura los 11 pantallazos numerados** de todas las historias (portada del
   año, tema, día, ritmo, ticket, premios, estado, frase…). La salida se usa
   para componer `historias.jpg` y sirve de verificación visual:

   ```sh
   node tests/browser_check.mjs docs/index.html --shots /tmp/rebo/shots
   ```

   Todos los chequeos deben terminar en «Todo bien».

4. **Compón y optimiza** las imágenes del README con un solo comando:

   ```sh
   python .claude/skills/actualizar-capturas/scripts/actualizar_capturas.py \
     --shots /tmp/rebo/shots \
     --portada /tmp/rebo/portada.png \
     --reproductor /tmp/rebo/reproductor.png
   ```

   El script escribe `docs/img/historias.jpg`, `docs/img/portada.png` y
   `docs/img/reproductor.png` (cuantizados a 256 colores, optimizados) e
   imprime el peso final de cada uno.

5. **Actualiza el texto si cambió algo**: si se añade una pantalla nueva
   (p. ej. un icono de sonido o una historia extra), enlázala también en
   `README.md` y `README.en.md` y ajusta el texto alternativo de
   `historias.jpg` si el orden o el contenido de las tarjetas cambia. La
   documentación de pie de página y comparativas antes/después va solo en la
   PR, no en el README.

6. **Comprueba** que nada se ha roto:

   ```sh
   node tests/browser_check.mjs docs/index.html
   python -m pytest tests/test_humor_render.py -q
   ```

## Notas

- `historias.jpg` usa estos cinco pantallazos, en este orden:
  `02-grupo-portada`, `04-grupo-tema`, `05-grupo-dia`, `07-grupo-ticket`,
  `10-persona-estado` (cada uno reducido a 300×649). Si las tarjetas de la
  demo cambian, elige los pantallazos equivalentes y ajusta `PANELS` en
  `scripts/actualizar_capturas.py`.
- `demo.gif` es una grabación de pantalla: no se puede regenerar con estos
  scripts. Si la UX cambia de forma visible, grabar una nueva y sustituirla
  manteniéndola ligera (≈300×650, paleta reducida).
- El HTML generado no incrusta imágenes raster: todo es SVG/CSS inline, así
  que optimizar las imágenes del repo no afecta al peso de la página final.