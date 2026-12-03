# Web personal de Anastasio Argüello · tacho.ulpgc.es

Web estática en español, inglés y chino. Plesk publica la raíz de este repositorio.

- **Datos editables:** `_fuente/datos/` (`sitio.yaml`, `publicaciones.yaml`, `divulgacion.yaml`, `congresos.yaml`, `formacion.yaml`, `textos_interfaz.yaml`).
- **Fotografías:** `_fuente/img/` (nombre-ANCHO.webp / .jpg).
- **Generar la web:** `python3 _fuente/build.py` (requiere PyYAML y Jinja2). Escribe las páginas en la raíz.

Contenido © Anastasio Argüello Henríquez.

Publicación: cada `push` a `main` avisa a Plesk (webhook) y se despliega automáticamente en `httpdocs` de tacho.ulpgc.es.
