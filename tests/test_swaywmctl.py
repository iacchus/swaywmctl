import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from swaywmctl.app import SwayWMCtl
from swaywmctl.cli import swaywmctl
from swaywmctl.functions import (
    _cycle_window,
    _sorted_workspaces,
    focus_output,
    focus_window,
    focus_workspace,
    get_all_workspaces,
    get_empty_workspace,
    get_focused_output,
    get_next_workspace,
    get_output,
    get_output_workspace_range,
    get_outputs,
    get_prev_workspace,
)


def make_rect(x: int = 0, y: int = 0):
    return SimpleNamespace(x=x, y=y)


def make_window(
    win_id: int,
    name: str,
    win_type: str = "con",
    pid: int | None = 1234,
    app_id: str | None = "app",
    window: int | None = None,
    nodes=None,
    floating_nodes=None,
):
    return SimpleNamespace(
        id=win_id,
        name=name,
        type=win_type,
        pid=pid,
        app_id=app_id,
        window=window,
        nodes=nodes if nodes is not None else [],
        floating_nodes=floating_nodes if floating_nodes is not None else [],
    )


def make_workspace(name: str, children=None, parent=None):
    children = children if children is not None else []
    ws = SimpleNamespace(
        name=name,
        type="workspace",
        nodes=children,
        floating_nodes=[],
        parent=parent,
    )
    ws.descendants = lambda: list(children)
    ws.workspace = lambda: ws
    return ws


def make_output(name: str, x: int, y: int, workspaces=None):
    workspaces = workspaces if workspaces is not None else []
    out = SimpleNamespace(
        name=name,
        type="output",
        rect=make_rect(x, y),
        nodes=workspaces,
        parent=None,
    )
    for ws in workspaces:
        ws.parent = out
    out.descendants = lambda: list(workspaces)
    return out


class TestFunctions(unittest.TestCase):
    def test_get_outputs_sorted_by_position_ignoring_i3(self):
        i3_out = make_output("__i3", 0, 0)
        dp1 = make_output("DP-1", 1920, 0)
        edp1 = make_output("eDP-1", 0, 0)
        root = SimpleNamespace(nodes=[i3_out, dp1, edp1])

        outputs = get_outputs(root)
        self.assertEqual([o.name for o in outputs], ["eDP-1", "DP-1"])
        self.assertEqual(get_output_workspace_range(outputs, edp1), (1, 99))
        self.assertEqual(get_output_workspace_range(outputs, dp1), (101, 199))

    def test_workspace_8_next_stays_in_primary_range(self):
        w1 = make_window(1, "term")
        ws4 = make_workspace("4", [w1])
        ws8 = make_workspace("8", [w1])
        ws101 = make_workspace("101", [w1])

        local = [ws4, ws8]
        all_ws = [ws4, ws8, ws101]

        self.assertEqual(
            get_next_workspace(local, ws8, all_ws, base=1, limit=99),
            9,
        )
        self.assertEqual(
            get_empty_workspace(local, all_ws, workspace=ws8, base=1, limit=99),
            1,
        )
        self.assertEqual(
            get_empty_workspace([ws101], all_ws, workspace=ws101, base=101, limit=199),
            102,
        )

    def test_single_empty_workspace_returns_to_first_empty_on_screen(self):
        ws101_empty = make_workspace("101", [])
        ws105_empty = make_workspace("105", [])
        ws9_empty = make_workspace("9", [])
        ws5_empty = make_workspace("5", [])
        ws1_empty = make_workspace("1", [])

        # DP-1 at 101 empty does not climb to 102+
        self.assertEqual(
            get_prev_workspace([ws101_empty], ws101_empty, [ws101_empty], base=101, limit=199),
            101,
        )
        self.assertEqual(
            get_next_workspace([ws101_empty], ws101_empty, [ws101_empty], base=101, limit=199),
            101,
        )
        # DP-1 at 105 empty or legacy 9 empty returns to 101
        self.assertEqual(
            get_prev_workspace([ws105_empty], ws105_empty, [ws105_empty], base=101, limit=199),
            101,
        )
        self.assertEqual(
            get_prev_workspace([ws9_empty], ws9_empty, [ws9_empty], base=101, limit=199),
            101,
        )
        # eDP-1 at 5 empty returns to 1, and at 1 empty stays at 1
        self.assertEqual(
            get_prev_workspace([ws5_empty], ws5_empty, [ws5_empty], base=1, limit=99),
            1,
        )
        self.assertEqual(
            get_prev_workspace([ws1_empty], ws1_empty, [ws1_empty], base=1, limit=99),
            1,
        )

    def test_get_next_workspace_wraps_when_last_is_empty(self):
        w1 = make_window(1, "term")
        ws1 = make_workspace("1", [w1])
        ws2 = make_workspace("2", [])
        self.assertEqual(get_next_workspace([ws1, ws2], ws2, [ws1, ws2]), 1)

    def test_sorted_and_next_with_non_numeric_workspace(self):
        w1 = make_window(1, "android")
        ws1 = make_workspace("1", [w1])
        ws_waydroid = make_workspace("waydroid", [w1])
        ordered = _sorted_workspaces([ws_waydroid, ws1])
        self.assertEqual([w.name for w in ordered], ["1", "waydroid"])
        self.assertEqual(get_next_workspace(ordered, ws1, ordered), 2)
        self.assertEqual(get_prev_workspace(ordered, ws_waydroid, ordered), 1)
        self.assertEqual(get_next_workspace(ordered, ws_waydroid, ordered), 2)

    def test_get_output_single_and_multi(self):
        edp1 = make_output("eDP-1", 0, 0)
        dp1 = make_output("DP-1", 1920, 0)

        self.assertEqual(get_output("next", [edp1], edp1), "eDP-1")
        self.assertEqual(get_output("prev", [edp1], edp1), "eDP-1")
        self.assertEqual(get_output("next", [edp1, dp1], edp1), "DP-1")
        self.assertEqual(get_output("prev", [edp1, dp1], edp1), "DP-1")
        self.assertEqual(focus_output("previous", [edp1, dp1], dp1), "eDP-1")

        with self.assertRaises(TypeError):
            get_output(None, [edp1, dp1], edp1)
        with self.assertRaises(ValueError):
            get_output("invalid", [edp1, dp1], edp1)

    def test_cycle_window_ignores_split_containers(self):
        w1 = make_window(10, "Firefox")
        w2 = make_window(20, "Alacritty")
        split = make_window(99, "", pid=None, app_id=None, window=None, nodes=[w1, w2])

        self.assertEqual(_cycle_window(w1, [split, w1, w2], step=1), (20, "Alacritty"))
        self.assertEqual(_cycle_window(w1, [split, w1, w2], step=-1), (20, "Alacritty"))
        self.assertIsNone(focus_window("next", w1, [split]))

    def test_focus_workspace_invalid_direction(self):
        ws1 = make_workspace("1", [])
        with self.assertRaises(ValueError):
            focus_workspace("invalid", [ws1], ws1)

    def test_get_focused_output_none_fallback(self):
        edp1 = make_output("eDP-1", 0, 0)
        root = SimpleNamespace(nodes=[edp1], find_focused=lambda: None)
        self.assertIs(get_focused_output(root), edp1)

    def test_get_all_workspaces_sorted(self):
        ws8 = make_workspace("8", [])
        ws4 = make_workspace("4", [])
        ws101 = make_workspace("101", [])
        edp1 = make_output("eDP-1", 0, 0, [ws8, ws4])
        dp1 = make_output("DP-1", 1920, 0, [ws101])
        root = SimpleNamespace(nodes=[dp1, edp1])

        all_ws = get_all_workspaces(root)
        self.assertEqual(list(all_ws.keys()), ["eDP-1", "DP-1"])
        self.assertEqual([w.name for w in all_ws["eDP-1"]], ["4", "8"])
        self.assertEqual([w.name for w in all_ws["DP-1"]], ["101"])


class TestSwayWMCtlAndCli(unittest.TestCase):
    def _build_mock_tree(self):
        win = make_window(42, "Editor")
        ws8 = make_workspace("8", [win])
        win.workspace = lambda: ws8
        win.parent = ws8
        ws101 = make_workspace("101", [])

        edp1 = make_output("eDP-1", 0, 0, [ws8])
        dp1 = make_output("DP-1", 1920, 0, [ws101])
        root = SimpleNamespace(
            nodes=[edp1, dp1],
            find_focused=lambda: win,
            descendants=lambda: [edp1, ws8, win, dp1, ws101],
        )
        return root

    def test_move_window_to_output_commands(self):
        root = self._build_mock_tree()
        conn = MagicMock()
        conn.get_tree.return_value = root

        with patch("swaywmctl.app.i3ipc.Connection", return_value=conn):
            ctl = SwayWMCtl()
            ctl.move_window_to_output("next", focus=False)
            conn.command.assert_called_with('move container to output "DP-1"')

            ctl.move_window_to_output("next", focus=True)
            conn.command.assert_called_with(
                'move container to output "DP-1", [con_id=42] focus'
            )

    def test_move_window_from_ws8_to_next_stays_on_primary_output(self):
        root = self._build_mock_tree()
        conn = MagicMock()
        conn.get_tree.return_value = root

        with patch("swaywmctl.app.i3ipc.Connection", return_value=conn):
            ctl = SwayWMCtl()
            ctl.move_window_to_workspace("next", focus=True)
            conn.command.assert_called_with(
                "move container to workspace number 9, workspace number 9"
            )

    def test_cli_requires_direction_for_move_window_to_output(self):
        runner = CliRunner()
        res = runner.invoke(swaywmctl, ["move-window-to-output", "--no-focus"])
        self.assertNotEqual(res.exit_code, 0)
        self.assertIn("--direction", res.output)

    def test_focus_and_move_workspace_by_number_shows_tooltips(self):
        root = self._build_mock_tree()
        conn = MagicMock()
        conn.get_tree.return_value = root

        runner = CliRunner()
        with (
            patch("swaywmctl.app.i3ipc.Connection", return_value=conn),
            patch("swaywmctl.cli.tooltips") as mock_tooltips,
        ):
            res1 = runner.invoke(swaywmctl, ["focus-workspace", "--number", "101"])
            self.assertEqual(res1.exit_code, 0, res1.output)
            conn.command.assert_called_with("workspace number 101")
            mock_tooltips.assert_called_once()

            mock_tooltips.reset_mock()
            res2 = runner.invoke(
                swaywmctl,
                ["move-window-to-workspace", "--number", "102", "--focus"],
            )
            self.assertEqual(res2.exit_code, 0, res2.output)
            conn.command.assert_called_with(
                "move container to workspace number 102, workspace number 102"
            )
            mock_tooltips.assert_called_once()

            res_missing = runner.invoke(swaywmctl, ["focus-workspace"])
            self.assertNotEqual(res_missing.exit_code, 0)

            res_both = runner.invoke(
                swaywmctl,
                ["focus-workspace", "--direction", "next", "--number", "1"],
            )
            self.assertNotEqual(res_both.exit_code, 0)


if __name__ == "__main__":
    unittest.main()
