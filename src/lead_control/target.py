from ableton.v3.live import get_parameter_by_name
from ableton.v3.live.action import toggle_or_cycle_parameter_value


class LeadControlTarget:
    @property
    def display_name(self) -> str:
        raise NotImplementedError

    def get_encoder_parameters(self, count: int) -> list:
        raise NotImplementedError

    def reset(self) -> None:
        raise NotImplementedError


class VariationRackTarget(LeadControlTarget):
    def __init__(self, rack):
        self._rack = rack

    @property
    def display_name(self) -> str:
        return self._rack.name

    def get_encoder_parameters(self, count: int) -> list:
        return [get_parameter_by_name(f"Macro {i}", self._rack) for i in range(1, count + 1)]

    def reset(self) -> None:
        self._rack.selected_variation_index = 0
        self._rack.recall_selected_variation()


class MacroDeviceTarget(LeadControlTarget):
    def __init__(self, device):
        self._device = device
        self._reset_parameter = get_parameter_by_name("reset_button", device)

    @property
    def display_name(self) -> str:
        return self._device.name

    def get_encoder_parameters(self, count: int) -> list:
        return [get_parameter_by_name(f"macro_dial_{i}", self._device) for i in range(1, count + 1)]

    def reset(self) -> None:
        if self._reset_parameter is None:
            return
        toggle_or_cycle_parameter_value(self._reset_parameter)
        toggle_or_cycle_parameter_value(self._reset_parameter)
