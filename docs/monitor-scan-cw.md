# Frequency Scan y Morse en el DM-32UV

## Qué permite la placa

En las dos configuraciones RF del DM-32UV, la ruta de barrido usa la
sintonía del FD6818 y lee RSSI del registro 0x67 después de cada cambio.
En FM comercial cambia al estado y al audio del receptor de radiodifusión.
**All RX bands** incluye la tabla RX activa completa, de **16 a 1120 MHz**
con **RX past bands** activado. La extensión superior a 740 MHz continúa
sin mediciones de sensibilidad o enganche. El escaneo VFO también usa
todas las bandas RX y no requiere habilitar Monitor Scan.
No se ha identificado un contador de frecuencia de banda ancha en esa ruta.
Los intervalos quedan sujetos al enganche del PLL, la cuadrícula elegida y
el tiempo necesario para recibir tramas válidas de cada modo. Un pico de
RSSI identifica una señal candidata. El modo y sus metadatos requieren
evidencia del receptor en esa frecuencia.

El FD6818 entrega audio demodulado al altavoz por la ruta FM o al HR_C7000
por la ruta digital. La lectura `PHASE_OUT` del HR_C7000 informa extremos
de fase de la vía AF. El código de la placa carece de una salida de I/Q
coherente o de un BFO comprobado para recuperar el batido de una portadora
CW. Los valores conocidos de unos registros del FD6818 coinciden con
el BK4819. El resto, incluido su posible modo SSB, requiere evidencia
independiente.

La herramienta Morse usa **RX source → FM audio** (**Entrada RX → Audio FM**)
por defecto para reconocer tonos de **400 a 1000 Hz** sobre una portadora
FM continua. Reutiliza la captura de audio demodulado a 8 kHz y mide los
intervalos con el reloj de las muestras. **Speed** (**Velocidad**) debe coincidir
con el transmisor, entre **5 y 40 WPM**; no se detecta automáticamente.
**RF envelope** (**Envolvente RF**) conserva la detección de marcas y espacios
a partir de transiciones RSSI cuando se pulsa la portadora misma. La fuente
se elige explícitamente. Frequency Scan conserva su clasificador de envolvente;
para leer los tonos FM, abre la herramienta Morse en la frecuencia seleccionada.

La recepción por envolvente tiene dificultades con interferencia,
desvanecimiento y estaciones simultáneas dentro del filtro de FM. El detector
de audio tampoco añade SSB, BFO ni un filtro de RF CW. La preescucha y la
práctica usan el altavoz. El envío de Morse y el ID de SFR emplean tonos
modulados en FM. El código de SFR no establece una ruta de transmisión A1A.
El control del PLL y del PA para A1A requiere verificar una portadora sin
modulación y medir la forma de sus flancos y emisiones adyacentes en una
carga de 50 Ω. La sensibilidad y el funcionamiento de esta corrección con
señales reales siguen pendientes de pruebas físicas.

- [Hardware DM-32UV de RadioFoundry](https://radiofoundry.org/docs/spec/hardware-dm32)
- [HR_C7000, referencia del módem fijada en la compilación](https://github.com/RadioFoundry/RadioFoundry/blob/e89121e97a314f0ddd0475f848713ba10710d7db/docs/spec/modem-hrc7000.md)
- [Identificación Morse de SFR](https://radiofoundry.org/docs/spec/sfr)

## Instalación y compilación

Los perfiles estándar **Full**, **Multimode** y **DMR + FM** incluyen
**Frequency Scan** (antes **Monitor Scan**) y **Morse**. Las combinaciones
publicadas de modos digitales también los incluyen. **Custom Modes**
permite omitir cualquiera de los dos; las variantes antiguas con el sufijo
de una sola herramienta conservan esa selección explícita.

```sh
python3 tools/build_current.py --monitor-cw-tests-only
python3 tools/build_current.py --tree build/monitor-cw
python3 tools/build_current.py --without monitor-scan --without cw
```

`MONITOR_SCAN` y `CW` son opciones independientes y vienen activadas por
defecto. Las opciones `--with monitor-scan` y `--with cw` siguen siendo válidas. El manifiesto
declara qué módulos conoce la compilación y cuáles trae habilitados.
Monitor Scan y la práctica Morse usan ajustes de sesión. Los canales que se
guardan usan los tipos y el indicador RX Only del codeplug existente.

Abre **Herramientas → Escaneo cercano** o **Herramientas → Morse**. Desde el
VFO, abre **Rápido** y pulsa **#** para mostrar **Señales**. Configura banda
o límites, paso, umbral y modo antes de iniciar el barrido. Un resultado
mantiene la frecuencia para escucharla y permite continuar, omitir o
guardar. Una frecuencia sin modo identificado o con envolvente Morse
puede guardarse como referencia **FM RX Only**.

- [Procedimiento de Monitor Scan](monitor-scan.md)
- [Configuración y práctica Morse](cw-envelope.md)

## Validación con capturas

El conjunto de interoperabilidad prueba los receptores MMDVM sobre símbolos
generados por el núcleo de radio. MMDVM-IQ evalúa NXDN96 a un reloj de
2400 símbolos/s para comprobar el contenido de las tramas. Esa prueba
de protocolo no mide adquisición NXDN96 a su reloj de RF nativo.

```sh
python3 tools/test_mmdvm_interop.py --tree build/monitor-cw
python3 tools/replay_mmdvm_iq.py dstar captura_dstar.npz --invert
python3 tools/replay_mmdvm_iq.py ysf 'captura_dstar(1).npz' --invert
```

El segundo archivo contiene YSF DN según su FICH. En las capturas de
referencia a 435 MHz, MMDVM-IQ recuperó una cabecera D-STAR y 179 tramas
de voz. MMDVMHost verificó el CRC del FICH en las 39 tramas YSF. El
reproductor usa los campos `iq`, `rate` y `offset` de los archivos NPZ,
aplica un filtro de canal, pasa por el discriminador a 24 kHz y usa las
tablas de recepción de MMDVM-IQ. Requiere NumPy y SciPy además de las
dependencias del conjunto MMDVM. Las capturas proceden de compilaciones
anteriores y sirven como referencia de decodificación.

Para comprobar Monitor Scan en la placa, usa un generador o un segundo
transceptor de banco con carga y atenuación. Repite sobre una retícula
con un canal activo y varios vacíos. Mide tiempo hasta sintonía, tiempo
hasta decodificación y falsos positivos para varias intensidades. Durante
pausa y escucha, comprueba que PTT y los productores automáticos de TX
permanezcan inhibidos. Al salir compara frecuencia, modo y estado de la
pantalla con los valores anteriores. Para Morse en **FM audio**, usa una
portadora FM continua con tonos de 400 a 1000 Hz y ajusta la misma velocidad
en ambos radios; comprueba el texto, los huecos y la recuperación tras detener
la lectura. Para **RF envelope**, usa una portadora pulsada a distintas
velocidades y repite con una señal adyacente. Estas mediciones de la corrección
no se han ejecutado en un DM-32UV físico.
