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

    def setup(self):
        super().setup()
        self.component_map["Encoder_Modes"].selected_mode = "send"
        self._APC_Key_25_mk2_Exp__on_shift.subject = self.elements.shift_button
        self._APC_Key_25_mk2_Exp__on_record.subject = self.elements.record_button

    @listens("value")
    def __on_record(self):
        if self._shift_and_record_pressed():
            self._tasks.add(task.run(self._reset_sends_a_and_b))

    @listens("value")
    def __on_shift(self):
        if self._shift_and_record_pressed():
            self._tasks.add(task.run(self._reset_sends_a_and_b))

    def _shift_and_record_pressed(self):
        return (
            self.elements.shift_button.is_pressed()
            and self.elements.record_button.is_pressed()
        )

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
