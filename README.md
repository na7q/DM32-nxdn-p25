# DM32 Web CPS & Flasher — Open25-DM32 (P25 / NXDN)

[![Regálame un radio en Throne](https://img.shields.io/badge/Throne-Reg%C3%A1lame%20un%20radio-ff69b4?style=for-the-badge)](https://throne.com/lyraarsgoetia) [![Apóyame en Ko-fi](https://img.shields.io/badge/Ko--fi-Ap%C3%B3yame-ff5e5b?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/lyraarsgoetia)

**¿Quieres firmware para tu radio?** Regálamelo desde mi lista de deseos y lo porto: **<https://throne.com/lyraarsgoetia>** · *Want firmware for your radio? Gift it from my wishlist and I'll port it.*

Flasher web y editor de codeplug (CPS) para la **Baofeng DM-32UV** con el firmware **Open25-DM32**, el derivado con
P25 y NXDN de RadioFoundry. Todo corre en el navegador: la radio, las copias de seguridad y tus archivos nunca salen de
tu computadora.

Sitio: <https://donttellmeimcute.github.io/dm32-web-cps-flasher/> (español; inglés en `/en/`).

Para elegir firmware y configurar la recepción digital automática, consulta la [tabla por radio, los ajustes y las pruebas de AUTO](firmware/AUTO.md).

- **Flasher** (`flash/`): copia de seguridad, instalación, actualización y restauración del firmware por el cable de
  programación.
- **Editor de codeplug** (`codeplug/`): canales FM, AM, DMR, P25, NXDN y P25 troncal, claves AES-256, zonas, contactos y base de datos de ID;
  lee y escribe la radio o guarda archivos (.bin, CSV, YAML de qdmr).

Con el firmware del proyecto y la radio encendida en modo normal, **Leer de la radio** también reconoce la
Baofeng DM-36 por cable de programación, y la Baofeng DM-1701 y los TYT MD-UV390 (5 W y Plus de 10 W) por USB.

Ambos tienen un modo de práctica sin radio: `flash/#sim=dm32-stock` (DM-32UV con firmware original), `flash/#sim=dm32`
(con RadioFoundry) y `codeplug/#sim`.

> **17/11/2026: cambio de base.** El firmware se compila ahora sobre RadioFoundry actual (DMR Tier III, AM, NXDN96,
> AES-256 en DMR, P25 y NXDN, tonos de permiso estilo Motorola). Las claves
> AES van en el llavero del codeplug: vuelve a cargarlas después de actualizar. Detalles en
> [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25#cambio-de-base-qu%C3%A9-se-pierde-y-qu%C3%A9-hacer).

> **Firmware experimental.** La voz P25 y NXDN se verificó en ambos sentidos con la base anterior; con la nueva base la
> imagen arranca en la radio, pero la voz y el cifrado aún no se han probado en el aire. Guarda siempre la copia de seguridad que ofrece el flasher. Úsala bajo tu propia
> responsabilidad, en frecuencias en las que tengas licencia.

## P25 al instalar o actualizar

En el DM-32UV y el DM-36, **P25 Phase 2** es el perfil experimental que ofrece el flasher por defecto cuando está disponible. También recibe P25 Fase 1. Para comparar **Instalar** y **Actualizar**, comprueba el perfil seleccionado y la versión completa al terminar. El sufijo `-p25p2` identifica la imagen con voz TDMA. **Full** conserva la repetición de llamadas DMR y, en el DM-36, M17. Puedes cambiar de perfil desde **Actualizar**.

La compensación de ecos para P25 Fase 1 se activa automáticamente en los perfiles con P25 de [DM32](https://github.com/donttellmeimcute/DM32-nxdn-p25/commit/3ee1a6abc2a8c3526ecbd24df56886e49f9ba23c), [DM36](https://github.com/donttellmeimcute/DM36-firmware/commit/fe11e45fd8cb6c6e35f140213afc1be0d8af3859) y [TYT MD-UV380/390](https://github.com/donttellmeimcute/MD-UV390-firmware/commit/4472443df28444a91b30a9f494b0af4e01582804) a partir de esas revisiones. No hace falta modificar el codeplug. Actúa sobre el audio del discriminador. La mejora se comprobó con ecos simulados y puede variar según el sitio simulcast.

El editor muestra **P25 ADP (ARC4-40)** si el firmware anuncia `P25_ADP`. En canales P25 troncales con esa clave solo se habilita recepción de Fase 1.

## Codeplugs grandes en el DM-32UV

El editor web puede repartir los ajustes RFKV entre dos sectores de 4 KiB. El segundo almacena únicamente etiquetas de modo por canal. Los sistemas y las claves permanecen en el sector principal. La capacidad útil combinada llega a 8,160 bytes, según el tamaño de los registros.

Antes de programar, guarda un respaldo completo. Usa el firmware y el editor con soporte de continuación y acceso completo por cable. Los archivos grandes se pueden guardar y abrir sin conexión. Un firmware que no indique compatibilidad no podrá recibirlos desde el editor. Para cambiar las etiquetas de canal de un archivo ampliado, usa el editor. Una vez ampliado, reduce el archivo a un sector antes de volver a una versión anterior.

El primer sector adicional está en `0xF000`. Para cambiar sus registros, el editor alterna con `0xD000` y se detiene si el espacio contiene datos ajenos. Comprueba el bloque nuevo antes de cambiar el enlace del sector principal `0xE000`. La recuperación ante desconexiones protege los ajustes RFKV. El resto del codeplug se programa por bloques independientes.

## Requisitos

- **Chrome o Edge en una computadora de escritorio** (Windows, macOS o Linux). El flasher y el editor usan
  **Web Serial**, que Firefox y Safari no tienen.
- El cable de programación de la DM-32UV. El flasher y el editor admiten el identificador USB del RT Systems USB-K4Y (`2100:9E5D`). Cierra el editor antes de abrir el mismo puerto en el flasher.
- El sitio debe servirse por `https://` o desde `localhost` (Web Serial no funciona en `file://`).

## Codeplug de la DM-36 por Bluetooth (experimental)

Con una compilación de DM36-firmware que incluya el controlador Bluetooth, enciende la radio normalmente y
selecciona **Settings → Connections → Host port → Bluetooth**. En el editor web, cambia **Conexión del radio** de
**USB / cable** a **DM36 Bluetooth (experimental)**, pulsa **Leer de la radio** y elige el dispositivo
**ET25SE_BLE** en el selector del navegador. Después puedes editar y escribir el codeplug con el mismo editor.
El navegador debe ofrecer Web Bluetooth y el sitio debe abrirse por HTTPS o localhost; si no está disponible,
el editor lo indica y puedes usar el cable. Mantén la radio cerca y la página abierta durante la transferencia.

La conexión es una elección temporal: tanto la radio como el editor arrancan con **Cable**. El servicio observado
no exige emparejamiento autenticado; otros dispositivos cercanos pueden conectarse mientras esté habilitado.
Al terminar, pulsa **Desconectar Bluetooth** y vuelve a **Host port → Cable** en la radio.

Esta opción transfiere datos de codeplug. La instalación y la recuperación del firmware siguen usando el cable;
no habilita audio de auriculares ni PTT por Bluetooth. Las pruebas automáticas cubren la transferencia y las
desconexiones con un dispositivo simulado. Falta verificar la conexión completa en una DM-36 física.

## Modo de actualización de la DM-32UV

1. Apaga la radio y conecta el cable de programación.
2. Mantén pulsados **PTT** y **SK1** mientras la enciendes.
3. El **LED verde** indica que está en modo de actualización; suelta las teclas.

El flasher indica en cada paso qué hacer; normalmente basta con apagar y encender la radio cuando lo pide (la página
carga su cargador por el boot ROM). El modo de actualización es la vía de respaldo del cargador de fábrica.

## Política del códec AMBE

Este repositorio **no contiene** el códec AMBE (propiedad de DVSI), ni `rfoundry_dm32.codec.bin`, ni ningún firmware
original de Baofeng (`DM32.01.01.0xx.bin`, `BFUV32…`). La imagen de `firmware/dm32/` es la compilación **sin códec**
(`tools/release.py` la rechaza si lleva el slot del códec). El códec llega a la radio como en RadioFoundry: el flasher lo
lee de la memoria de programa de tu radio durante la copia de seguridad, o lo extrae del archivo de firmware original que
tú elijas, y lo combina con la imagen **dentro del navegador**. Nunca se sube a ningún servidor.

El códec solo hace falta para la voz **DMR y NXDN** (AMBE+2). La voz **P25** usa el vocoder IMBE propio del firmware
(GPL), así que FM y P25 funcionan aunque instales sin códec; los textos del flasher lo dicen así.

**Obtener el archivo original:** el paso Códec ofrece «Descargar firmware original», que abre el
[ZIP oficial de Baofeng DM-32UV v1.01.048](https://baofeng.s3.amazonaws.com/Baofeng_DM-32UV_Firmware_v1.01.048.zip),
publicado en la [página de descargas del fabricante](https://www.baofengradio.com/pages/download).
Selecciona ese ZIP en el flasher; no hace falta instalar previamente el firmware de fábrica. El archivo interno
`DM32_L01_048_20250821.bin` ya está reconocido por su SHA-256. No alojamos el ZIP ni un códec independiente.
La [licencia pública de DVSI, sección 2.3](https://www.dvsinc.com/papers/DVSI%20End%20User%20Product%20Liceanse%20Agreement.pdf),
requiere permiso escrito para redistribuir su software. La descarga del fabricante no concede ese permiso;
siguen aplicándose las condiciones de licencia correspondientes.

Los nombres de archivos de Baofeng que aparecen en `data/flash-boards.json` y en los scripts son solo para reconocer
(por nombre y SHA-256) el archivo que elige el usuario; no hay bytes de esos archivos aquí.

## Migrar claves DMR AES-256 del CPS original

Abre el `.data` de Baofeng en el editor. Si coincide con el [formato de la #42](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/42), verás las claves AES-256 asociadas a canales cifrados. Busca el **Encryption ID** en **Digital Encrypt Systems** y escríbelo en cada fila que quieras migrar. Las filas en blanco quedan en solo recepción.

Usa **Escribir en la radio** por USB en la misma sesión para transferir las claves. Si la radio tiene una clave distinta con el mismo ID, el editor detiene la escritura. Los borradores, archivos exportados y adjuntos de diagnóstico omiten las claves.

## Doble escucha y estilo de la radio

Desde Inicio, pulsa `*` y luego **7** para activar **Dual Watch**. Pulsa **#** y luego **1** para alternar entre
A y B, o **#** y luego **3** para elegir otro canal B. En **Ajustes → Pantalla**, deja **Ocultar segundo canal** apagado
para ver ambos canales. Selecciona **RadioFoundry** en **Estilo visual** para usar esa apariencia con los modos
multimodo. Estos ajustes se cambian desde la radio.

## Cómo se instala la imagen

La versión `2026.11.15-dv-monitor` añade el **monitor digital en P25 y NXDN** como en DMR (SK1 corto: todos los
NAC/RAN y grupos del canal, `DMon` en pantalla; otra pulsación, Atrás o cambiar de canal lo quita), «cualquier RAN»
por canal en NXDN (OK sin escribir en la fila RAN), F7E/F7F como RX «cualquiera» en P25, y la escucha de
**repetidores DMR con RAS** con el monitor digital (la llamada sale como grupo desconocido, TG/ID 0). El editor
acepta `any` en RX RAN, y la conversión del codeplug original conserva los canales de banda aérea como solo RX.
Incluye lo de `2026.11.14-p25-nac` (NAC P25 escrito en la radio) y la corrección del siseo P25. Pasa las pruebas
automatizadas y compila sin avisos; queda pendiente probarla en una radio física.

`data/releases.json` lista las variantes Completa, Multimodo y DMR + FM de cada release. El flasher descarga
`firmware/dm32/<imagen>.bin` de la variante elegida y su manifiesto
`rfoundry-release/1` (`.json`) de este mismo sitio y comprueba tamaño, SHA-256, rangos y que no toque el códec antes de
escribir. La selección de funciones individuales genera un comando para compilar en el repositorio del firmware.
En **Usar mi propia compilación del firmware** se puede instalar el `rfoundry_dm32.bin` resultante con su manifiesto opcional.

El registro de instalaciones y el envío de informes y archivos al backend de RadioFoundry están desactivados.
"Informar de un problema" solo descarga el informe para adjuntarlo a un issue. Abacus cuenta las aperturas del
flasher y las agrupa por idioma de la página y país aproximado, sin cookies ni datos de la radio.
Country.is estima el país a partir de la IP de la conexión y el sitio solo usa el código de país para el recuento.

### Baofeng DM-1701 experimental

En **Instalar**, elige **Baofeng DM-1701** para instalar por USB DFU. El port incluye FM, DMR, P25,
NXDN, YSF, M17 y D-STAR, además de APRS, CW, Monitor Scan y seguimiento satelital. El DM-1701 carece
del hardware para AM aeronáutica y FM comercial. Quedan pendientes el arranque, el audio y RF en una radio física.
Consulta la [guía y el código fuente del port](firmware/dm1701/source/README.md).

### TYT MD-UV390 experimental

El selector de **Instalar** ofrece el **MD-UV390 (5 W)** y el **MD-UV390 Plus (10 W)**.
Cada tarjeta carga su propia imagen de `firmware/uv390/` y exige que el manifiesto declare su potencia.
Comprueba la etiqueta del equipo antes de instalar por USB DFU. Las pruebas en radio físico están pendientes.
Consulta el [código fuente y la guía de instalación del port](https://github.com/donttellmeimcute/MD-UV390-firmware#primera-instalación-de-prueba).

### Radtel RT-950 Pro experimental

En **Instalar → Radtel RT-950 Pro**, abre el
[instalador específico del RT-950 Pro](https://donttellmeimcute.github.io/RT-950-Pro-Web-Flasher/)
y elige **Select Digital Firmware (Experimental)**. La tarjeta está disponible en español e inglés.
El instalador comprueba el SHA-256 del archivo BTF antes de permitir su instalación.

Esta compilación deriva del firmware de Hertzz58 y se distribuye bajo
[GPL-3.0](https://github.com/Hertzz58/Radtel-RT950-Pro-Firmware/blob/6c4d419b71eba8e227d9c0de322a51bbb1b755fc/LICENSE).
El [código fuente correspondiente y las instrucciones de compilación](https://github.com/donttellmeimcute/RT-950-Pro-Web-Flasher/blob/main/firmware/README.md)
incluyen la revisión de origen y el parche de la compilación experimental.
La grabación y el funcionamiento de RF todavía requieren pruebas en un radio físico.

Con la compilación que anuncia **RT950_CPS**, el **Editor de codeplug** principal ya puede leer y escribir el
RT-950 Pro. Enciende el radio normalmente y deja **VFO & CH → Digital UART = Off**; el UART de diagnóstico
activado no permite una sesión CPS. Conecta el cable de programación, abre **Editor de codeplug**,
elige **USB / cable** y pulsa **Leer de la radio**. Edita **Radio**, **Canales**, **Contactos** y **Zonas**;
usa **Escribir en radio** y revisa la confirmación antes de transferir. Guarda un `.bin` para conservar también
los tres VFO y los campos propios del RT-950. No se necesita otro editor.

El adaptador admite 990 canales, 990 contactos, 10 zonas de 80 canales, identidades por modo, tres VFO y selección
de canal al encender. En un canal YSF, el formulario permite elegir **DN (V/D Mode 2)** o **VW**, y los DG-ID de
recepción y transmisión. La TX digital utiliza potencia BAJA calibrada y un límite de 60 segundos. M17, P25,
YSF DN/VW y D-STAR son simplex; DMR admite también frecuencias separadas de repetidor. Las opciones que el
firmware no implementa se rechazan antes de iniciar la escritura: cifrado, trunking, listas de grupos RX,
APRS, bases descargables de IDs y rutas D-STAR de repetidor.

La configuración nativa se guarda de forma atómica en dos bancos de flash interna y se verifica al releerla.
**La primera lectura muestra la configuración nativa inicial; no importa los canales del CPS de fábrica.**
La primera escritura activa la configuración creada aquí. La calibración, las fuentes y el codeplug de fábrica
en la SPI se conservan. El firmware anterior, sin `RT950_CPS`, debe actualizarse primero.

La instalación y recuperación del firmware continúan usando el protocolo BTF en el instalador dedicado,
que necesita conexión a Internet. El editor usa su propio protocolo de configuración versionado, no las
direcciones de flash de RadioFoundry. Consulta [compatibilidad y protocolo del CPS RT-950](docs/rt950-cps.md).

## Cambiar la imagen cuando haya una compilación nueva

La acción `Sync firmware` revisa cada 15 minutos la release de DM32-nxdn-p25. Comprueba los SHA-256 del
firmware y del ZIP del CPS, coteja la versión y la imagen declaradas por el editor y prueba el codeplug
antes de publicar ambos en el mismo commit. También regenera el editor descargable y la caché de la PWA.
Si el firmware ya está instalado, el digest de `data/cps-release.json` permite detectar un CPS pendiente.
Las páginas de edición cargan los módulos de la release desde `static/cps/<sha256>/js/`.
La capa Bluetooth se aplica después de verificar el ZIP: `digest` conserva el SHA-256 de ese archivo y
`editor_digest` identifica los módulos resultantes, incluida la adaptación local.

Puedes lanzar la sincronización en Actions › Sync firmware. Para solicitarla desde el repositorio del firmware,
configura allí `FLASHER_TOKEN` con permiso de Actions sobre el repositorio del sitio.

A mano:

1. En el árbol del firmware, empaqueta la imagen sin códec con la herramienta de RadioFoundry (mismas variables
   `CONFIG_*` que la compilación, para que la lista de funciones sea la real):

   ```sh
   MAKEFLAGS="CONFIG_P25=y CONFIG_NXDN=y ..." python3 tools/release.py --board dm32 \
       --version <versión> --bin build/<dir>/rfoundry_dm32.bin --git <commit> --out dist
   ```

2. En este repositorio:

   ```sh
   python tools/set_firmware.py ruta/a/dist/rfoundry-dm32-*.json
   ```

   Copia la imagen y su manifiesto a `firmware/dm32/` (borra los anteriores), reescribe `data/releases.json` y
   `firmware/dm32/SHA256SUMS`, y se niega si el manifiesto no es de la DM-32, si dice incluir el códec o si la imagen no
   coincide.
3. Publica también el código fuente correspondiente en <https://github.com/donttellmeimcute/DM32-nxdn-p25> (GPL).

## Aspecto del sitio

El aspecto propio («console rail»: un rail lateral oscuro con el retrato de Lyra como marca, rosa intenso con cian
de señal y un dorado tomado de los ojos del retrato, esquinas cuadradas, mono para etiquetas y lecturas, y la
portada como una rejilla bento en vez de una banda hero) vive en `static/css/tokens.css` (paleta, tipografía, radios;
modo claro y oscuro) y en el bloque final de `static/css/site.css`. El shell (`generator/templates/base.html`) ya no
es una cabecera superior: es un rail fijo a la izquierda con el avatar, la navegación numerada (Inicio, Flasher,
Editor), el cambio de idioma y de tema y los botones de Ko-fi y Throne al pie; en móvil el rail se vuelve una barra
superior compacta con el menú desplegable de siempre (`#site-nav` con `.open`). La identidad es la de Lyra, no la
de RadioFoundry: su retrato (`static/img/lyra.png`) es un mosaico de la portada —con barra superior «XE1ARS · Lyra»
y la lectura del firmware (`#fw-version`)—, el avatar de la marca y el favicon (`static/img/favicon-lyra.png`,
nombres propios para que una regeneración no los pise con los iconos de RadioFoundry). La portada
(`generator/templates/home.html`) es un masthead con el nombre gigante y, debajo, un bento: retrato, modos
(DMR/NXDN/P25/FM), los tres pasos como un riel con regla, los dos paneles grandes de acción (Flasher y Editor), el
modo de actualización, la nota del códec y los créditos como pie de página. Las páginas internas llevan el
titular en dos columnas (título a la izquierda, texto a la derecha, chips a todo lo ancho) y el flasher y el editor
solo se reestilan con CSS (paneles con borde grueso rosa, stepper con el paso actual en rosa y los hechos en
dorado, botones cuadrados, pestañas del editor como control segmentado). No cambia la lógica del flasher ni del
editor: solo se reestilan las clases que su DOM ya usa, y las páginas conservan sus ids (`#flasher`, `#editor`,
`#beta-notice`, `#fw-version`, `#site-nav`). Solo usa fuentes del sistema: el sitio sigue sin cargar nada de otros
servidores. Los créditos de RadioFoundry y las cabeceras SPDX de cada archivo se conservan. Al cambiar el CSS, sube
el `?v=` de `tokens.css`/`site.css` en las páginas para que GitHub Pages no sirva la versión anterior en caché.
`generator/build_dm32.py` inyecta además en cada regeneración la fila de chips bajo el titular de Flasher y Editor
(`page.meta_*` en `generator/i18n/`) y el «404» grande de la página de error; el resto del aspecto de esas páginas es
CSS puro.

## Probar en local

Desde la carpeta **que contiene** este repositorio (para reproducir la subruta de GitHub Pages):

```sh
python -m http.server 8000
```

y abre <http://localhost:8000/dm32-web-cps-flasher/>.

## Publicación (GitHub Pages)

Settings → Pages → Build and deployment → Source: **Deploy from a branch**, Branch: **main**, carpeta **/ (root)**.
El archivo `.nojekyll` hace que Pages sirva los archivos tal cual. Todas las rutas son relativas.

## Apoya el proyecto

¿Quieres soporte para otro radio? Si me regalas uno desde mi lista de deseos, puedo hacer firmware para él:
**<https://throne.com/lyraarsgoetia>**

También puedes apoyar el desarrollo del firmware y del flasher en Ko-fi: **<https://ko-fi.com/lyraarsgoetia>**

## Créditos y licencias

- **RadioFoundry** — flasher web, editor de codeplug y generador del sitio originales. MIT, © 2026 The RadioFoundry
  Authors. <https://github.com/radiofoundry/radiofoundry>
- **Open25-DM32** por tylerwatt12 — base del firmware (GPL-3.0). <https://github.com/tylerwatt12/Open25-DM32>
- **Derivado P25/NXDN** por lyra XE1POC — firmware y esta adaptación del sitio.
  <https://github.com/donttellmeimcute/DM32-nxdn-p25>
- Gracias a **W5ADH** por su ayuda con el nuevo estilo del flasher.

El código del sitio es MIT (`LICENSE`); cada archivo conserva su cabecera SPDX. La imagen del firmware es
GPL-3.0-or-later (obra combinada; partes MIT, ISC, BSD-2-Clause, OFL-1.1): textos en `firmware/LICENSES/`. Ver `NOTICE`.

---

## English

To show A/B channels, press `*` then **7** from Home to enable **Dual Watch**. Press **#** then **1** to switch
between A and B, or **#** then **3** to pick a different B channel. Under **Settings → Display**, set
**Hide second watch pane** to **Off** and, for the upstream look, set **Visual style** to **RadioFoundry**.
The visual style leaves all installed modes available. Change these settings on the radio.

Web flasher and codeplug editor (CPS) for the **Baofeng DM-32UV** running **Open25-DM32**, the P25/NXDN derivative of
RadioFoundry. Static site, everything runs in the browser; Spanish at the root, English under `/en/`.

- **Browser:** Chrome or Edge on a desktop computer (Web Serial), over `https://` or `localhost`.
- **Read radio:** with this project's firmware running, the editor can read the Baofeng DM-36 over a programming cable
  and the Baofeng DM-1701 and TYT MD-UV390 (5 W and 10 W Plus) over USB.
- **RT-950 Pro (experimental):** with the `RT950_CPS` firmware, leave **VFO & CH → Digital UART = Off** (diagnostic UART mode cannot serve a CPS session), then use the main **Codeplug Editor → USB / cable → Read from Radio**. Edit Radio, Channels, Contacts and Zones, then **Write to Radio**. YSF channels offer DN and VW. The first native configuration is independent of the factory codeplug; factory channels are not imported. Firmware installation/recovery still uses the separate RT-950 BTF installer. See [RT-950 CPS details](docs/rt950-cps.md).
- **DM36 Bluetooth (experimental):** with a Bluetooth-enabled DM36 firmware build, select **Settings → Connections →
  Host port → Bluetooth** on the radio. In the web editor choose **DM36 Bluetooth (experimental)** under **Radio connection**,
  click **Read from Radio**, then select **ET25SE_BLE**. This needs a browser with Web Bluetooth over HTTPS or localhost.
  Keep the radio nearby and the page open. Nearby devices can connect while this host port is enabled; select **Cable**
  on the radio when finished. Both radio and editor default to cable. Bluetooth supports codeplug data; firmware
  installation/recovery require the cable, and headset audio/PTT are not implemented. Automated mock-device tests pass;
  verification with a physical DM-36 is pending.
- **Update mode:** radio off, hold PTT + SK1 while switching it on, green LED. The flasher usually only asks you to
  switch the radio off and on.
- **AMBE policy:** no AMBE codec, no `rfoundry_dm32.codec.bin` and no Baofeng stock firmware in this repository. The
  hosted image has no codec; the flasher takes the codec from the radio's own flash or from a stock file the user picks
  and merges it in the browser only.
- **Experimental firmware:** P25 and NXDN voice work both ways on the radio; APRS and some features are untested on air.
- **Codec:** only DMR and NXDN voice need the AMBE codec; P25 voice runs on the firmware's own IMBE vocoder, so FM and
  P25 work on an install without the codec.
- **New firmware:** package it with `tools/release.py` in the firmware tree, then `python tools/set_firmware.py
  <manifest.json>` here (updates `firmware/dm32/` and `data/releases.json`).
- **Privacy:** flash logs and uploads to the RadioFoundry backend are disabled. Abacus counts visits by page
  language and approximate country without cookies or radio data. Country.is estimates the country from the
  connection's IP address. The site only uses the returned country code for counting.
- **Look:** `static/css/tokens.css` and the last block of `static/css/site.css` (system fonts only, RadioFoundry credits kept);
  every page starts with a Ko-fi and Throne support bar, in the page flow (it never covers the content).
- **Credits:** RadioFoundry Authors (MIT, original flasher/editor), Open25-DM32 by tylerwatt12 (GPL-3.0 firmware base),
  P25/NXDN derivative by lyra XE1POC. Site code MIT (`LICENSE`), firmware GPL-3.0-or-later (`firmware/LICENSES/`).
  Thanks to **W5ADH** for helping with the flasher’s new look.
- **Support:** want firmware for another radio? Gift one from my wishlist: <https://throne.com/lyraarsgoetia>.
  Support development on Ko-fi: <https://ko-fi.com/lyraarsgoetia> (also in every page's footer).

## Editor de escritorio (Windows y Linux)

`electron/` empaqueta el HTML offline único del editor como aplicación nativa, con Web Serial habilitado (lee y
escribe la radio por el cable, cosa que el HTML suelto no puede). Los instaladores los construye
`.github/workflows/desktop.yml` — instalador NSIS y .zip portable para Windows, AppImage y .deb para Linux — y
están en [releases](https://github.com/donttellmeimcute/dm32-web-cps-flasher/releases) (tag `editor-v*`).

```sh
cd electron && npm install && npx electron-builder --win   # o --linux
```
