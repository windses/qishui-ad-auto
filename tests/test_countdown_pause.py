import sys
import types
import unittest
from unittest.mock import MagicMock


def _import_with_stubs(module_name: str):
    stubs = {
        "cv2": types.ModuleType("cv2"),
        "numpy": types.ModuleType("numpy"),
        "rapidocr_onnxruntime": types.ModuleType("rapidocr_onnxruntime"),
        "PIL": types.ModuleType("PIL"),
        "PIL.Image": types.ModuleType("PIL.Image"),
        "PIL.ImageTk": types.ModuleType("PIL.ImageTk"),
        "tkinter": types.ModuleType("tkinter"),
        "tkinter.ttk": types.ModuleType("tkinter.ttk"),
        "tkinter.messagebox": types.ModuleType("tkinter.messagebox"),
        "live_screen": types.ModuleType("live_screen"),
    }
    stubs["numpy"].ndarray = object
    stubs["rapidocr_onnxruntime"].RapidOCR = MagicMock()
    stubs["live_screen"].LiveScreen = MagicMock()
    stubs["live_screen"].app_dir = MagicMock()
    stubs["live_screen"].find_scrcpy = MagicMock()
    stubs["tkinter"].Tk = object
    stubs["tkinter"].ttk = stubs["tkinter.ttk"]
    stubs["tkinter"].messagebox = stubs["tkinter.messagebox"]
    stubs["tkinter"].filedialog = types.ModuleType("tkinter.filedialog")

    saved = {}
    for name, mod in stubs.items():
        saved[name] = sys.modules.get(name)
        sys.modules[name] = mod
    sys.modules.pop(module_name, None)
    try:
        return __import__(module_name)
    finally:
        for name, orig in saved.items():
            if orig is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = orig


class TestCountdownPauseGuard(unittest.TestCase):
    def test_bot_skips_wait_when_continue_watch_popup_or_frozen_countdown(self):
        bot = _import_with_stubs("qishui_ad_bot")
        self.assertTrue(hasattr(bot, "should_wait_countdown"))

        box_cd = bot.OcrBox(text="22秒后可领取奖励", score=0.95, cx=800, cy=140)
        box_continue = bot.OcrBox(text="继续观看", score=0.98, cx=540, cy=1270)

        # Normal countdown -> should wait
        self.assertTrue(bot.should_wait_countdown([box_cd], True, 22, last_cd=None))
        # Popup with "继续观看" -> must NOT wait so click handler runs
        self.assertFalse(
            bot.should_wait_countdown([box_cd, box_continue], True, 22, last_cd=None)
        )
        # Frozen countdown (same or larger than previous) -> must NOT wait
        self.assertFalse(bot.should_wait_countdown([box_cd], True, 22, last_cd=22))
        # Decreasing countdown -> should wait
        self.assertTrue(bot.should_wait_countdown([box_cd], True, 10, last_cd=22))

    def test_gui_skips_wait_when_continue_watch_popup_or_frozen_countdown(self):
        gui = _import_with_stubs("qishui_ad_gui")
        self.assertTrue(hasattr(gui, "should_wait_countdown"))

        box_cd = gui.OcrBox(text="22秒后可领取奖励", score=0.95, cx=800, cy=140)
        box_continue = gui.OcrBox(text="继续观看", score=0.98, cx=540, cy=1270)

        self.assertTrue(gui.should_wait_countdown([box_cd], True, 22, last_cd=None))
        self.assertFalse(
            gui.should_wait_countdown([box_cd, box_continue], True, 22, last_cd=None)
        )
        self.assertFalse(gui.should_wait_countdown([box_cd], True, 22, last_cd=22))


if __name__ == "__main__":
    unittest.main()
