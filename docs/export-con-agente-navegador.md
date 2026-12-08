# Exportar el chat con un agente que tenga herramientas de navegador

rebobinado espera un `.zip` o `.txt` exportado del chat. Ese paso también lo puede hacer
un agente de IA **si tiene herramientas de navegador** (la extensión de Copilot Browser
en GitHub Copilot, Playwright MCP o chrome-devtools MCP en Claude Code, o similares).

El prompt de abajo es agnóstico del harness: funciona con cualquier agente que sepa
navegar, hacer clic y leer la página. Cópialo y rellena el nombre del grupo.

## Prompt listo

```text
Exporta un chat de WhatsApp Web para pasárselo a rebobinado.

Chat: «NOMBRE DEL GRUPO»

Pasos:
1. Abre https://web.whatsapp.com con tus herramientas de navegador. Si no las tienes,
   para aquí y pídele al usuario una exportación manual (README del repo, sección
   «Exporta el chat», o docs/export-whatsapp-web.md).
2. Comprueba que hay sesión iniciada (lista de chats visible). Si aparece un código QR,
   pide al usuario que lo escanee desde su móvil y espera su confirmación.
3. Busca en la lista de chats el grupo «NOMBRE DEL GRUPO» y ábrelo.
4. Abre el menú de opciones (⋮) de la barra superior de la conversación y pulsa
   «Exportar chat».
5. En el diálogo, elige «Todos los mensajes» y confirma con «Exportar».
6. Localiza el fichero descargado (normalmente en la carpeta de Descargas, con un
   nombre tipo «NOMBRE DEL GRUPO.zip») y comunica su ruta completa.

Restricciones: solo navegar y exportar. No envíes mensajes, no marques nada como
leído, no borres nada, no abras otros chats.
```

## Notas por tipo de agente

- **GitHub Copilot (extensión Copilot Browser en Chrome)**: la extensión se habilita
  *por perfil* de Chrome; si tienes varios perfiles, instálala en el que tenga la sesión
  de WhatsApp Web. Cada operación sobre la página necesita tu aprobación en el
  navegador conectado.
- **Claude Code u otros con Playwright MCP**: usa un perfil persistente (`--user-data-dir`
  o el contexto por defecto con storage state) e inicia sesión en WhatsApp Web una sola
  vez; las siguientes sesiones ya entran sin QR.
- **chrome-devtools MCP**: necesita un Chrome arrancado con `--remote-debugging-port`
  (p. ej. `chrome.exe --remote-debugging-port=9222 --user-data-dir="<perfil>"`), con la
  sesión de WhatsApp Web iniciada en ese perfil.
- **Interfaz de WhatsApp Web**: pasos verificados en diciembre de 2026; el diálogo de
  exportación incluye un selector de intervalo de fechas. Si cambia la interfaz, el
  prompt sigue siendo válido: describe la intención («exportar chat completo») y el
  agente debe adaptar los clics.

## Privacidad

La exportación se queda en tu ordenador. rebobinado nunca pasa el chat original al
modelo: calcula las estadísticas en local y solo envía una muestra anonimizada
(sin teléfonos, correos ni enlaces) para generar el humor.