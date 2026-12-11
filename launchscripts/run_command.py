"""Run command / Run command in terminal: ask for a command line (with history),
expand the placeholders, then run it in the background or in a new console."""
import subprocess
import threading
from subprocess import run, PIPE
from fman import DirectoryPaneCommand, show_status_message, show_input, log
from fman.url import as_human_readable
from .command_line import (
    EXIT_CODE_FAILED_MESSAGE,
    FINISHED_MESSAGE,
    LOCAL_ONLY_MESSAGE,
    RUNNING_MESSAGE,
    START_FAILED_MESSAGE,
    add_to_history,
    expand_placeholders,
    history_matches,
    is_local,
    needs_other_dir,
)
from .script_vars import _GetScriptVars, _SaveScriptVars


def _ask_command(title):
    scriptVars = _GetScriptVars()
    history = scriptVars.get('command_line_history', [])
    command = show_input(
        title,
        get_completions=lambda text: history_matches(history, text),
    )
    if command is None or not command.strip():
        return None
    scriptVars['command_line_history'] = add_to_history(history, command)
    _SaveScriptVars(scriptVars)
    return command


def _expand_for_pane(pane, command):
    if not is_local(pane.get_path()):
        show_status_message(LOCAL_ONLY_MESSAGE, 5)
        return None
    other_dir = None
    if needs_other_dir(command):
        others = [p for p in pane.window.get_panes() if p is not pane]
        if not others or not is_local(others[0].get_path()):
            show_status_message(LOCAL_ONLY_MESSAGE, 5)
            return None
        other_dir = as_human_readable(others[0].get_path())
    cursor_url = pane.get_file_under_cursor()
    cursor_file = as_human_readable(cursor_url) if cursor_url else None
    selected = [as_human_readable(url) for url in pane.get_selected_files()]
    current_dir = as_human_readable(pane.get_path())
    expanded = expand_placeholders(
        command, cursor_file, selected, current_dir, other_dir
    )
    return expanded, current_dir


def _ask_and_expand(pane, title):
    command = _ask_command(title)
    return command and _expand_for_pane(pane, command)


def _run_in_background(command, cwd):
    log('$ ' + command, '  (in ' + cwd + ')')
    try:
        result = run(
            command,
            shell=True,
            cwd=cwd,
            stdout=PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            encoding='oem',
            errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
    except OSError as e:
        log('could not start:', e)
        show_status_message(START_FAILED_MESSAGE % command, 10)
        return
    if result.stdout:
        log(result.stdout.rstrip('\n'))
    log('exit code', result.returncode)
    if result.returncode == 0:
        show_status_message(FINISHED_MESSAGE % command, 5)
    else:
        show_status_message(EXIT_CODE_FAILED_MESSAGE % (result.returncode, command), 10)


class RunCommand(DirectoryPaneCommand):
    def __call__(self) -> None:
        expanded = _ask_and_expand(self.pane, 'Run command (in the background)')
        if not expanded:
            return
        command_line, current_dir = expanded
        show_status_message(RUNNING_MESSAGE % command_line)
        threading.Thread(target=_run_in_background, args=(command_line, current_dir),
                         daemon=True).start()


class RunCommandInTerminal(DirectoryPaneCommand):
    def __call__(self) -> None:
        expanded = _ask_and_expand(self.pane, 'Run command in terminal')
        if not expanded:
            return
        command_line, current_dir = expanded
        # Same reason as LaunchScript: a fresh console lands in the default
        # terminal app.
        subprocess.Popen('cmd /k ' + command_line, cwd=current_dir,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
