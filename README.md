# Órbita — Calendario perpetuo orbital

El año no es una cuadrícula: es una **órbita** alrededor de un sol, y **hoy es un planeta**
que viaja por ella. Arrastra el planeta y viaja en el tiempo sin fin: al pasar el
31 de diciembre sigue el 1 de enero del año siguiente, y al revés.

Una sola página (`index.html`), sin dependencias externas ni CDNs: todo se calcula
en el dispositivo y funciona **100% offline** tras la primera visita.

## Características

- **Órbita perpetua**: 365 puntos (366 en bisiesto), uno por día, agrupados en 12 tramos
  con los nombres de los meses. El año mostrado es el del día seleccionado.
- **Planetita de Hoy**: marca el día seleccionado sobre la órbita. Arrastrarlo (o tocar
  un punto de la órbita) cambia el día; los botones ‹ › avanzan o retroceden un día y
  **Hoy** vuelve a la fecha actual. También sirven las flechas ← → del teclado.
- **Tres anillos engranados**: días (1–31), meses (ENE–DIC) y días de la semana
  (LUN–DOM) giran juntos como engranajes y siempre quedan alineados con la fecha
  correcta. No existe una fecha imposible: el 30 de febrero no se puede poner.
- **Fase lunar**: el sol del centro muestra la Luna del día seleccionado, con su fase
  en español (Nueva, Creciente, Cuarto creciente, Gibosa creciente, Llena, Gibosa
  menguante, Cuarto menguante, Menguante) y el % iluminado. Cálculo astronómico
  estándar (luna nueva de referencia: 6 de enero de 2000, 18:14 UTC; mes sinódico
  29,530588853 días).
- **Cometa bisiesto**: un cometa con cola que solo aparece en años bisiestos, junto al
  29 de febrero. Al tocarlo dice cuándo es el próximo 29 de febrero.
- **Lunas llenas con nombre**: la luna llena de cada mes marcada en la órbita con su
  nombre tradicional: Lobo (ene), Nieve (feb), Gusano (mar), Rosa (abr), Flores (may),
  Fresa (jun), Ciervo (jul), Esturión (ago), Cosecha (sep), Cazador (oct), Castor (nov),
  Fría (dic). La fecha se calcula con la elongación Sol-Luna (longitudes eclípticas de
  Meeus, error ~10 min), así la Luna Fría cae el 23 de diciembre de 2026, no el 24.
- **Lluvias de meteoros**: Cuadrántidas (3 ene), Líridas (22 abr), Perseidas (12 ago),
  Oriónidas (21 oct), Leónidas (17 nov) y Gemínidas (14 dic), marcadas en la órbita.
- **Tarjeta inferior**: fecha completa, fase lunar e iluminación, y avisos cuando el día
  es luna llena con nombre, lluvia de meteoros o 29 de febrero.

## Cómo usarla

Abre `index.html` en el navegador (también vale con doble clic, sin servidor).
Arrastra el planeta por la órbita para moverte por el año; toca un punto para saltar
a ese día.

## Cómo instalarla (PWA)

Es una PWA completa: `manifest.json` + `sw.js` (caché `orbita-v1`) con todos los
archivos, incluidos los iconos.

- **Android (Chrome)**: abre la página, menú ⋮ → **Instalar app** (o **Añadir a
  pantalla de inicio**). Queda como app independiente, a pantalla completa y offline.
- **iOS (Safari)**: abre la página, **Compartir** → **Añadir a pantalla de inicio**.
  Queda con el icono de Órbita y abre a pantalla completa.

Tras la primera visita con conexión, la app funciona sin internet.

## Cómo publicarla en GitHub Pages

1. Crea el repositorio (por ejemplo `perpetual_calendar`) y sube todos los archivos
   de esta carpeta a la rama `main`.
2. En GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**,
   rama `main`, carpeta `/ (root)`.
3. Espera un minuto y abre `https://<tu-usuario>.github.io/perpetual_calendar/`.

Para ver una nueva versión tras actualizar archivos, cierra la pestaña y vuelve a
abrirla (la caché del service worker guarda la versión anterior).
