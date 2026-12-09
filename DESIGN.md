---
version: alpha
name: Rebobinado
description: Identidad visual para relatos anuales de chats, privada, expresiva y autocontenida.
colors:
  primary: '#D6FF3F'
  on-primary: '#0B0B0F'
  secondary: '#7B5CFF'
  magenta: '#FF3FA5'
  orange: '#FF7A2F'
  yellow: '#FFD600'
  lime: '#D6FF3F'
  green: '#39F98A'
  cyan: '#2AD4FF'
  violet: '#7B5CFF'
  background: '#0B0B0F'
  surface: '#17181F'
  surface-raised: '#242630'
  border: '#424450'
  on-surface: '#F7F5EE'
  muted: '#B7B8C7'
  error: '#FF8088'
  focus: '#D6FF3F'
  group-start: '#FF3FA5'
  group-end: '#FFAE38'
  person-violet: '#351477'
  person-lime: '#C7F733'
  person-blue: '#153D8A'
  person-pink: '#FF72B8'
  person-green: '#0B5944'
typography:
  display:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 64px
    fontWeight: 900
    lineHeight: 0.94
    letterSpacing: -0.045em
  headline-lg:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 48px
    fontWeight: 900
    lineHeight: 1
    letterSpacing: -0.035em
  headline-md:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 32px
    fontWeight: 850
    lineHeight: 1.06
    letterSpacing: -0.025em
  headline-sm:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 24px
    fontWeight: 800
    lineHeight: 1.12
    letterSpacing: -0.02em
  body-md:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 16px
    fontWeight: 400
    lineHeight: 1.5
  body-sm:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 12px
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: 0.12em
  button:
    fontFamily: system-ui, Segoe UI, sans-serif
    fontSize: 14px
    fontWeight: 700
    lineHeight: 1.3
  sm:
    display:
      fontFamily: system-ui, Segoe UI, sans-serif
      fontSize: 40px
      fontWeight: 900
      lineHeight: 1
      letterSpacing: -0.04em
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  2xl: 48px
  3xl: 64px
  touch: 44px
  max-width: 1120px
  sm-layout:
    gutter: 12px
    margin: 16px
    columns: 2
  lg-layout:
    gutter: 16px
    margin: 32px
    columns: 5
rounded:
  sm: 8px
  md: 16px
  lg: 24px
  full: 9999px
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 250ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-in
  story-progress:
    duration: 7000ms
    delay: 0ms
    timingFunction: linear
  audio-fade:
    duration: 200ms
    delay: 0ms
    timingFunction: ease-in-out
components:
  button-primary:
    backgroundColor: '{colors.primary}'
    textColor: '{colors.on-primary}'
    typography: '{typography.button}'
    rounded: '{rounded.full}'
    padding: '{spacing.md}'
    height: '{spacing.touch}'
  button-secondary:
    backgroundColor: '{colors.surface}'
    textColor: '{colors.on-surface}'
    typography: '{typography.button}'
    rounded: '{rounded.full}'
    padding: '{spacing.md}'
    height: '{spacing.touch}'
  card-group:
    backgroundColor: '{colors.group-end}'
    textColor: '{colors.on-primary}'
    rounded: '{rounded.md}'
    padding: '{spacing.md}'
    typography: '{typography.headline-md}'
  card-person:
    backgroundColor: '{colors.person-violet}'
    textColor: '{colors.on-surface}'
    rounded: '{rounded.md}'
    padding: '{spacing.md}'
    typography: '{typography.headline-sm}'
  story-control:
    backgroundColor: '{colors.surface}'
    textColor: '{colors.on-surface}'
    rounded: '{rounded.full}'
    size: '{spacing.touch}'
  chip:
    backgroundColor: '{colors.primary}'
    textColor: '{colors.on-primary}'
    rounded: '{rounded.full}'
    typography: '{typography.label}'
  focus:
    backgroundColor: '{colors.background}'
    textColor: '{colors.focus}'
---

# Rebobinado | Design system

## Overview

Rebobinado transforma la actividad anual de un grupo de chat en historias visuales, cercanas y compartibles. La personalidad es **enérgica, cálida, editorial y juguetona**, sin copiar la identidad de Spotify ni WhatsApp. La R con dos triángulos hacia la izquierda representa volver a los recuerdos. El fondo casi negro y la tipografía contundente dejan que el color marque el ritmo. Esta es una propuesta de identidad v1.0, no una afirmación de que todos los componentes estén implementados actualmente.

El producto genera un HTML autocontenido, sin dependencias de red. La experiencia básica y el contenido existente prevalecen frente a añadir nuevas funciones decorativas. Para la marca, consulta `@brand/usage/BRAND.md`; para una demostración navegable de componentes, `@preview/index.html`.

## Colors

El color primario de interacción es lima (texto carbón); violeta, magenta, naranja, amarillo, verde y cian son acentos expresivos. El fondo carbón, superficies neutras y texto hueso mantienen la jerarquía. Los colores de las tarjetas no representan categorías sensibles ni inferencias sobre personas. Mantén un contraste WCAG AA mínimo de 4.5:1 para texto normal y 3:1 para texto grande y controles. No confíes en la luminosidad de una sola parada de un gradiente: comprueba la zona completa bajo el texto y añade un fondo sólido o una veladura si hace falta.

Los gradientes son composiciones CSS (no tokens de color simples). Usa `@design/tokens.css` para sus definiciones exactas. El grupo usa magenta a naranja, con tinta oscura; las personas alternan violeta oscuro, lima, azul profundo, rosa y verde oscuro. Los tonos brillantes se reservan para las zonas de contraste controlado. No uses el arcoíris completo como fondo de cada botón.

## Typography

El logotipo usa contornos vectoriales propios incluidos en los SVG; no es necesario instalar una fuente. En la UI se prioriza `system-ui` con Segoe UI/Arial/sans-serif como alternativas locales, sin Google Fonts ni peticiones externas. Titulares en peso 800–900, números grandes y etiquetas de sección en mayúsculas espaciadas. Cuerpo en frase normal; nombres largos deben crecer o ajustarse por palabras, nunca cortarse arbitrariamente a mitad de palabra salvo desbordamiento de un único token. No ocultar nombres o métricas mediante ellipsis sin una alternativa accesible. Usar `clamp()` para titulares fluidos; en las historias se admite `cqw` con fallback. Preferir cifras tabulares en gráficos, y formatos numéricos según idioma.

## Layout

Vista principal: ancho fluido hasta 1120 px, márgenes móviles de 16 px y escritorio de 32 px, ritmo base de 8 px con pasos de 4 px. El título precede a la tarjeta de grupo de ancho completo y después a las tarjetas de participantes (rejilla adaptable; dos columnas cuando quepan y una en anchos estrechos; hasta cinco en escritorio). Evitar alturas rígidas si el texto puede crecer. El reproductor mantiene formato vertical con áreas seguras, controles superiores y progreso visible. No bloquear zoom ni orientación. Las áreas táctiles tienen al menos 44 × 44 px como objetivo de producto. Verificar a 320, 390, 768 y 1280 px y zoom 200%.

## Elevation & Depth

Superficies planas y contrastadas, contornos discretos y luces radiales suaves en el fondo. El brillo es decorativo y nunca delimita por sí solo un componente ni reduce legibilidad. Nada de resplandor fuerte en el texto o en el logotipo pequeño. Modales con fondo oscuro estable y foco evidente. Usar sombras solo cuando separan capas.

## Shapes

Radio 8 px para elementos pequeños, 16 px para tarjetas, 24 px para superficies amplias y radio completo para chips y controles redondos. El símbolo R de marca no se deforma, rota ni redibuja por componente. Iconografía simple de trazo uniforme, puntas redondeadas; rewind conserva sus dos triángulos. La marca no necesita una placa salvo el icono de aplicación.

## Motion & Micro-interaction

Transiciones cortas para cambios de estado; entradas y salidas por opacidad/transform. Mantener el progreso de historias de 7 segundos que usa el producto, con pausa, navegación anterior/siguiente y cierre. Respetar `prefers-reduced-motion` desactivando animaciones decorativas y usando cambios instantáneos. No introducir bucles parpadeantes. Sonido ambiental: propuesta opcional, silencio inicial, activación explícita, botón y tecla M, fade corto, respetar pausa/pestaña oculta y liberar recursos al cerrar. No implica que el audio esté implementado.

## Voice & Content Strategy

Tono cariñoso, breve y celebratorio. Nunca humor hiriente sobre personas, salud, fallecimientos, intimidad o política personal. Usa «Rebobinado», «historia del grupo», «cada persona», «ver historia», «pausar», «activar sonido». Evitar afirmar que la muestra está totalmente anonimizada. En materiales públicos, usar solo datos inventados: «GRUPO DE EJEMPLO», «Persona A», «Persona B», «Persona C», «Persona D», «Persona E» y métricas sintéticas. No copiar capturas, nombres, conversaciones, números de teléfono, identificadores ni citas reales. La interfaz generada para uso personal sí puede mostrar los datos autorizados del chat, pero no se incorporan a la documentación, tests ni demos públicas. Mantener ES/EN cuando se cambien cadenas del producto.

## Components

Ver `@preview/index.html#components` y `@design/tokens.css`. El HTML de muestra funciona sin red. Los SVG independientes de `brand/icons/` son un catálogo, no una dependencia de runtime; si se incorporan al generador, incrustar el contenido SVG o data URI al construir el HTML.

- **Tarjeta de grupo:** jerarquía dominante, degradado cálido, título en tinta oscura, subtítulo legible, elemento interactivo semántico.
- **Tarjeta de persona:** tema de color alternado, nombre con wrapping, una frase corta opcional, contraste según tema. No truncar por diseño.
- **Reproductor:** tarjeta activa, progreso por segmentos, anterior/siguiente, pausa y cerrar; botones reales con nombres accesibles, foco visible y retorno al disparador al cerrar. No depender solo del gesto táctil. Sonido solo si se implementa.
- **Botones y chips:** acción primaria lima, secundaria carbón con borde, deshabilitado legible; foco con contorno de 3 px y separación. No simular controles inexistentes en la app.
- **Gráficos:** línea de base común, etiquetas con espacio reservado, valores y unidades claros; texto o resumen equivalente accesible. No usar solo color para comunicar datos.
- **Firma:** usar el lockup horizontal pequeño o texto «Hecho con Rebobinado», sin competir con el contenido. El nombre de la aplicación es el hipervínculo (sin mostrar el repositorio) y el corazón magenta va entre «con» y el logo. Para README claro/oscuro usar las variantes correspondientes. Estado actual en la web generada: [pie antes](docs/img/footer/footer-antes.png) → [pie con avatares](docs/img/footer/footer-despues.png) → [pie con el lockup](docs/img/footer/footer-despues-marca.png).

## Do's and Don'ts

- Sí: marca con espacio libre, tipografía editorial, gradientes contenidos, alto contraste y datos sintéticos en recursos públicos.
- Sí: HTML de producto sin peticiones externas, SVG accesible, tokens coherentes, controles teclado/táctil y respeto a movimiento reducido.
- No: cambiar la proporción del logo, recolorearlo arbitrariamente, añadir halos al texto, imponer el color de marca a todos los controles, copiar logos de terceros o mostrar datos privados en ejemplos.
- No: instalar dependencias de diseño en el runtime del proyecto. Las herramientas de lint/export y la galería son exclusivamente de desarrollo.
- No: editar manualmente la demo generada. Si se integra esta propuesta, actualizar fuentes del generador, regenerar la demo con el pipeline existente y validar tests; no presentar el kit como aprobado por el mantenedor.
