<!-- Gracias por el PR. Un cambio por PR, y nada de datos reales de ningún chat. -->

## Qué cambia

<!-- Qué y por qué, en pocas líneas. Si cierra una issue: «Cierra #N».
     Si depende de otro PR, dilo: «Depende de #N». -->

## Cómo lo he probado

<!-- Comandos que has ejecutado, sistema y versión de Python. Si es un agente nuevo:
     versión de la CLI, comando exacto y resultado del protocolo de prueba (CONTRIBUTING.md). -->

## Checklist

- [ ] `sh tests/run.sh` (o `python3 -m unittest discover -s tests`) pasa
- [ ] He añadido o actualizado tests si toco el parser, los contactos, las estadísticas, la muestra o el render
- [ ] Sin datos reales: fixtures y ejemplos inventados, ningún nombre, mensaje o teléfono de un chat de verdad
- [ ] Si cambia el resultado (parser, contactos, estadísticas, muestra, render, CSS o JS): he regenerado `docs/index.html` con `sh examples/regenerar-demo.sh`
- [ ] Si cambio el README o la guía de contribución: he actualizado la versión en español y en inglés
