from __future__ import absolute_import, print_function, unicode_literals

from ableton.v3.base import listens, task
from ableton.v3.control_surface import ControlSurface, ControlSurfaceSpecification, create_skin
from ableton.v3.control_surface.capabilities import (
    CONTROLLER_ID_KEY,
    HIDDEN,
    NOTES_CC,
    PORTS_KEY,
    SCRIPT,
    SYNC,
    controller_id,
    inport,
    outport,
)
from .colors import Rgb, Skin
from .elements import Elements
from .mappings import create_mappings

SUSTAIN_CC = 64
K4_ENCODER_CC = 51


def get_capabilities():
    return {
        CONTROLLER_ID_KEY: controller_id(
            vendor_id=2536,
            product_ids=[78],
            model_name=["APC Key 25 mk2 Custom"],
        ),
        PORTS_KEY: [
            inport(props=[NOTES_CC]),
            inport(props=[NOTES_CC, SCRIPT]),
            outport(props=[NOTES_CC]),
            outport(props=[NOTES_CC, SCRIPT, SYNC, HIDDEN]),
        ],
    }


def create_instance(c_instance):
    return APC_Key_25_mk2_Custom(c_instance=c_instance)


class Specification(ControlSurfaceSpecification):
    elements_type = Elements
    control_surface_skin = create_skin(skin=Skin, colors=Rgb)
    num_tracks = 8
    num_scenes = 5
    include_returns = True
    identity_response_id_bytes = (71, 78, 0, 25)
    create_mappings_function = create_mappings


class APC_Key_25_mk2_Custom(ControlSurface):

    def __init__(self, *a, **k):
        (super().__init__)(Specification, *a, **k)
        self._sustain_pressed = False

    def setup(self):
        super().setup()
        self.component_map["Encoder_Modes"].selected_mode = "send"
        self._APC_Key_25_mk2_Custom__on_shift.subject = self.elements.shift_button
        self._APC_Key_25_mk2_Custom__on_k4_encoder.subject = self.elements.encoders_raw[3]

    def receive_midi(self, midi_bytes):
        if self._is_sustain_press(midi_bytes):
            self._sustain_pressed = True
            if self._shift_is_active():
                self._tasks.add(task.run(self._reset_sends_a_and_b))
        elif self._is_sustain_release(midi_bytes):
            self._sustain_pressed = False
        super().receive_midi(midi_bytes)

    def process_midi_bytes(self, midi_bytes, midi_processor):
        # Encoder CCs are routed here, not always through receive_midi first.
        if self._shift_is_active() and self._is_k4_encoder_message(midi_bytes):
            if midi_bytes[2] != 0:
                self._apply_tempo_delta(self._encoder_step_delta(midi_bytes[2]))
            return
        super().process_midi_bytes(midi_bytes, midi_processor)

    @listens("value")
    def __on_k4_encoder(self, value):
        # Fallback if a relative encoder update still reaches the element.
        if not self._shift_is_active():
            return
        delta = self._encoder_step_delta(value)
        if delta:
            self._apply_tempo_delta(delta)

    @listens("is_pressed")
    def __on_shift(self, is_pressed):
        if is_pressed and self._sustain_pressed:
            self._tasks.add(task.run(self._reset_sends_a_and_b))

    def _shift_is_active(self):
        return bool(self.elements.shift_button.is_pressed)

    @staticmethod
    def _is_k4_encoder_message(midi_bytes):
        return (
            len(midi_bytes) >= 3
            and (midi_bytes[0] & 0xF0) == 0xB0
            and midi_bytes[1] == K4_ENCODER_CC
        )

    @staticmethod
    def _encoder_step_delta(value):
        if value == 0 or value == 64:
            return 0
        return 1 if value > 64 else -1

    def _apply_tempo_delta(self, delta):
        with self.component_guard():
            self.song.tempo = max(20.0, min(999.0, self.song.tempo + delta))

    @staticmethod
    def _is_sustain_press(midi_bytes):
        return (
            len(midi_bytes) == 3
            and (midi_bytes[0] & 0xF0) == 0xB0
            and midi_bytes[1] == SUSTAIN_CC
            and midi_bytes[2] > 0
        )

    @staticmethod
    def _is_sustain_release(midi_bytes):
        return (
            len(midi_bytes) == 3
            and (midi_bytes[0] & 0xF0) == 0xB0
            and midi_bytes[1] == SUSTAIN_CC
            and midi_bytes[2] == 0
        )

    def _reset_sends_a_and_b(self):
        with self.component_guard():
            for track in self.song.tracks:
                sends = track.mixer_device.sends
                if len(sends) > 0:
                    sends[0].value = 0.0
                if len(sends) > 1:
                    sends[1].value = 0.0
