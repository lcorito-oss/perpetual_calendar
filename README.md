# Órbita — Calendario perpetuo orbital

El año no es una cuadrícula: es una **órbita** alrededor de un sol, y **hoy es un planeta**
que viaja por ella. Al pasar el 31 de diciembre sigue el 1 de enero del año siguiente, y al
revés, sin fin.

Una sola página (`index.html`), sin dependencias externas ni CDNs: todo se calcula en el
dispositivo y funciona **100% offline** tras la primera visita.

## Cómo se lee

- **Órbita**: un punto por día (365 o 366), con los nombres de los meses. El planeta marca el
  día seleccionado.
- **Tres anillos concéntricos** dentro de la órbita: **día** (fuera, 1–31), **mes** (en medio) y
  **semana** (dentro, LUN–DOM). Giran juntos hasta dejar el valor actual en la **ventana verde**
  de arriba, que se lee de arriba abajo: día, mes y día de la semana. No existe una fecha
  imposible: el 30 de febrero no se puede poner, y los días que el mes no tiene se atenúan.
- **Luna del día** en el centro, con su fase y el % iluminado.
- **Tarjeta**: fecha completa, día del año, semana ISO, fase lunar, eventos del día y el
  **próximo evento** (luna llena o lluvia de meteoros) con los días que faltan.
- **Cometa bisiesto**: solo aparece en años bisiestos, junto al 29 de febrero. Tócalo para ver
  cuándo es el próximo 29 de febrero.
- **Lunas llenas con nombre** (Lobo, Nieve, Gusano, Rosa, Flores, Fresa, Ciervo, Esturión,
  Cosecha, Cazador, Castor, Fría) y **lluvias de meteoros** (Cuadrántidas, Líridas, Perseidas,
  Oriónidas, Leónidas, Gemínidas) marcadas en la órbita.

## Cómo se maneja

| Acción | Qué hace |
| --- | --- |
| Arrastrar el planeta o la órbita | Viaja por los días |
| Arrastrar un anillo | Cambia el día, el mes o la semana |
| Tocar un punto de la órbita | Salta a ese día |
| Tocar una etiqueta de un anillo | Salta a ese día, mes o día de la semana |
| Botones Día / Mes / Año (‹ ›) | Avanza o retrocede |
| **Hoy** | Vuelve a la fecha actual |
| **Ir a una fecha** | Elige cualquier fecha entre 1583 y 9999 |
| Teclado | ← → día · ↑ ↓ semana · Re Pág / Av Pág mes (con Mayús, año) · Inicio hoy |

Si dejas la app abierta y pasa la medianoche, **Hoy** se actualiza solo.

## Notas sobre el cálculo

- Fase lunar: luna nueva de referencia del 6 de enero de 2000, 18:14 UTC, mes sinódico de
  29,530588853 días.
- Fecha de la luna llena: elongación Sol-Luna con longitudes eclípticas de baja precisión
  (Meeus). Error de unos 10 minutos cerca del presente; fuera de 1900–2100 la tarjeta avisa de
  que es aproximado.
- Las lluvias de meteoros usan fechas fijas del pico (pueden variar un día de un año a otro).
- Los días se cuentan con aritmética en UTC, así que el horario de verano no corre la fecha un día.

## Cómo instalarla (PWA)

Es una PWA completa: `manifest.json` + `sw.js` (caché `orbita-v3`) con todos los archivos.

- **Android (Chrome)**: menú ⋮ → **Instalar app** (o **Añadir a pantalla de inicio**).
- **iOS (Safari)**: **Compartir** → **Añadir a pantalla de inicio**.

El service worker responde desde la caché y actualiza los archivos en segundo plano: al
publicar una versión nueva, se ve la siguiente vez que abras la app, sin borrar nada. Si cambias
la lista de archivos, sube también el número de `CACHE` en `sw.js`.

## Cómo publicarla en GitHub Pages

1. Crea el repositorio (por ejemplo `perpetual_calendar`) y sube todos los archivos de esta
   carpeta a la rama `main`.
2. En GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**, rama `main`,
   carpeta `/ (root)`.
3. Espera un minuto y abre `https://<tu-usuario>.github.io/perpetual_calendar/`.
