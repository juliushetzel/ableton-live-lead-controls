from typing import Dict, Optional

from ableton.v3.control_surface import Component
from ableton.v3.control_surface.controls import (
    control_list,
    MappedControl,
    ButtonControl,
)

from .logging import log_function_call, LOGGER
from .tag import LeadControlTag
from .target import LeadControlTarget


class DeviceComponent(Component):
    lc1_reset_button = ButtonControl()
    lc1_encoders = control_list(MappedControl, control_count=6)

    lc2_reset_button = ButtonControl()
    lc2_encoders = control_list(MappedControl, control_count=6)

    lc3_reset_button = ButtonControl()
    lc3_encoders = control_list(MappedControl, control_count=6)

    lc4_reset_button = ButtonControl()
    lc4_encoders = control_list(MappedControl, control_count=3)

    lc5_reset_button = ButtonControl()
    lc5_encoders = control_list(MappedControl, control_count=3)

    @log_function_call()
    def __init__(
            self,
            *args,
            **kwargs
    ):
        super().__init__(name="LeadControls", *args, **kwargs)
        self._targets: Dict[LeadControlTag, Optional[LeadControlTarget]] = {
            tag: None
            for tag
            in LeadControlTag
        }

    @lc1_reset_button.pressed
    def _on_lc1_reset_pressed(self, _):
        self._reset_target(LeadControlTag.LC1)

    @lc2_reset_button.pressed
    def _on_lc2_reset_pressed(self, _):
        self._reset_target(LeadControlTag.LC2)

    @lc3_reset_button.pressed
    def _on_lc3_reset_pressed(self, _):
        self._reset_target(LeadControlTag.LC3)

    @lc4_reset_button.pressed
    def _on_lc4_reset_pressed(self, _):
        self._reset_target(LeadControlTag.LC4)

    @lc5_reset_button.pressed
    def _on_lc5_reset_pressed(self, _):
        self._reset_target(LeadControlTag.LC5)

    def reset_all(self):
        for target in self._targets.values():
            if target is not None:
                target.reset()

    @log_function_call()
    def set_target(self, tag: LeadControlTag, target: LeadControlTarget):
        self._targets[tag] = target
        self._assign_encoders(tag, target)

    def clear_target(self, tag: LeadControlTag):
        self._unassign_encoders(tag)
        self._targets[tag] = None

    def get_active_tags(self):
        return [
            tag.value
            for tag, target
            in self._targets.items()
            if target is not None
        ]

    def _reset_target(self, tag: LeadControlTag):
        target = self._targets.get(tag)
        if target is None:
            return
        LOGGER.info(f"Resetting {tag}")
        target.reset()

    def _unassign_encoders(self, tag: LeadControlTag):
        for encoder in self._get_encoders(tag):
            encoder.mapped_parameter = None

    def _assign_encoders(self, tag: LeadControlTag, target: LeadControlTarget):
        encoders = self._get_encoders(tag)
        parameters = target.get_encoder_parameters(len(encoders))
        for index, encoder in enumerate(encoders):
            parameter = parameters[index] if index < len(parameters) else None
            encoder.mapped_parameter = parameter
            if parameter is not None:
                LOGGER.info(f"Mapped '{tag}/{target.display_name}/{parameter.name}' to 'encoder/{index + 1}'")
            else:
                LOGGER.info(f"Left '{tag}/encoder/{index + 1}' unmapped")

    def _get_encoders(self, tag: LeadControlTag):
        return getattr(self, f"{tag.name.lower()}_encoders")
