# name=AKAI MIDImix (LEDs estilo Ableton)
# url=
# version=1.0
#
# Botones y LEDs del AKAI MIDImix como en Ableton Live, sobre el Mixer de FL Studio.
# Los faders y las perillas NO los toca este script: quedan libres para que los
# asignes tú con "Link to controller" o "Multilink".
#
#   MUTE (fila 1)        -> mute del canal del mixer (LED encendido = canal activo, como Ableton)
#   SOLO + MUTE          -> solo del canal (mientras SOLO está presionado, los LEDs muestran el solo)
#   REC ARM (fila 2)     -> armar grabación del canal
#   BANK LEFT / RIGHT    -> moverse de 8 en 8 canales (LED encendido = hay más canales hacia ese lado)

import time

import device
import mixer
import ui

from midi import *

# =============================================================================
# CONFIGURACIÓN
# =============================================================================

MUTE_LED_ON_WHEN_ACTIVE = True   # True = como Ableton (encendido = NO muteado)
FIRST_TRACK = 1                  # Primer canal del mixer en el banco 0 (1 = Insert 1)
REFRESH_INTERVAL = 0.1

# =============================================================================
# MAPA MIDI DEL MIDIMIX (configuración de fábrica)
# =============================================================================

MUTE_NOTES = [1, 4, 7, 10, 13, 16, 19, 22]
SOLO_NOTES = [2, 5, 8, 11, 14, 17, 20, 23]   # MUTE con SOLO presionado
ARM_NOTES = [3, 6, 9, 12, 15, 18, 21, 24]
BANK_LEFT = 25
BANK_RIGHT = 26
SOLO_BTN = 27

LED_OFF = 0
LED_ON = 127


class MIDImix:

    def __init__(self):
        self.ofs = 0
        self.solo_held = False
        self.cache = {}
        self.last = 0.0

    # ---------------------------------------------------------------- LEDs ---

    def led(self, note, on):
        if not device.isAssigned():
            return
        v = LED_ON if on else LED_OFF
        if self.cache.get(note) == v:
            return
        self.cache[note] = v
        device.midiOutMsg(0x90 | (note << 8) | (v << 16))

    def clear(self):
        self.cache = {}
        for n in MUTE_NOTES + ARM_NOTES + [BANK_LEFT, BANK_RIGHT]:
            self.led(n, False)

    def track(self, i):
        return FIRST_TRACK + self.ofs + i

    def max_track(self):
        return mixer.trackCount() - 2          # el último es el "Current"

    def refresh(self):
        if not device.isAssigned():
            return
        last = self.max_track()
        for i in range(8):
            t = self.track(i)
            valid = t <= last
            try:
                if self.solo_held:
                    mute_led = valid and mixer.isTrackSolo(t)
                else:
                    muted = mixer.isTrackMuted(t) if valid else True
                    mute_led = valid and (not muted if MUTE_LED_ON_WHEN_ACTIVE else muted)
                arm_led = valid and mixer.isTrackArmed(t)
            except Exception:
                mute_led = arm_led = False
            self.led(MUTE_NOTES[i], mute_led)
            self.led(ARM_NOTES[i], arm_led)
        self.led(BANK_LEFT, self.ofs > 0)
        self.led(BANK_RIGHT, self.track(8) <= last)

    # -------------------------------------------------------- acciones ---

    def bank(self, d):
        last = self.max_track()
        new = self.ofs + d * 8
        if new < 0 or FIRST_TRACK + new > last:
            return
        self.ofs = new
        ui.setHintMsg('MIDImix: canales %d-%d' % (self.track(0), min(self.track(7), last)))

    def press(self, note):
        last = self.max_track()
        if note in MUTE_NOTES:
            i = MUTE_NOTES.index(note)
            t = self.track(i)
            if t <= last:
                if self.solo_held:
                    mixer.soloTrack(t)
                else:
                    mixer.muteTrack(t)
        elif note in SOLO_NOTES:
            t = self.track(SOLO_NOTES.index(note))
            if t <= last:
                mixer.soloTrack(t)
        elif note in ARM_NOTES:
            t = self.track(ARM_NOTES.index(note))
            if t <= last:
                mixer.armTrack(t)
        elif note == BANK_LEFT:
            self.bank(-1)
        elif note == BANK_RIGHT:
            self.bank(1)

    # ------------------------------------------------------ eventos FL ---

    def OnMidiMsg(self, event):
        mid = event.midiId
        # Faders y perillas: se dejan pasar para que los asignes libremente
        if mid not in (MIDI_NOTEON, MIDI_NOTEOFF):
            return
        note = event.data1
        is_on = mid == MIDI_NOTEON and event.data2 > 0
        if note == SOLO_BTN:
            event.handled = True
            self.solo_held = is_on
            self.refresh()
            return
        if note in MUTE_NOTES or note in SOLO_NOTES or note in ARM_NOTES or note in (BANK_LEFT, BANK_RIGHT):
            event.handled = True
            if is_on:
                try:
                    self.press(note)
                except Exception as e:
                    print('MIDImix error (nota %d): %s' % (note, e))
            self.refresh()

    def OnInit(self):
        self.clear()
        self.refresh()
        print('MIDImix (LEDs estilo Ableton) listo')

    def OnDeInit(self):
        if device.isAssigned():
            self.clear()

    def OnRefresh(self, flags):
        self.refresh()

    def OnIdle(self):
        now = time.time()
        if now - self.last >= REFRESH_INTERVAL:
            self.last = now
            self.refresh()


MIX = MIDImix()


def OnInit():
    MIX.OnInit()


def OnDeInit():
    MIX.OnDeInit()


def OnMidiMsg(event):
    MIX.OnMidiMsg(event)


def OnRefresh(flags):
    MIX.OnRefresh(flags)


def OnIdle():
    MIX.OnIdle()
