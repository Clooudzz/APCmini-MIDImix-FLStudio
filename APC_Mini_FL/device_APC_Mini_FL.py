# name=APC Mini FL
# url=
# version=2.0 (MK2, basado en "estilo Ableton" + personalizaciones de Fernando)
#
# Script para usar el AKAI APC mini mk2 en FL Studio igual que en Ableton Live.
#
# Requisitos en FL Studio:
#   - Playlist en "Performance mode" (menú de la Playlist > Performance mode).
#   - En Opciones > MIDI: el mismo número de Port en la entrada y en la salida
#     "APC mini mk2" (sin eso los LEDs no se encienden).
#
# Equivalencias con Ableton (Session View):
#   Columna de pads     = pista de la Playlist (Ableton: pista)
#   Fila de pads        = bloque de Performance / escena (Ableton: escena)
#   Botones de escena   = lanzar la escena (columna de bloques)
#   Botones de pista    = Clip Stop / Solo / Mute / Rec Arm / Select
#   Faders 1-8          = Volume / Pan / Send / Device ; Fader 9 = Master
#
# PERSONALIZACIONES (Fernando):
#   Shift + flechas (pista 5-8)            = mover la caja de sesión (arr/ab/izq/der)
#   Shift + Volume/Pan/Send/Device (1-4)   = modo de faders (Volume/Pan/Send/Device)
#   Shift + Clip Stop/Solo/Mute/Select     = modo de los botones de pista
#   Shift + Rec Arm (escena 4)             = grabar (record)
#   Shift + Drum (escena 6)                = abrir/cerrar la ventana del FPC
#   Shift + Stop All Clips (escena 8)      = Stop All Clips
#   Shift + Note (escena 7)                = lo hace el propio controlador

import time

import channels
import device
import mixer
import playlist
import plugins
import transport
import ui

from midi import *

# =============================================================================
# CONFIGURACIÓN (puedes cambiar estos valores)
# =============================================================================

USE_EXACT_RGB = True        # True: color exacto del clip (SysEx RGB). False: paleta de Ableton.
COLOR_PLAYING = 21          # Color de clip sonando (21 = verde, como Ableton)
COLOR_QUEUED = 21           # Color de clip en espera de arrancar
STOPPED_BRIGHTNESS = 0.25   # Brillo de clips detenidos (0 = apagado, 1 = máximo)
NAV_STEP = 1                # Cuántas pistas/escenas se mueve la caja de sesión
REFRESH_INTERVAL = 0.08     # segundos entre refrescos de LEDs
DEBUG = False               # Muestra en "Script output" cada botón que llega

# =============================================================================
# MAPA MIDI DEL APC mini mk2 (protocolo oficial de Akai)
# =============================================================================

GRID_W = 8
GRID_H = 8
PAD_FIRST = 0x00            # 0..63, el 0 es abajo a la izquierda
PAD_LAST = 0x3F
TRACK_BTN_FIRST = 0x64      # 100..107 (LED rojo)
SCENE_BTN_FIRST = 0x70      # 112..119 (LED verde), 112 = escena de arriba
SHIFT_BTN = 0x7A            # 122
FADER_FIRST_CC = 0x30       # 48..55 faders de pista
MASTER_FADER_CC = 0x38      # 56

# Índices de los botones de escena (y = nota - SCENE_BTN_FIRST)
SC_CLIPSTOP = 0            # 112
SC_SOLO = 1               # 113
SC_MUTE = 2               # 114
SC_RECARM = 3            # 115 -> grabar
SC_SELECT = 4            # 116
SC_DRUM = 5             # 117 -> abrir/cerrar FPC
SC_NOTE = 6             # 118 (lo maneja el controlador)
SC_STOPALL = 7          # 119 -> Stop All Clips

# Canal MIDI de Note On -> comportamiento del LED de los pads
CH_BRIGHT_100 = 6
CH_PULSE_1_4 = 9
CH_BLINK_1_4 = 14

# LEDs de un solo color (pista / escena)
LED_OFF = 0
LED_ON = 1
LED_BLINK = 2

# Modos de los botones de pista (Shift + Clip Stop/Solo/Mute/Select)
TB_CLIPSTOP, TB_SOLO, TB_MUTE, TB_ARM, TB_SELECT = range(5)
TB_NAMES = ['Clip Stop', 'Solo', 'Mute', 'Rec Arm', 'Select']

# Modos de los faders (Shift + Volume/Pan/Send/Device)
FM_VOLUME, FM_PAN, FM_SEND, FM_DEVICE = range(4)
FM_NAMES = ['Volume', 'Pan', 'Send', 'Device']

# Paleta de 128 colores del APC mini mk2 (la misma que usa Ableton)
PALETTE = [
    0x000000, 0x1E1E1E, 0x7F7F7F, 0xFFFFFF, 0xFF4C4C, 0xFF0000, 0x590000, 0x190000,
    0xFFBD6C, 0xFF5400, 0x591D00, 0x271B00, 0xFFFF4C, 0xFFFF00, 0x595900, 0x191900,
    0x88FF4C, 0x54FF00, 0x1D5900, 0x142B00, 0x4CFF4C, 0x00FF00, 0x005900, 0x001900,
    0x4CFF5E, 0x00FF19, 0x00590D, 0x001902, 0x4CFF88, 0x00FF55, 0x00591D, 0x001F12,
    0x4CFFB7, 0x00FF99, 0x005935, 0x001912, 0x4CC3FF, 0x00A9FF, 0x004152, 0x001019,
    0x4C88FF, 0x0055FF, 0x001D59, 0x000819, 0x4C4CFF, 0x0000FF, 0x000059, 0x000019,
    0x874CFF, 0x5400FF, 0x190064, 0x0F0030, 0xFF4CFF, 0xFF00FF, 0x590059, 0x190019,
    0xFF4C87, 0xFF0054, 0x59001D, 0x220013, 0xFF1500, 0x993500, 0x795100, 0x436400,
    0x033900, 0x005735, 0x00547F, 0x0000FF, 0x00454F, 0x2500CC, 0x7F7F7F, 0x202020,
    0xFF0000, 0xBDFF2D, 0xAFED06, 0x64FF09, 0x108B00, 0x00FF87, 0x00A9FF, 0x002AFF,
    0x3F00FF, 0x7A00FF, 0xB21A7D, 0x402100, 0xFF4A00, 0x88E106, 0x72FF15, 0x00FF00,
    0x3BFF26, 0x59FF71, 0x38FFCC, 0x5B8AFF, 0x3151C6, 0x877FE9, 0xD31DFF, 0xFF005D,
    0xFF7F00, 0xB9B000, 0x90FF00, 0x835D07, 0x392B00, 0x144C10, 0x0D5038, 0x15152A,
    0x16205A, 0x693C1C, 0xA8000A, 0xDE513D, 0xD86A1C, 0xFFE126, 0x9EE12F, 0x67B50F,
    0x1E1E30, 0xDCFF6B, 0x80FFBD, 0x9A99FF, 0x8E66FF, 0x404040, 0x757575, 0xE0FFFF,
    0xA00000, 0x350000, 0x1AD000, 0x074200, 0xB9B000, 0x3F3100, 0xB35F00, 0x4B1502,
]

# =============================================================================
# UTILIDADES DE COLOR
# =============================================================================

def split_rgb(c):
    return (c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF


def boost(c):
    """Lleva el color a brillo máximo (los colores de FL son oscuros en LEDs)."""
    r, g, b = split_rgb(c)
    m = max(r, g, b)
    if m == 0:
        return 0x404040
    f = 255.0 / m
    return (int(r * f) << 16) | (int(g * f) << 8) | int(b * f)


_palette_cache = {}


def nearest_palette(c):
    """Índice de la paleta más cercano a un color RGB (como hace Ableton)."""
    if c in _palette_cache:
        return _palette_cache[c]
    r, g, b = split_rgb(c)
    best, best_d = 3, 1 << 30
    for i in range(1, 128):
        pr, pg, pb = split_rgb(PALETTE[i])
        d = (r - pr) * (r - pr) * 3 + (g - pg) * (g - pg) * 4 + (b - pb) * (b - pb) * 2
        if d < best_d:
            best, best_d = i, d
    _palette_cache[c] = best
    return best


# =============================================================================
# CONTROLADOR
# =============================================================================

class APCminiMk2:

    def __init__(self):
        self.track_ofs = 0          # primera pista de la Playlist visible (0 = pista 1)
        self.scene_ofs = 0          # primer bloque de Performance visible
        self.tb_mode = TB_CLIPSTOP
        self.fader_mode = FM_VOLUME
        self.shift = False
        self.led_cache = {}
        self.held_clips = {}
        self.last_refresh = 0.0

    # ---------------------------------------------------------------- LEDs ---

    def send_note(self, ch, note, vel):
        if not device.isAssigned():
            return
        key = ('n', note)
        val = (ch, vel)
        if self.led_cache.get(key) == val:
            return
        self.led_cache[key] = val
        device.midiOutMsg((0x90 + ch) | (note << 8) | (vel << 16))

    def send_rgb(self, pad, color):
        if not device.isAssigned():
            return
        key = ('n', pad)
        val = ('rgb', color)
        if self.led_cache.get(key) == val:
            return
        self.led_cache[key] = val
        r, g, b = split_rgb(color)
        msg = bytes([0xF0, 0x47, 0x7F, 0x4F, 0x24, 0x00, 0x08, pad, pad,
                     r >> 7, r & 0x7F, g >> 7, g & 0x7F, b >> 7, b & 0x7F, 0xF7])
        device.midiOutSysex(msg)

    def pad_off(self, pad):
        self.send_note(0, pad, 0)

    def pad_color(self, pad, rgb):
        """Color fijo (sin parpadeo) para un clip detenido."""
        if STOPPED_BRIGHTNESS <= 0:
            self.pad_off(pad)
            return
        r, g, b = split_rgb(rgb)
        k = min(STOPPED_BRIGHTNESS, 1.0)
        dim = (int(r * k) << 16) | (int(g * k) << 8) | int(b * k)
        if USE_EXACT_RGB:
            if self.led_cache.get(('n', pad)) == ('rgb', dim):
                return
            # El mk2 conserva el modo parpadeo/pulso aunque llegue un color
            # SysEx, así que primero se fuerza el modo fijo con un Note On.
            self.send_note(CH_BRIGHT_100, pad, nearest_palette(rgb))
            self.send_rgb(pad, dim)
        else:
            chan = 0 if k <= 0.1 else 1 if k <= 0.25 else 2 if k <= 0.5 else 4 if k <= 0.75 else 6
            self.send_note(chan, pad, nearest_palette(rgb))

    def clear_all(self):
        self.led_cache = {}
        for n in range(PAD_FIRST, PAD_LAST + 1):
            self.send_note(0, n, 0)
        for i in range(8):
            self.send_note(0, TRACK_BTN_FIRST + i, 0)
            self.send_note(0, SCENE_BTN_FIRST + i, 0)

    # -------------------------------------------------------- coordenadas ---

    @staticmethod
    def pad_to_xy(note):
        """x = columna (0 izq), y = fila (0 arriba)."""
        return note % GRID_W, (GRID_H - 1) - (note // GRID_W)

    @staticmethod
    def xy_to_pad(x, y):
        return ((GRID_H - 1) - y) * GRID_W + x

    def pl_track(self, x):
        return self.track_ofs + 1 + x           # pistas de Playlist empiezan en 1

    def mx_track(self, x):
        return self.track_ofs + 1 + x           # insert del mixer (0 = master)

    def block(self, y):
        return self.scene_ofs + y

    # ---------------------------------------------------------- refrescos ---

    def refresh_grid(self):
        ntracks = playlist.trackCount()
        for y in range(GRID_H):
            for x in range(GRID_W):
                pad = self.xy_to_pad(x, y)
                t = self.pl_track(x)
                if t > ntracks:
                    self.pad_off(pad)
                    continue
                try:
                    st = playlist.getLiveBlockStatus(t, self.block(y))
                except Exception:
                    st = 0
                if (st & 1) == 0:
                    self.pad_off(pad)
                elif st & 4:
                    self.send_note(CH_PULSE_1_4, pad, COLOR_PLAYING)
                elif st & 2:
                    self.send_note(CH_BLINK_1_4, pad, COLOR_QUEUED)
                else:
                    try:
                        c = playlist.getLiveBlockColor(t, self.block(y)) & 0xFFFFFF
                    except Exception:
                        c = 0x7F7F7F
                    self.pad_color(pad, boost(c))

    def refresh_scenes(self):
        if self.shift:
            # Con Shift se ve el modo de los botones de pista (como en Ableton)
            for i in range(8):
                self.send_note(0, SCENE_BTN_FIRST + i, LED_ON if i == self.tb_mode else LED_OFF)
            return
        ntracks = playlist.trackCount()
        for y in range(GRID_H):
            has_clip = False
            queued = False
            for x in range(GRID_W):
                t = self.pl_track(x)
                if t > ntracks:
                    break
                try:
                    st = playlist.getLiveBlockStatus(t, self.block(y))
                except Exception:
                    st = 0
                if st & 1:
                    has_clip = True
                if st & 2:
                    queued = True
            led = LED_BLINK if queued else (LED_ON if has_clip else LED_OFF)
            self.send_note(0, SCENE_BTN_FIRST + y, led)

    def refresh_track_buttons(self):
        if self.shift:
            # PERSONALIZADO: con Shift, los rojos (0-3) muestran el modo de fader
            # activo y las flechas (4-7) quedan encendidas (son la navegación).
            for i in range(4):
                self.send_note(0, TRACK_BTN_FIRST + i, LED_ON if i == self.fader_mode else LED_OFF)
            for i in range(4):
                self.send_note(0, TRACK_BTN_FIRST + 4 + i, LED_ON)
            return
        for x in range(GRID_W):
            led = LED_OFF
            t = self.pl_track(x)
            m = self.mx_track(x)
            try:
                if self.tb_mode == TB_CLIPSTOP:
                    if playlist.getLiveStatus(t, LB_Status_Simple) == 1:
                        led = LED_ON
                elif self.tb_mode == TB_SOLO:
                    led = LED_ON if playlist.isTrackSolo(t) else LED_OFF
                elif self.tb_mode == TB_MUTE:
                    # Como Ableton: encendido = pista activa (no muteada)
                    led = LED_OFF if playlist.isTrackMuted(t) else LED_ON
                elif self.tb_mode == TB_ARM:
                    if m < mixer.trackCount() - 1:
                        led = LED_ON if mixer.isTrackArmed(m) else LED_OFF
                elif self.tb_mode == TB_SELECT:
                    led = LED_ON if mixer.trackNumber() == m else LED_OFF
            except Exception:
                led = LED_OFF
            self.send_note(0, TRACK_BTN_FIRST + x, led)

    def refresh_all(self):
        if not device.isAssigned():
            return
        self.refresh_grid()
        self.refresh_scenes()
        self.refresh_track_buttons()

    # --------------------------------------------------- caja de sesión ---

    def max_scene_ofs(self):
        try:
            n = playlist.liveTimeToBlockNum(max(playlist.getSongStartTickPos() - 1, 0))
            if n > GRID_H:
                return n - (GRID_H - 1)
        except Exception:
            pass
        return 999

    def show_session_box(self):
        try:
            playlist.liveDisplayZone(self.scene_ofs, self.track_ofs + 1,
                                     self.scene_ofs + GRID_H, self.track_ofs + 1 + GRID_W, 2000)
        except Exception:
            pass

    def move(self, dtrack, dscene):
        self.track_ofs = max(0, min(self.track_ofs + dtrack, playlist.trackCount() - GRID_W))
        self.scene_ofs = max(0, min(self.scene_ofs + dscene, self.max_scene_ofs()))
        self.show_session_box()
        ui.setHintMsg('APC mini: pistas %d-%d, escenas %d-%d' % (
            self.track_ofs + 1, self.track_ofs + GRID_W, self.scene_ofs + 1, self.scene_ofs + GRID_H))
        self.refresh_all()

    # -------------------------------------------------------- acciones ---

    def launch_flags(self):
        f = TLC_MuteOthers | TLC_Fill
        try:
            if ui.getSnapMode() != Snap_None:
                f |= TLC_GlobalSnap
        except Exception:
            pass
        return f

    def on_pad(self, event, note, vel):
        x, y = self.pad_to_xy(note)
        t = self.pl_track(x)
        b = self.block(y)
        if t > playlist.trackCount():
            return
        safe = (event.pmeFlags & PME_System_Safe) != 0
        if vel == 0:
            held = self.held_clips.pop(note, None)
            if held and safe:
                playlist.triggerLiveClip(held[0], held[1], held[2] | TLC_Release)
            return
        if not safe:
            return
        flags = self.launch_flags()
        playlist.triggerLiveClip(t, b, flags)
        self.held_clips[note] = (t, b, flags)

    def launch_scene(self, y):
        """Como Ableton: cada pista visible lanza su clip de esa fila;
        las pistas sin clip en esa fila se detienen."""
        b = self.block(y)
        flags = self.launch_flags()
        for x in range(GRID_W):
            t = self.pl_track(x)
            if t > playlist.trackCount():
                break
            try:
                if playlist.getLiveBlockStatus(t, b) & 1:
                    playlist.triggerLiveClip(t, b, flags)
                else:
                    playlist.triggerLiveClip(t, -1, TLC_MuteOthers | TLC_Fill)
            except Exception as e:
                if DEBUG:
                    print('Error escena:', e)
        ui.setHintMsg('APC mini: escena %d' % (b + 1))

    def stop_all_clips(self):
        for t in range(1, playlist.trackCount() + 1):
            try:
                if playlist.getLiveStatus(t, LB_Status_Simple) != 0:
                    playlist.triggerLiveClip(t, -1, TLC_MuteOthers | TLC_Fill)
            except Exception:
                pass
        ui.setHintMsg('APC mini: Stop All Clips')

    def toggle_fpc(self):
        """Abre/cierra la ventana del canal FPC (Shift + Drum)."""
        idx = -1
        for i in range(channels.channelCount()):
            try:
                nm = channels.getChannelName(i)
            except Exception:
                nm = ''
            if nm and 'fpc' in nm.lower():
                idx = i
                break
        if idx == -1:
            ui.setHintMsg('APC mini: no se encontró un canal FPC')
            return
        try:
            channels.showEditor(idx, -1)   # -1 = alternar abrir/cerrar
        except Exception:
            channels.showEditor(idx)
        ui.setHintMsg('APC mini: FPC')

    def on_track_button(self, x):
        t = self.pl_track(x)
        m = self.mx_track(x)
        if self.tb_mode == TB_CLIPSTOP:
            playlist.triggerLiveClip(t, -1, TLC_MuteOthers | TLC_Fill)
        elif self.tb_mode == TB_SOLO:
            playlist.soloTrack(t)
        elif self.tb_mode == TB_MUTE:
            playlist.muteTrack(t)
        elif self.tb_mode == TB_ARM:
            if m < mixer.trackCount() - 1:
                mixer.armTrack(m)
        elif self.tb_mode == TB_SELECT:
            if m < mixer.trackCount() - 1:
                try:
                    mixer.setActiveTrack(m)
                except Exception:
                    mixer.selectTrack(m)
            try:
                playlist.selectTrack(t)
            except Exception:
                pass

    def on_shift_track_button(self, x):
        # PERSONALIZADO: las FLECHAS (4-7) mueven la caja de sesión,
        # y los ROJOS (0-3) seleccionan el modo de fader.
        # Notas reales del hardware: 104 = ◄, 105 = ►, 106 = ▲, 107 = ▼
        if x == 4:                      # 104 = ◄
            self.move(-NAV_STEP, 0)     # izquierda
        elif x == 5:                    # 105 = ►
            self.move(NAV_STEP, 0)      # derecha
        elif x == 6:                    # 106 = ▲
            self.move(0, -NAV_STEP)     # arriba
        elif x == 7:                    # 107 = ▼
            self.move(0, NAV_STEP)      # abajo
        else:
            self.fader_mode = x         # 0-3 = Volume/Pan/Send/Device
            ui.setHintMsg('APC mini faders: ' + FM_NAMES[self.fader_mode])
            self.refresh_track_buttons()

    def on_shift_scene_button(self, y):
        # PERSONALIZADO: Rec Arm = grabar, Drum = FPC, Stop All Clips = parar todo.
        if y == SC_RECARM:              # 115 Rec Arm -> grabar
            transport.record()
            ui.setHintMsg('APC mini: Grabar (record)')
        elif y == SC_DRUM:             # 117 Drum -> abrir/cerrar FPC
            self.toggle_fpc()
        elif y == SC_STOPALL:          # 119 Stop All Clips
            self.stop_all_clips()
        elif y <= SC_SELECT:           # 0,1,2,4 -> modo de los botones de pista
            self.tb_mode = y
            ui.setHintMsg('APC mini botones: ' + TB_NAMES[y])
        # y == SC_NOTE (6) lo maneja el propio controlador

    def on_fader(self, cc, value):
        v = value / 127.0
        if cc == MASTER_FADER_CC:
            mixer.setTrackVolume(0, v)
            return
        x = cc - FADER_FIRST_CC
        m = self.mx_track(x)
        if self.fader_mode == FM_DEVICE:
            ch = channels.selectedChannel()
            if ch >= 0 and plugins.isValid(ch):
                if x < plugins.getParamCount(ch):
                    plugins.setParamValue(v, x, ch)
                    ui.setHintMsg('%s: %s' % (channels.getChannelName(ch), plugins.getParamName(x, ch)))
            return
        if m >= mixer.trackCount() - 1:
            return
        if self.fader_mode == FM_VOLUME:
            mixer.setTrackVolume(m, v)
        elif self.fader_mode == FM_PAN:
            mixer.setTrackPan(m, v * 2.0 - 1.0)
        elif self.fader_mode == FM_SEND:
            dest = mixer.trackNumber()
            if dest != m:
                try:
                    mixer.setRouteToLevel(m, dest, v)
                except Exception:
                    pass

    # ------------------------------------------------------ eventos FL ---

    def OnInit(self):
        self.clear_all()
        self.refresh_all()
        self.show_session_box()
        print('APC mini mk2 (APC Mini FL) listo')

    def OnDeInit(self):
        if device.isAssigned():
            self.clear_all()

    def OnMidiMsg(self, event):
        mid = event.midiId
        ch = event.status & 0x0F
        if DEBUG:
            print('MIDI in: status=%02X data1=%d data2=%d midiId=%02X' % (
                event.status, event.data1, event.data2, mid))

        # Faders
        if mid == MIDI_CONTROLCHANGE:
            if ch == 0 and FADER_FIRST_CC <= event.data1 <= MASTER_FADER_CC:
                event.handled = True
                self.on_fader(event.data1, event.data2)
            return

        if mid not in (MIDI_NOTEON, MIDI_NOTEOFF):
            return

        # Modos Drum / Note del controlador: dejar pasar las notas al instrumento
        if ch != 0:
            event.handled = False
            return

        event.handled = True
        note = event.data1
        vel = event.data2 if mid == MIDI_NOTEON else 0

        if note == SHIFT_BTN:
            self.shift = vel > 0
            self.refresh_scenes()
            self.refresh_track_buttons()
            return

        try:
            if PAD_FIRST <= note <= PAD_LAST:
                self.on_pad(event, note, vel)
            elif TRACK_BTN_FIRST <= note < TRACK_BTN_FIRST + 8 and vel > 0:
                x = note - TRACK_BTN_FIRST
                if self.shift:
                    self.on_shift_track_button(x)
                else:
                    self.on_track_button(x)
            elif SCENE_BTN_FIRST <= note < SCENE_BTN_FIRST + 8 and vel > 0:
                y = note - SCENE_BTN_FIRST
                if self.shift:
                    self.on_shift_scene_button(y)
                else:
                    self.launch_scene(y)
        except Exception as e:
            print('APC mini error (nota %d): %s' % (note, e))
        self.refresh_all()

    def OnIdle(self):
        now = time.time()
        if now - self.last_refresh >= REFRESH_INTERVAL:
            self.last_refresh = now
            self.refresh_all()

    def OnRefresh(self, flags):
        self.refresh_all()

    def OnUpdateLiveMode(self, last_track):
        self.refresh_all()

    def OnDisplayZone(self):
        self.show_session_box()


APC = APCminiMk2()


def OnInit():
    APC.OnInit()


def OnDeInit():
    APC.OnDeInit()


def OnMidiMsg(event):
    APC.OnMidiMsg(event)


def OnIdle():
    APC.OnIdle()


def OnRefresh(flags):
    APC.OnRefresh(flags)


def OnUpdateLiveMode(last_track):
    APC.OnUpdateLiveMode(last_track)


def OnDisplayZone():
    APC.OnDisplayZone()
