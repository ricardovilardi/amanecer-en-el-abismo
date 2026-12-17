# Amanecer en el abismo: prototipo de rediseño

Prototipo navegable del rediseño de amanecerenelabismo.com, basado en los diseños de Figma (escritorio y móvil).

- `index.html`: la página (navegación por `#hash`, sin dependencias de build).
- `content.json`: los 71 relatos, la bio y la sentencia, generados desde la exportación del sitio actual con `tools/build-content.py`.
- `art/`: ilustraciones y elementos del diseño de Figma.
- `img/`: imágenes de los relatos.

Para verlo en local hace falta un servidor (por el `fetch` de `content.json`):

```
python3 -m http.server
```

El formulario de contacto es de muestra y no envía mensajes.
