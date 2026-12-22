# CLI Task Manager

A command-line task manager with due dates and filters, saved in a JSON file.

## Install

```
git clone https://github.com/GOWSHICKS31/CLI-Task-Manager.git
cd CLI-Task-Manager
python -m pip install .
```

## Usage

```
tasks add "Submit assignment" --due 2027-01-05
tasks list
tasks list --status todo
tasks list --due-before 2027-01-10
tasks list --overdue
tasks done 1
tasks delete 1
tasks --help
```

If the `tasks` command is not found, use `python -m task_manager` instead, for example `python -m task_manager list`.

Tasks are saved in `.tasks.json` in your home folder. Use `--file` before the command to choose another file.

## Tests

```
python -m pip install pytest
python -m pytest
```
