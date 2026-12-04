# Perpetuo — calendario perpetuo de engranajes

Una máquina de madera y latón, al estilo de los mecanismos de Da Vinci: **engranajes que giran y
engranan entre sí** para mostrar la fecha. Una sola página (`index.html`), sin dependencias externas ni
CDNs: todo se calcula en el dispositivo y funciona **100 % sin conexión** tras la primera visita.

## Cómo se lee

- **Aro grande de arriba: el día del mes** (1–31). El número que queda dentro del marco de latón es el día.
- **Esfera izquierda: el mes. Esfera derecha: el día de la semana.** Cada una se lee en su marco de latón.
- **Placa de latón: el año.**
- **Luna** dentro del aro, con la fase del día.
- **Tarjeta de papel**: fecha completa, día del año, semana ISO, fase lunar, eventos del día y los
  próximos (luna llena con su nombre, lluvia de meteoros y el próximo 29 de febrero).

No existe una fecha imposible: el 31 de febrero no se puede poner.

## Cómo se maneja

| Acción | Qué hace |
| --- | --- |
| Arrastrar el aro o una esfera, girándola | Cambia el día, el mes o la semana (sentido horario = siguiente) |
| Tocar un número del aro o de una esfera | Ese valor pasa a la ventana de lectura |
| Tocar la placa (mitad de abajo / de arriba) o arrastrarla | Año siguiente / anterior |
| Botones Día · Mes · Año (‹ ›) | Avanzar o retroceder |
| **Hoy** | Vuelve a la fecha actual |
| **Elegir fecha** | Cualquier fecha entre 1583 y 9999 |
| Teclado | ← → día · ↑ ↓ semana · Re Pág / Av Pág mes (con Mayús, año) · Inicio hoy |

Un **piñón de enlace** conecta las ruedas del día y la semana, sin tapar los números. Se quitaron los piñones que estaban entre día y mes y entre mes y semana.

Si dejas la app abierta y pasa la medianoche, **Hoy** se actualiza solo.

## Cómo funciona el mecanismo

Los tres engranajes grandes (día, mes y semana) giran con la fecha; sus dientes están sobre las
posiciones de los números, y el engranaje se detiene siempre con el valor actual bajo el marco. Los
engranajes pequeños de las esquinas engranan con ellos, y su ángulo sale de la fórmula de engrane:

    θ_hijo = −(Tp / Th) · θ_padre + (1 + Tp / Th) · φ + 180° − 180° / Th

(`T`: número de dientes; `φ`: dirección del padre al hijo). Con ella, un diente del padre cae siempre
en un hueco del hijo, en cualquier fecha y durante todo el giro. Los giros se acumulan por el camino
más corto, así que al pasar del 31 al 1 el aro avanza un paso en lugar de rebobinar.

El piñón de enlace ocupa el espacio entre las ruedas de día y semana. La fecha seleccionada sigue siendo la referencia para que el cambio de mes ocurra en el día correcto y febrero respete los años bisiestos.

## Sobre las imágenes (madera real, no vectores)

El tablero, los engranajes y las piezas de latón son **imágenes WebP/JPG renderizadas** con texturas de
madera, dientes, ventanas entre radios, bordes biselados y números grabados; la página las hace girar.
La luz (arriba a la izquierda) y las sombras las pone la página, para que no giren con los engranajes.

Las texturas se generan con los scripts de `herramientas/` (veta, anillos de crecimiento, fibras,
poros): son **madera renderizada, no fotografías**. Si prefieres fotografías de madera reales, cambia
`textures/*.jpg` y vuelve a generar los engranajes con
`python herramientas/generar_engranajes.py` (necesita Python con `numpy`, `scipy` y `Pillow`).

## Notas sobre el cálculo

- **Fase lunar**: luna nueva de referencia del 6 de enero de 2000, 18:14 UTC, mes sinódico de
  29,530588853 días. El dibujo de la sombra se verificó contra el porcentaje iluminado en 10 fases.
- **Fecha de la luna llena**: elongación Sol-Luna con longitudes eclípticas de baja precisión (Meeus).
  Error de unos 10 minutos cerca del presente; fuera de 1900–2100 la tarjeta avisa de que es aproximado.
- Las lluvias de meteoros usan la fecha fija del pico (puede variar un día de un año a otro).
- Los días se cuentan con aritmética en UTC, así que el horario de verano no corre la fecha un día.

## Instalar como app (PWA)

`manifest.json` + `sw.js` (caché `perpetuo-v1`, estrategia *stale-while-revalidate*): responde desde
la caché y actualiza en segundo plano. Si agregas o quitas archivos, súbelos a la lista de `sw.js` y
cambia el número de `CACHE`.

- **Android (Chrome)**: menú ⋮ → **Instalar app**.
- **iOS (Safari)**: **Compartir** → **Añadir a pantalla de inicio**.

## Publicar en GitHub Pages

1. Sube todos los archivos de esta carpeta a la rama `main` de tu repositorio.
2. **Settings → Pages → Deploy from a branch**, rama `main`, carpeta `/ (root)`.
3. Abre `https://<tu-usuario>.github.io/<repositorio>/`.

## Créditos

Tipografía **Cardo** (SIL Open Font License, en `fonts/OFL.txt`). Fotografía de la Luna: `moon-surface.png`.
