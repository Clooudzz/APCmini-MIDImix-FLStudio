# APC mini mk2 + MIDImix — FL Studio (Session View estilo Ableton)

Scripts de controlador para usar el **AKAI APC mini mk2** y el **AKAI MIDImix** en **FL Studio**
como en Ableton Live (Session View, lanzamiento de clips, Performance Mode y Mixer), con LEDs.

Controller scripts to use the **AKAI APC mini mk2** and the **AKAI MIDImix** in **FL Studio**
like in Ableton Live (Session View, clip launching, Performance Mode and Mixer), with full LED feedback.

> Hecho por **Fernando** · Instagram: **[@clooudz_music](https://instagram.com/clooudz_music)**
> ¿Dudas o problemas? / Questions or issues? → **DM a @clooudz_music**

> DEMO https://www.youtube.com/watch?v=5OOL1kvehlk

---

## Contenido / Contents

```
APCmini-MIDImix-FLStudio/
├── APC_Mini_FL/
│   └── device_APC_Mini_FL.py      # Script del APC mini mk2
└── MIDImix Ableton/
    └── device_MIDImix_Ableton.py  # Script del MIDImix
```

---

## Requisitos / Requirements

- **FL Studio** (Windows).
- **AKAI APC mini mk2** y/o **AKAI MIDImix**.
- Para el APC: la Playlist en **Performance mode** (menú de la Playlist → *Performance mode*).

---

## Instalación / Installation

**ESPAÑOL**

1. Descarga este repositorio (botón verde **Code → Download ZIP**) y descomprímelo.
2. Copia las carpetas **`APC_Mini_FL`** y **`MIDImix Ableton`** dentro de esta ruta:

   ```
   Documentos\Image-Line\FL Studio\Settings\Hardware\
   ```

   Ruta completa típica en Windows:
   ```
   C:\Users\TU_USUARIO\Documents\Image-Line\FL Studio\Settings\Hardware\
   ```

3. Abre FL Studio → **Options → MIDI Settings**.
4. En **Input**, selecciona tu controlador y en **"Controller type"** elige:
   - Para el APC: **`APC Mini FL`**
   - Para el MIDImix: **`AKAI MIDImix (LEDs estilo Ableton)`**
5. **Importante para los LEDs:** pon el **mismo número de Port** en la entrada (Input) y en la
   salida (Output) del mismo controlador. Sin eso, los LEDs no se encienden.

**ENGLISH**

1. Download this repo (green **Code → Download ZIP**) and unzip it.
2. Copy the **`APC_Mini_FL`** and **`MIDImix Ableton`** folders into:

   ```
   Documents\Image-Line\FL Studio\Settings\Hardware\
   ```

   Typical full path on Windows:
   ```
   C:\Users\YOUR_USERNAME\Documents\Image-Line\FL Studio\Settings\Hardware\
   ```

3. In FL Studio → **Options → MIDI Settings**.
4. Under **Input**, select your controller and set **"Controller type"** to:
   - APC: **`APC Mini FL`**
   - MIDImix: **`AKAI MIDImix (LEDs estilo Ableton)`**
5. **Important for the LEDs:** set the **same Port number** on the Input and the Output of that
   same controller, otherwise the LEDs won't light up.

---

## APC mini mk2 — Controles / Controls

| Control | Función / Function |
|---|---|
| **Pads 8×8** | Lanzar / detener clips (Performance Mode). Columna = pista, fila = escena. / Launch / stop clips. Column = track, row = scene. |
| **Botones de escena** (derecha) | Lanzar la escena completa. / Launch the whole scene. |
| **Botones de pista** (Volume/Pan/Send/Device + flechas) | Clip Stop / Solo / Mute / Rec Arm / Select (según el modo activo). |
| **Faders 1–8** | Volume / Pan / Send / Device. **Fader 9** = Master. |

### Funciones con SHIFT / SHIFT functions

| Combinación / Combo | Acción / Action |
|---|---|
| **Shift + ◄ ► ▲ ▼** | Mover la caja de sesión (izq/der/arriba/abajo). / Move the session box. |
| **Shift + Volume/Pan/Send/Device** | Cambiar el modo de los faders. / Switch the fader mode. |
| **Shift + Clip Stop / Solo / Mute / Select** | Cambiar el modo de los botones de pista. / Switch the track-button mode. |
| **Shift + Rec Arm** | Grabar (Record). |
| **Shift + Drum** | Abrir / cerrar la ventana del **FPC**. / Open / close the **FPC** window. |
| **Shift + Stop All Clips** | Detener todos los clips. / Stop all clips. |

---

## MIDImix — Controles / Controls

| Control | Función / Function |
|---|---|
| **MUTE** (fila 1) | Mute del canal del Mixer (LED encendido = canal activo, como Ableton). / Mute mixer track (LED on = active). |
| **SOLO + MUTE** | Solo del canal (mientras SOLO está presionado los LEDs muestran el solo). / Solo track. |
| **REC ARM** (fila 2) | Armar grabación del canal. / Arm track for recording. |
| **BANK LEFT / RIGHT** | Moverse de 8 en 8 canales. / Move 8 channels at a time. |
| **Faders y perillas / Faders & knobs** | Libres para asignar con **"Link to controller"** o **Multilink**. / Free to assign via Link to controller or Multilink. |

---

## ❓ Soporte / Support

¿Algo no funciona o quieres sugerir una mejora?
Something not working, or want to suggest an improvement?

→ **Instagram: [@clooudz_music](https://instagram.com/clooudz_music)**

---

## Licencia / License

[MIT](LICENSE) © 2026 Fernando (clooudz_music) — libre para usar, modificar y compartir
manteniendo el crédito. / Free to use, modify and share, keeping the credit.
