import raylib_nb as rl
from collections.abc import Callable

from openpilot.selfdrive.controls.lib.scc_max_drop import get_scc_max_drop_options, read_scc_max_drop, write_scc_max_drop
from openpilot.selfdrive.ui.mici.layouts.settings.initial_cruise_speed import SpeedScroller, CENTER_FONT_SIZE, CENTER_LETTER_SPACING, \
                                                                           SIDE_FONT_SIZE, SIDE_LETTER_SPACING, ITEM_DRAG_DISTANCE
from openpilot.selfdrive.ui.mici.widgets.button import BigButton, LABEL_COLOR
from openpilot.selfdrive.ui.mici.widgets.dialog import BigDialogBase
from openpilot.system.ui.lib.application import gui_app, FontWeight, TextAlignment, FONT_SCALE
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.label import UnifiedLabel


def _format(value: int) -> str:
  return "off" if value == 0 else str(value)


def _current_index(values: list[int]) -> int:
  current = read_scc_max_drop()
  return min(range(len(values)), key=lambda i: abs(values[i] - current))


class SccMaxDropScroller(SpeedScroller):
  def show_event(self):
    Widget.show_event(self)
    self._values = get_scc_max_drop_options()
    self._options = [_format(v) for v in self._values]
    self._locked_idx = _current_index(self._values)
    self._center_widths = [measure_text_cached(self._center_font, option, CENTER_FONT_SIZE,
                                               CENTER_LETTER_SPACING * CENTER_FONT_SIZE * FONT_SCALE).x for option in self._options]
    self._side_widths = [measure_text_cached(self._side_font, option, SIDE_FONT_SIZE,
                                             SIDE_LETTER_SPACING * SIDE_FONT_SIZE * FONT_SCALE).x for option in self._options]

    self._scroll_panel.set_offset(-self._locked_idx * ITEM_DRAG_DISTANCE)

  def _lock(self, idx: int):
    self._locked_idx = self._clamp_index(idx)
    write_scc_max_drop(self._values[self._locked_idx])
    self._change_callback()


class SccMaxDropPicker(BigDialogBase):
  def __init__(self, change_callback: Callable[[], None]):
    super().__init__()
    self._unit_label = self._child(UnifiedLabel("max mph drop", 36, FontWeight.BOLD, LABEL_COLOR, alignment=TextAlignment.CENTER,
                                                letter_spacing=-0.03))
    self._scroller = self._child(SccMaxDropScroller(change_callback))
    self._scroller.set_enabled(lambda: self.enabled and not self.is_dismissing)

  def _render(self, _):
    self._scroller.render(self._rect)
    self._unit_label.render(rl.Rectangle(self._rect.x, self._rect.y + 166, self._rect.width, self._rect.height - 166))


class SccMaxDropButton(BigButton):
  def __init__(self):
    super().__init__("curve slow limit", " ", description="Max mph reduction for Smart Cruise Control (Vision/Map).\n" +
                                                          "Off (0) uses stock unlimited slowdown.\n" +
                                                          "Applies within a few seconds.")
    self._picker = SccMaxDropPicker(self.refresh)
    self.set_click_callback(lambda: gui_app.push_widget(self._picker))
    self.refresh()

  def _get_label_font_size(self):
    return 42

  def refresh(self):
    val = read_scc_max_drop()
    self.set_value("off" if val == 0 else f"-{val} mph")
