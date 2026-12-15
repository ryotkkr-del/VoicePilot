"""Session-state tests require neither a display nor access to real devices."""
import unittest
from unittest.mock import Mock

from app.main import VoicePilotApp
from app.ux import session_presentation


class SessionPresentationTests(unittest.TestCase):
    def test_idle_handsfree_remains_stoppable(self):
        p = session_presentation("idle", handsfree=True)
        self.assertEqual(p.title, "ハンズフリー待受中")
        self.assertTrue(p.can_stop)
        self.assertIn("「停止」で終了", p.hint)

    def test_confirmation_and_transcription_are_not_hidden_by_pause_label(self):
        for phase, label in (("confirming", "操作の確認待ち"), ("transcribing", "音声を認識中")):
            with self.subTest(phase=phase):
                p = session_presentation(phase, handsfree=True, busy=True, paused=True)
                self.assertEqual(p.title, label)
                self.assertTrue(p.can_stop)

    def test_cancelling_keeps_current_status_and_can_cancel_the_recording_queue(self):
        p = session_presentation("cancelling", handsfree=True, busy=True,
                                 paused=True, recording_pending=True)
        self.assertEqual(p.title, "停止しています")
        self.assertTrue(p.can_stop)
        self.assertIn("録音予約", p.hint)
        self.assertFalse(session_presentation("cancelling", busy=True).can_stop)

    def test_dictation_is_distinct_from_plain_idle(self):
        self.assertFalse(session_presentation("idle").can_stop)
        p = session_presentation("idle", dictation=True)
        self.assertEqual(p.title, "文章入力モード")
        self.assertTrue(p.can_stop)

    def test_main_and_mini_render_same_state_and_stop_availability(self):
        app = VoicePilotApp.__new__(VoicePilotApp)
        app.mini = Mock()
        app.mini.winfo_exists.return_value = True
        app.handsfree = Mock(enabled=True)
        app.busy = False
        app.phase = "idle"
        app.dictation_target = None
        app._record_after_cancel = False
        app._status_detail = None
        app._refresh_record_buttons = Mock()
        for name in (
            "auto_stop", "status_label", "status_hint", "record_meter", "rec_button",
            "abort_button", "dictation_button", "send_button", "chatgpt_button",
            "screen_button", "long_task_button", "handsfree_button", "mini_status",
            "mini_handsfree_button", "mini_hint", "mini_rec_button", "mini_abort_button",
        ):
            setattr(app, name, Mock())
        app._apply_phase()
        self.assertEqual(app.status_label.configure.call_args,
                         app.mini_status.configure.call_args)
        self.assertEqual(app.status_hint.configure.call_args,
                         app.mini_hint.configure.call_args)
        self.assertEqual(app.abort_button.configure.call_args,
                         app.mini_abort_button.configure.call_args)
        self.assertEqual(app.abort_button.configure.call_args.kwargs["state"], "normal")
