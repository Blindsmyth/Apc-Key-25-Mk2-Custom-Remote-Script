from __future__ import absolute_import, print_function, unicode_literals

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

SHIFT_NOTE = 98
RECORD_NOTE = 93


def get_capabilities():
    return {
        CONTROLLER_ID_KEY: controller_id(
            vendor_id=2536,
            product_ids=[78],
            model_name=["APC Key 25 mk2 Exp"],
        ),
        PORTS_KEY: [
            inport(props=[NOTES_CC]),
            inport(props=[NOTES_CC, SCRIPT]),
            outport(props=[NOTES_CC]),
            outport(props=[NOTES_CC, SCRIPT, SYNC, HIDDEN]),
        ],
    }


def create_instance(c_instance):
    return APC_Key_25_mk2_Exp(c_instance=c_instance)


class Specification(ControlSurfaceSpecification):
    elements_type = Elements
    control_surface_skin = create_skin(skin=Skin, colors=Rgb)
    num_tracks = 8
    num_scenes = 5
    include_returns = True
    identity_response_id_bytes = (71, 78, 0, 25)
    create_mappings_function = create_mappings


class APC_Key_25_mk2_Exp(ControlSurface):

    def __init__(self, *a, **k):
        (super().__init__)(Specification, *a, **k)
        self._shift_pressed = False

    def setup(self):
        super().setup()
        self.component_map["Encoder_Modes"].selected_mode = "send"

    def process_midi_bytes(self, midi_bytes, midi_processor):
        if self._is_note_on(midi_bytes, SHIFT_NOTE):
            self._shift_pressed = True
        elif self._is_note_off(midi_bytes, SHIFT_NOTE):
            self._shift_pressed = False
        elif self._shift_pressed and self._is_note_on(midi_bytes, RECORD_NOTE):
            self._reset_sends_a_and_b()
            return
        super().process_midi_bytes(midi_bytes, midi_processor)

    def _reset_sends_a_and_b(self):
        with self.component_guard():
            self.song.begin_undo_step()
            try:
                for track in self.song.tracks:
                    sends = track.mixer_device.sends
                    if len(sends) > 0:
                        sends[0].value = sends[0].min
                    if len(sends) > 1:
                        sends[1].value = sends[1].min
            finally:
                self.song.end_undo_step()

    @staticmethod
    def _is_note_on(midi_bytes, note):
        return (
            len(midi_bytes) == 3
            and midi_bytes[1] == note
            and (midi_bytes[0] & 0xF0) == 0x90
            and midi_bytes[2] > 0
        )

    @staticmethod
    def _is_note_off(midi_bytes, note):
        return (
            len(midi_bytes) == 3
            and midi_bytes[1] == note
            and (
                (midi_bytes[0] & 0xF0) == 0x80
                or ((midi_bytes[0] & 0xF0) == 0x90 and midi_bytes[2] == 0)
            )
        )
