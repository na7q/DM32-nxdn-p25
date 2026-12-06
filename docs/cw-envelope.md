<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 lyra XE1POC -->

# Morse en el DM-32UV

`CONFIG_CW` habilita la recepción de Morse por audio FM y por envolvente RF, la práctica local y el envío explícito de tonos sobre FM. Los perfiles estándar incluyen la herramienta; `--without cw` permite omitirla. No añade modos a los registros de canal del codeplug. La recepción, el audio y la transmisión de esta revisión requieren comprobación en el radio físico. Consulta también las [notas de recepción y escaneo](monitor-scan-cw.md).

## Recepción

1. Selecciona un canal o VFO FM de 12.5 kHz (Narrow) o 25 kHz (Wide) y abre **Tools → Morse** (**Herramientas → Morse**).
2. En **RX source** (**Entrada RX**), deja **FM audio** (**Audio FM**), la opción predeterminada, para recibir tonos Morse de otra radio FM o la identificación de un repetidor. El detector acepta tonos entre **400 y 1000 Hz** sobre una portadora FM continua.
3. Ajusta **Speed** (**Velocidad**) a la velocidad del transmisor, entre **5 y 40 WPM**. La velocidad no se detecta automáticamente: si la otra estación envía a 20 WPM, configura 20 WPM. Una velocidad incorrecta puede producir texto incompleto o ningún texto.
4. Activa **Decode Morse** (**Decodificar Morse**) antes del inicio del mensaje y lee **Decoded text** (**Texto recibido**).

La entrada **FM audio** usa audio recibido del FD6818 a través del HR_C7000, a 8 kHz y 16 bits; no escucha el micrófono. Los tiempos se obtienen de las muestras de audio para conservar puntos y rayas aunque lleguen varios bloques juntos. Mientras está activa, la herramienta reserva esa entrada de audio y suspende los lectores APRS/MDC que la comparten. Al detenerla, libera la entrada y permite reanudar los servicios normales. **Sidetone** (**Tono local**) ajusta la práctica y el envío, no la frecuencia de recepción del detector.

Selecciona **RF envelope** (**Envolvente RF**) únicamente para una señal cuya portadora se encienda y apague con los puntos y rayas. Esta opción conserva la lectura RSSI cada 10 ms, con umbral de −105 dBm y 6 dB de histéresis. Puede reconocer una portadora pulsada A1A, pero también otras señales pulsadas con tiempos compatibles. **RF envelope** no decodifica los tonos sobre una portadora FM continua: usa **FM audio** para ese caso. La selección de fuente es explícita, sin cambiar de interpretación automáticamente.

Al confirmar un cambio de **RX source** durante una lectura, comienza una lectura nueva y se borra el texto anterior. **Back** (**Atrás**) cancela el cambio que todavía estés editando. Detener la lectura conserva el texto hasta el siguiente inicio. Salir de Morse libera la captura y permite el ahorro de batería habitual. La primera pulsación PTT durante la lectura o práctica la detiene sin transmitir. Una entrada de audio no disponible rechaza la recepción de audio; no cambia silenciosamente a envolvente RF.

Frequency Scan conserva su clasificador de envolvente RSSI: busca al menos dos caracteres consecutivos y cuatro marcas válidas dentro de la ventana de verificación. Esa coincidencia identifica una **envolvente compatible con Morse**. No identifica al emisor ni demuestra por sí sola que sea A1A. La decodificación de audio FM descrita aquí se usa en la herramienta Morse.

## Práctica local

Puedes escuchar CQ, el nombre o indicativo configurado en el radio, 73 y texto compatible usando el altavoz. Ajusta **Sidetone** entre 400 y 1000 Hz. Al armar **Practice key** (**Tecla de práctica**), el botón Monitor controla el tono y una pulsación continua queda limitada a dos segundos. Reproducir o armar la práctica detiene la captura Morse para que cada función tenga su propia entrada de audio. Estos controles usan el generador PCM local. Al cerrar la práctica, PTT, VOX y APRS esperan al vaciado de los búferes del altavoz.

## Envío de Morse por RF (FM/F2A experimental)

Con el radio inactivo en un canal o VFO FM de 12.5 o 25 kHz que permita TX, abre Herramientas → Morse, detén la decodificación o práctica y ajusta **Speed** y **Sidetone**. Selecciona **Send CQ (FM)**, **Send callsign (FM)**, **Send 73 (FM)** o **Send message (FM)**, si el editor está disponible. **Play** y **Practice key** siguen siendo locales. PTT o salir de la herramienta cancelan el envío. Se emplean la frecuencia TX, anchura y potencia del canal, sin CTCSS/DCS. El generador HRC7000 mantiene una portadora FM y conmuta el tono sin devolver el micrófono en los huecos. Se respetan las comprobaciones TX normales y el TOT, con un límite independiente de 120 segundos.

Este envío es FM/F2A. Para recibirlo con esta herramienta, elige **FM audio**, ajusta la misma velocidad y usa un tono de 400 a 1000 Hz en el transmisor. La opción **RF envelope** se reserva para portadoras pulsadas. Antes de irradiar, comprueba frecuencia, desviación, temporización, cancelación y retorno a RX en carga de 50 Ω y atenuador.

## Lo que se conoce del hardware

La ruta de recepción entrega audio FM ya demodulado del FD6818 al HR_C7000. El decodificador reutiliza la captura de audio que sirve a APRS/MDC; mantiene la ruta de RF activa mientras la herramienta escucha, también con el altavoz silenciado o durante un pitido local de tecla. `PHASE_OUT` expone extremos de fase del camino AF y no un flujo I/Q coherente. Esta recepción de tonos no añade un BFO ni un demodulador SSB, y no establece filtros de RF más estrechos que los de FM utilizados aquí.

El ID de SFR/hotspot también transmite un tono Morse sobre una portadora FM. Para añadir transmisión A1A se requiere verificar una ruta de portadora sin modulación, conmutación y rampas del PA, tiempo de asentamiento del PLL y espectro en los bordes de las marcas. El envío FM y la práctica local no activan esa ruta A1A.

- [RadioFoundry · hardware del DM-32UV](https://radiofoundry.org/docs/spec/hardware-dm32)
- [RadioFoundry · repetidor SFR y su identificación](https://radiofoundry.org/docs/spec/sfr)

## Validación de software y pendiente en placa

Después de preparar el árbol de RadioFoundry, ejecuta desde ese árbol:

```sh
make -C tests/host cwAudioTest radioCoreTestCw radioCoreTestMonitorCw uiSignalToolsTest
./tests/host/cwAudioTest
./tests/host/radioCoreTestCw
./tests/host/radioCoreTestMonitorCw
./tests/host/uiSignalToolsTest
```

Las pruebas usan tonos PCM sintéticos y envolventes RSSI simuladas. Comprueban la lectura de tonos sobre una portadora FM constante, velocidades y frecuencias de tono, ruido y silencios, el procesamiento por bloques y la interrupción de continuidad. También ejercitan la selección de fuente, la propiedad de la captura de audio, cancelación y ausencia de transmisión durante la lectura, además de la práctica y el envío FM simulado.

No se han realizado pruebas de esta corrección en un DM-32UV físico. Quedan por medir sensibilidad, niveles de audio, selectividad, temporización y funcionamiento con señales reales. La validación host y la compilación no sustituyen esas mediciones.
