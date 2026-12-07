import re
from typing import Optional, Union

from ableton.v2.base import listens
from ableton.v3.control_surface import (
    ControlSurface, )
from ableton.v3.live import is_device_rack

from .device_component import DeviceComponent
from .logging import LOGGER, log_function_call
from .specification import Specification
from .tag import LeadControlTag
from .target import LeadControlTarget, MacroDeviceTarget, VariationRackTarget
from .utils import find_device


# TODO Master device component

class LeadControl(ControlSurface):
    _LEAD_CONTROL_M4L_DEVICE_NAME = "Lead Control"

    @log_function_call()
    def __init__(self, c_instance):
        super().__init__(Specification, c_instance=c_instance)
        self.show_message("LeadControl Loaded")
        LOGGER.info("LeadControl loaded")

    def setup(self):
        super().setup()
        self._LeadControl__on_selected_track_changed.subject = self.song.view
        self._LeadControl__on_devices_changed.subject = self.song.view.selected_track
        self._device_component = self.component_map["LeadControls"]
        self._effects_component = self.component_map["EffectControls"]
        performance_component = self.component_map["PerformanceControls"]
        performance_component.set_reset_all_devices_callbacks(
            [
                self._device_component.reset_all,
                self._effects_component.reset_toggle_buttons
            ]
        )
        performance_component.set_index_devices_callbacks(
            [self._index_lead_controls]
        )
        performance_component.set_scheduler(
            lambda callback: self.schedule_message(1, callback)
        )
        self._index_lead_controls()

    @listens("selected_track")
    def __on_selected_track_changed(self):
        self._LeadControl__on_devices_changed.subject = self.song.view.selected_track

    @listens("devices")
    def __on_devices_changed(self):
        selected_track = self.song.view.selected_track
        tag = self._get_track_lead_control_tag(selected_track)
        if tag is not None:
            LOGGER.info(f"Found LC track {tag}")
            self._setup_lead_control_track(selected_track, tag)

    def disconnect(self):
        self.show_message("Disconnecting LeadControl")
        super().disconnect()

    def _index_lead_controls(self):
        self.show_message("Indexing Lead Controls")
        tracks_with_fx_chains = []
        for track in self.song.tracks:
            tag = self._get_track_lead_control_tag(track)
            if tag is not None:
                self._setup_lead_control_track(track, tag)
            if track.name in ["INSTRUMENTS", "DRUMS", "NOISE"]:
                tracks_with_fx_chains.append(track)
            if track.name == "KICK":
                tracks_with_fx_chains.insert(0, track)
        self._effects_component.set_fx_tracks(tracks_with_fx_chains)
        self._show_loaded_devices_message()

    def _get_track_lead_control_tag(self, track: any) -> Union[LeadControlTag, None]:
        match = re.search(r'\[LC[1-5]\]', track.name)
        if match is None:
            return None
        return LeadControlTag.from_value(match.group(0))

    def _setup_lead_control_track(self, track: any, tag: LeadControlTag):
        component: DeviceComponent = self.component_map["LeadControls"]
        target = self._find_target(track)
        if target is None:
            component.clear_target(tag)
        else:
            component.set_target(tag, target)
        self._show_loaded_devices_message()

    def _find_target(self, track: any) -> Optional[LeadControlTarget]:
        for device in track.devices or []:
            if not device.is_active:
                continue
            if is_device_rack(device) and getattr(device, "variation_count", 0) > 0:
                return VariationRackTarget(device)
        device = find_device(track.devices, self._is_lead_control_device)
        if device is not None:
            return MacroDeviceTarget(device)
        return None

    def _is_lead_control_device(self, device):
        return device.name == self._LEAD_CONTROL_M4L_DEVICE_NAME

    def _show_loaded_devices_message(self):
        active_tags = ", ".join(self._device_component.get_active_tags())
        LOGGER.info(f"Loaded: {active_tags}")
        self.show_message(f"Loaded: {active_tags}")
