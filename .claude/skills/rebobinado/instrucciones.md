# Cómo escribir el humor de Rebobinado

Estas instrucciones son las mismas para la skill de Claude Code y para el lanzador
local (`./rebobinado`), que se las pasa a cualquier agente. Tu único trabajo aquí es
**escribir `humor.json`** en la carpeta de trabajo, a partir de dos ficheros que ya
existen en esa misma carpeta:

- `stats.json`: estadísticas del año calculadas en local (mensajes por persona, horas,
  días más movidos, emojis, palabras distintivas, premios automáticos en `records`…).
- `muestra.txt`: una muestra limitada de mensajes de texto, ya sin teléfonos, correos
  ni enlaces. Es lo único del chat que vas a leer. **No busques ni abras el chat
  original ni ningún otro fichero**: no hace falta y no tienes permiso.

## Proceso

1. Lee `stats.json` entero y luego `muestra.txt` entero.
2. Identifica las bromas recurrentes, los momentos del año, cómo habla cada persona
   y qué pasó en los días más movidos (`top_days`). Cruza lo que lees con los números:
   si alguien es el que más escribe de madrugada (`night`), el que abre el día
   (`first_of_day`) o el que más se ríe (`laughs`), úsalo.
3. Escribe `humor.json` siguiendo el esquema de abajo. Usa el campo `author` con el
   nombre **exacto** que aparece en `stats.json` → `persons[].name`.
4. Si tienes forma de ejecutar comandos, valida con
   `python3 <scripts>/rebobinado.py validate --out <carpeta>` y corrige los errores.
   Si no puedes ejecutar comandos, revisa a mano el esquema y los límites de longitud.

## Tono (obligatorio)

- Humor **cariñoso**, de amigos que se quieren: exagerar manías, bromas internas,
  motes, la ironía de los números. Que la persona aludida sea la primera en reírse.
- **Nada hiriente**: ni físico, ni dinero, ni pareja, ni trabajo de nadie como burla,
  ni comparaciones que dejen mal a alguien. Si dudas, fuera.
- **Omite por completo**: salud y enfermedades (propias o de familiares), fallecimientos
  y duelos, embarazos y temas íntimos o sexuales, rupturas, conflictos o discusiones
  serias dentro del grupo, y política dura atribuida a personas concretas. Aunque
  aparezcan en la muestra o sean un «día movido», no los menciones, ni de pasada.
  Si un día muy movido fue por algo así, elige otro día para `big_days`.
- Nada de datos personales: ni teléfonos, ni direcciones, ni apellidos que no estén
  ya en el nombre visible, ni nombres de terceros que no están en el grupo.
- Las frases (`quote`, `quotes`) deben ser **literales** de la muestra (puedes recortar
  y corregir alguna errata evidente). No inventes citas. Elige frases graciosas por sí
  solas, que se entiendan fuera de contexto y que no dejen mal a nadie.
- Escribe en el idioma del chat (`lang`: `"es"` o `"en"`). Frases cortas: van en
  tarjetas de móvil. Respeta los límites de longitud.
- Todo el mundo recibe algo bueno. Quien escribe poco también: «edición limitada»,
  «calidad sobre cantidad»…

## Esquema de `humor.json`

```json
{
  "version": 1,
  "lang": "es",
  "group": {
    "title": "Nombre del grupo (≤ 40)",
    "tagline": "Frase de portada (≤ 120)",
    "total_comment": "Comentario sobre el total de mensajes (≤ 160)",
    "theme": { "title": "El tema del año (≤ 32)", "text": "Por qué (≤ 200)" },
    "topics": ["3 a 5 temas del año (≤ 60 cada uno)"],
    "big_days": [
      { "date": "AAAA-MM-DD", "title": "Qué pasó (≤ 48)", "text": "Contado con gracia (≤ 220)" }
    ],
    "quotes": [{ "text": "Frase literal (≤ 140)", "author": "Nombre visible" }],
    "awards": [{ "title": "Premio (≤ 48)", "winner": "Nombre visible", "reason": "Motivo (≤ 120)" }],
    "closing": "Despedida final (≤ 60)"
  },
  "people": [
    {
      "author": "Nombre EXACTO de stats.json",
      "display_name": "Nombre corto para mostrar (≤ 24, opcional)",
      "character": "Su personaje del año (≤ 60)",
      "topics": "De qué habla (≤ 160)",
      "quote": "Su frase del año, literal (≤ 140)",
      "status_with": "algo o alguien (≤ 40)",
      "status": "Estado de la relación: «Es complicado», «Inseparables»… (≤ 60)",
      "highlights": ["2 a 4 momentos o rasgos (≤ 120 cada uno)"],
      "award": { "title": "Su premio (≤ 48)", "reason": "Motivo (≤ 120)" },
      "hidden": false
    }
  ]
}
```

Reglas del esquema:

- Obligatorios: `version` (= 1), `group.title` y, en cada persona, `author` y `character`.
  Todo lo demás es opcional: si no tienes material bueno para un campo, **omítelo**
  (la tarjeta no se muestra) antes que rellenarlo con algo flojo.
- `big_days`: hasta 3, con fechas de `stats.json` → `top_days` (deben tener mensajes).
- `quotes`: hasta 4. `awards`: entre 4 y 8, repartidos (no todos para la misma persona).
- `people`: una entrada por cada persona de `stats.json`. Si alguien aparece como
  «Contacto 1», «Contacto 2»… (WhatsApp solo tenía su número, que se ha quitado) y en la
  muestra se ve claramente su nombre de pila, puedes ponerlo en `display_name`.
  `hidden: true` quita su historia (úsalo solo si te lo piden).
- «Tu estado con…»: `status_with` es algo muy suyo (una broma recurrente, un objeto,
  otra persona del grupo) y `status` es la relación en tono de red social.
- Nada de HTML ni Markdown en los textos: texto plano (los emojis sí valen).

## Antes de terminar

Repasa cada texto con esta pregunta: «¿podría leerse esto en voz alta en la cena del
grupo sin que nadie se sienta mal?». Si no, cámbialo o quítalo.
