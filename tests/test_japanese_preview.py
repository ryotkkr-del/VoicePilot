"""Pure text regression cases for Japanese command previews; no device access."""
import unittest

from app.command_preview import preview_command
from app.fast_commands import direct_action


class JapanesePreviewTests(unittest.TestCase):
    def test_notepad_paraphrases(self):
        for phrase in (
            "メモ帳を開いて",
            "メモ帳開いて",
            "メモ帳を起動して",
            "ノートパッド起動して",
            " ノートパッドを、開いて。 ",
        ):
            with self.subTest(phrase=phrase):
                self.assertEqual(direct_action(phrase), ("windows_launch", {"app": "notepad"}))
                self.assertEqual(
                    preview_command(phrase),
                    ("recognized", "候補：メモ帳を開く（対象確認・実行はしません）"),
                )

    def test_no_candidate_for_negation_correction_or_quotation(self):
        for phrase in (
            "メモ帳は開かないで",
            "メモ帳を開かないでください。",
            "ノートパッドを起動しないで",
            "メモ帳を開いてはいけない",
            "メモ帳を開いて。やっぱりやめて",
            "メモ帳を開いてって言っただけ",
            "メモ帳は開かずに電卓を開いて",
            "コピーしないで",
            "貼り付けないで",
            "下にスクロールしないで",
            "ダウンロードを開かないで",
            "ウェブで明日の天気を検索しないで",
        ):
            with self.subTest(phrase=phrase):
                self.assertIsNone(direct_action(phrase))
                self.assertEqual(preview_command(phrase)[0], "unknown")

    def test_search_does_not_echo_query_or_preview_nested_command(self):
        self.assertEqual(
            preview_command("ウェブでメモ帳を開いてを検索して"),
            ("recognized", "候補：Web検索（検索語はプレビューに表示しません）（対象確認・実行はしません）"),
        )
