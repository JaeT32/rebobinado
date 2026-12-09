# Exportar el chat desde WhatsApp Web (sin el móvil)

Si ya usas [WhatsApp Web](https://web.whatsapp.com) en el ordenador, puedes exportar el
grupo desde ahí sin pasar por el móvil. La exportación queda en la carpeta de descargas
del navegador y se le puede pasar a rebobinado tal cual.

## Pasos

1. Abre <https://web.whatsapp.com> e inicia sesión (código QR desde el móvil) si no lo
   estás ya.
2. En la lista de chats, haz clic en el grupo que quieras exportar.
3. Abre el menú de opciones **⋮** de la barra superior de la conversación y elige
   **Exportar chat**.
4. En el diálogo, elige el intervalo: **Todos los mensajes** (o uno personalizado) y
   pulsa **Exportar**.
5. El navegador descarga un `.zip` (normalmente en `Descargas`), con un nombre tipo
   `<Nombre del grupo>.zip`. Dentro van `chat.txt` y `chat.md`.

Después usa el `.zip` como entrada de rebobinado, por ejemplo:

```bash
./rebobinado "$HOME/Downloads/Nombre del grupo.zip"
```

## Notas

- Pasos verificados en diciembre de 2026. WhatsApp Web cambia la interfaz a menudo; si
  no ves **Exportar chat**, comprueba la
  [ayuda de WhatsApp](https://faq.whatsapp.com/whatsapp-web) o exporta desde el móvil.
- rebobinado solo lee el `chat.txt` de dentro del `.zip` (ignora `chat.md` y los
  adjuntos), así que el tamaño del `.zip` no afecta al resultado ni a lo que se le
  pasa al agente de IA. Si prefieres un `.zip` más pequeño, exporta desde el móvil
  con **Sin archivos multimedia** (ver el README).
- El chat se queda en tu ordenador: nunca sale de él salvo la muestra recortada, sin
  teléfonos, correos ni enlaces, que rebobinado pasa al agente para generar el humor.
- El parseo de este formato está cubierto por los tests con fixtures inventadas que
  reproducen la estructura del `.zip` (`tests/fixtures/web_es.txt` y `web_en.txt`).
