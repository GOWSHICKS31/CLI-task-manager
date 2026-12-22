from task_manager import add_task, filter_tasks, main


def test_add_gives_new_ids():
    tasks = []
    add_task(tasks, "First")
    add_task(tasks, "Second")
    assert [t["id"] for t in tasks] == [1, 2]


def test_filter_by_status_and_due_date():
    tasks = []
    add_task(tasks, "Early", "2027-01-01")
    add_task(tasks, "Late", "2027-02-01")
    tasks[1]["status"] = "done"
    assert [t["title"] for t in filter_tasks(tasks, status="done")] == ["Late"]
    assert [t["title"] for t in filter_tasks(tasks, due_before="2027-01-15")] == ["Early"]


def test_overdue():
    tasks = []
    add_task(tasks, "Old", "2026-01-01")
    add_task(tasks, "Future", "2030-01-01")
    found = filter_tasks(tasks, overdue=True, today="2027-01-01")
    assert [t["title"] for t in found] == ["Old"]


def test_commands_save_to_file(tmp_path, capsys):
    path = str(tmp_path / "tasks.json")
    assert main(["--file", path, "add", "Study"]) == 0
    assert main(["--file", path, "done", "1"]) == 0
    assert main(["--file", path, "list", "--status", "done"]) == 0
    assert "Study" in capsys.readouterr().out


def test_unknown_id_is_an_error(tmp_path):
    assert main(["--file", str(tmp_path / "tasks.json"), "delete", "9"]) == 1
