# Exportar el chat con un agente que tenga herramientas de navegador

> ⚠️ **Opción avanzada. Lee esto antes de usarla.**
>
> Esto **no** es el flujo habitual de rebobinado: la exportación manual (desde el
> móvil o desde [WhatsApp Web](../README.md)) procesa un fichero que ya está en tu
> ordenador, con un alcance de datos reducido. Aquí le das a un agente acceso a una
> **sesión de WhatsApp Web autenticada**: ese agente puede ver **todos tus chats**,
> no solo el grupo que quieras exportar, y puede recibir mensajes o capturas de
> otras conversaciones en su contexto de navegación *antes* de que rebobinado
> aplique ningún filtro.
>
> Un prompt que diga «no envíes mensajes» o «no abras otros chats» es una
> **instrucción**, no un mecanismo de seguridad: solo lo cumple un agente que
> quiera cumplirla. Además, no puedes garantizar que la operación sea estrictamente
> de solo lectura: abrir una conversación puede marcarla como leída.
>
> Úsalo solo si confías en el agente y en las herramientas que le des. Si no
> puedes controlarlas, quédate con la exportación manual.

rebobinado espera un `.zip` o `.txt` exportado del chat. Ese paso también lo puede hacer
un agente de IA **si tiene herramientas de navegador** (la extensión de Copilot Browser
en GitHub Copilot, Playwright MCP o chrome-devtools MCP en Claude Code, o similares).

El prompt de abajo es agnóstico del harness: funciona con cualquier agente que sepa
navegar, hacer clic y leer la página. Cópialo y rellena el nombre del grupo.

## Antes de empezar: consentimiento y controles

- **Consentimiento explícito**: conecta tú el navegador y dale al agente la tarea de
  exportar solo después de leer el aviso de arriba. El prompt empieza pidiendo esa
  confirmación, pero la primera barrera la pones tú.
- **Herramientas mínimas**: si tu harness permite limitar las herramientas del agente
  (solo lectura, sin escritura, sin ejecución de comandos), restrínjelas al mínimo.
  Enviar mensajes o borrar cosas exige herramientas de escritura; no se las des.
- **Sin controles, no**: si no puedes limitar lo que el agente hace en la página,
  la exportación manual es la opción correcta.
- **Entorno dedicado si es viable**: un perfil o entorno de navegador separado ayuda
  a proteger el resto de tu actividad (historial, cookies, otras webs), pero **no**
  restringe por sí mismo el acceso a los demás chats de tu cuenta de WhatsApp: la
  sesión ve toda la cuenta.

## Prompt listo

```text
Exporta un chat de WhatsApp Web para pasárselo a rebobinado.

Chat: «NOMBRE DEL GRUPO»

Antes de nada, confírmame que quiero que uses mi sesión de WhatsApp Web y que
entiendes que puedes ver mis otros chats. Si no puedes confirmarlo, o si te
faltan herramientas de navegador, para aquí y pídeme una exportación manual
(README del repo, sección «Exporta el chat»).

Pasos:
1. Abre https://web.whatsapp.com con tus herramientas de navegador.
2. Comprueba que hay sesión iniciada (lista de chats visible). Si aparece un
   código QR, pídeme que lo escanee desde mi móvil y espera mi confirmación.
3. Busca en la lista de chats el grupo «NOMBRE DEL GRUPO» sin abrir ningún otro
   chat y confírmame que has encontrado exactamente ese grupo antes de abrirlo.
4. Ábrelo, abre el menú de opciones (⋮) de la barra superior de la conversación
   y pulsa «Exportar chat».
5. En el diálogo, elige «Todos los mensajes» y confírmame el grupo y el intervalo
   antes de pulsar «Exportar».
6. Localiza el fichero descargado (normalmente en la carpeta de Descargas, con un
   nombre tipo «NOMBRE DEL GRUPO.zip») y comunícame su ruta completa.

Restricciones: limítate a localizar el grupo y descargar el fichero. No envíes
mensajes, no borres nada, no abras otros chats y no leas ni me resumas el
contenido de los mensajes. Ten en cuenta que abrir el grupo puede marcarlo como
leído: no puedes garantizar que la operación sea de solo lectura.
```

## Notas por tipo de agente

- **GitHub Copilot (extensión Copilot Browser en Chrome)**: la extensión se habilita
  *por perfil* de Chrome; si tienes varios perfiles, instálala en el que tenga la sesión
  de WhatsApp Web. Cada operación sobre la página necesita tu aprobación en el
  navegador conectado.
- **Claude Code u otros con Playwright MCP**: usa un perfil persistente (`--user-data-dir`
  o el contexto por defecto con storage state) e inicia sesión en WhatsApp Web una sola
  vez; las siguientes sesiones ya entran sin QR. El perfil separado protege el resto de
  tu actividad del navegador, pero no limita lo que el agente puede ver de tu cuenta
  de WhatsApp.
- **chrome-devtools MCP**: necesita un Chrome arrancado con `--remote-debugging-port`
  (p. ej. `chrome.exe --remote-debugging-port=9222 --user-data-dir="<perfil>"`), con la
  sesión de WhatsApp Web iniciada en ese perfil. Igual que arriba: el perfil dedicado
  no restringe el acceso a los demás chats.
- **Interfaz de WhatsApp Web**: pasos verificados en diciembre de 2026; el diálogo de
  exportación incluye un selector de intervalo de fechas. Si cambia la interfaz, el
  prompt sigue siendo válido: describe la intención («exportar chat completo») y el
  agente debe adaptar los clics.

## Privacidad

La exportación se queda en tu ordenador: rebobinado nunca pasa el chat original al
modelo; calcula las estadísticas en local y solo envía **una muestra recortada, sin
teléfonos, correos ni enlaces**, para generar el humor. Lo que rebobinado no controla
es lo que el agente puede ver durante la navegación: por eso existe el aviso del
principio.
