"""Pure helpers for the run-command palette entries; no fman import \
so tests run outside fman."""
import re
from typing import List, Optional, Sequence

HISTORY_LIMIT = 50
LOCAL_ONLY_MESSAGE = 'Run command works on local folders only.'
SEE_CONSOLE = ' - see Show console'
RUNNING_MESSAGE = 'Running: %s'
FINISHED_MESSAGE = 'Finished: %s'
START_FAILED_MESSAGE = 'Failed to start: %s' + SEE_CONSOLE
EXIT_CODE_FAILED_MESSAGE = 'Failed (exit code %d): %s' + SEE_CONSOLE
OTHER_PLACEHOLDER = '{other}'
# One pass, so a path inserted for one placeholder is never expanded again by another.
PLACEHOLDER_PATTERN = re.compile(r'\{files\}|\{file\}|\{dir\}|\{other\}|\$(\d+)')


def _quote(path: str) -> str:
    return '"' + path + '"'


def expand_placeholders(
    command: str,
    cursor_file: Optional[str],
    selected_files: Sequence[str],
    current_dir: str,
    other_dir: Optional[str],
) -> str:
    files = list(selected_files) or ([cursor_file] if cursor_file else [])
    values = {
        '{files}': ' '.join(_quote(f) for f in files),
        '{file}': _quote(cursor_file or ''),
        '{dir}': _quote(current_dir),
    }
    if other_dir is not None:
        values[OTHER_PLACEHOLDER] = _quote(other_dir)

    def replace(match: 're.Match[str]') -> str:
        number = match.group(1)
        if number is None:
            return values.get(match.group(0), match.group(0))
        index = int(number)
        if 1 <= index <= len(selected_files):
            return _quote(selected_files[index - 1])
        return match.group(0)

    return PLACEHOLDER_PATTERN.sub(replace, command)


def needs_other_dir(command: str) -> bool:
    return OTHER_PLACEHOLDER in command


def add_to_history(
    history: Sequence[str], command: str, limit: int = HISTORY_LIMIT
) -> List[str]:
    rest = [entry for entry in history if entry.strip() and entry != command]
    return ([command] + rest)[:limit]


def history_matches(history: Sequence[str], text: str) -> List[str]:
    terms = text.lower().split()
    return [entry for entry in history if all(term in entry.lower() for term in terms)]


def is_local(url: str) -> bool:
    return url.startswith('file://')
