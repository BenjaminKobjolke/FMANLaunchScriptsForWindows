"""Unit tests for the fman-free helpers behind the run-command palette entries."""
import os
import sys
import unittest

# The package __init__ imports fman, so load the fman-free module straight
# from its folder.
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'launchscripts'
    ),
)

from command_line import (  # noqa: E402
    add_to_history,
    expand_placeholders,
    history_matches,
    is_local,
    needs_other_dir,
)


def expand(
    command, cursor='C:\\a\\x.txt', selected=None, current='C:\\a', other='D:\\b'
):
    return expand_placeholders(command, cursor, selected or [], current, other)


class ExpandPlaceholdersTest(unittest.TestCase):
    def test_file_is_cursor_file_quoted(self):
        self.assertEqual(expand('type {file}'), 'type "C:\\a\\x.txt"')

    def test_file_without_cursor_file_is_empty_quotes(self):
        self.assertEqual(expand('type {file}', cursor=None), 'type ""')

    def test_files_uses_selection(self):
        self.assertEqual(
            expand('dir {files}', selected=['C:\\a\\1', 'C:\\a\\2']),
            'dir "C:\\a\\1" "C:\\a\\2"',
        )

    def test_files_falls_back_to_cursor_file(self):
        self.assertEqual(expand('dir {files}'), 'dir "C:\\a\\x.txt"')

    def test_files_empty_without_selection_and_cursor(self):
        self.assertEqual(expand('dir {files}', cursor=None), 'dir ')

    def test_dir_and_other(self):
        self.assertEqual(expand('copy {dir} {other}'), 'copy "C:\\a" "D:\\b"')

    def test_other_left_alone_without_other_dir(self):
        self.assertEqual(expand('echo {other}', other=None), 'echo {other}')

    def test_numbered_files(self):
        self.assertEqual(
            expand('fc $1 $2', selected=['C:\\1', 'C:\\2']), 'fc "C:\\1" "C:\\2"'
        )

    def test_dollar_ten_not_eaten_by_dollar_one(self):
        selected = ['C:\\f%d' % i for i in range(1, 11)]
        self.assertEqual(expand('x $10 $1', selected=selected), 'x "C:\\f10" "C:\\f1"')

    def test_inserted_path_not_expanded_again(self):
        self.assertEqual(
            expand('x $1 $2', selected=['C:\\a', 'C:\\b\\$1.txt']),
            'x "C:\\a" "C:\\b\\$1.txt"',
        )

    def test_placeholder_in_file_name_not_expanded_again(self):
        self.assertEqual(
            expand('x {file}', cursor='C:\\{dir}.txt'), 'x "C:\\{dir}.txt"'
        )

    def test_number_past_selection_left_alone(self):
        self.assertEqual(expand('x $10', selected=['C:\\1']), 'x $10')

    def test_no_placeholder_unchanged(self):
        self.assertEqual(expand('git status'), 'git status')

    def test_paths_with_spaces_quoted(self):
        self.assertEqual(
            expand('type {file}', cursor='C:\\My Files\\a b.txt'),
            'type "C:\\My Files\\a b.txt"',
        )

    def test_needs_other_dir(self):
        self.assertTrue(needs_other_dir('copy {files} {other}'))
        self.assertFalse(needs_other_dir('dir {dir}'))


class HistoryTest(unittest.TestCase):
    def test_new_command_goes_first(self):
        self.assertEqual(add_to_history(['a', 'b'], 'c'), ['c', 'a', 'b'])

    def test_duplicate_moves_to_front(self):
        self.assertEqual(add_to_history(['a', 'b', 'c'], 'b'), ['b', 'a', 'c'])

    def test_blanks_dropped(self):
        self.assertEqual(add_to_history(['a', ' ', ''], 'b'), ['b', 'a'])

    def test_limit_applied(self):
        self.assertEqual(add_to_history(['a', 'b', 'c'], 'd', limit=2), ['d', 'a'])

    def test_input_list_not_changed(self):
        history = ['a']
        add_to_history(history, 'b')
        self.assertEqual(history, ['a'])


class HistoryMatchesTest(unittest.TestCase):
    HISTORY = ['git status', 'npm run build', 'Git Log']

    def test_case_insensitive(self):
        self.assertEqual(
            history_matches(self.HISTORY, 'GIT'), ['git status', 'Git Log']
        )

    def test_partial_words_any_order(self):
        self.assertEqual(history_matches(self.HISTORY, 'st git'), ['git status'])

    def test_empty_text_returns_all(self):
        self.assertEqual(history_matches(self.HISTORY, '  '), self.HISTORY)


class IsLocalTest(unittest.TestCase):
    def test_file_url_is_local(self):
        self.assertTrue(is_local('file://C:/a'))

    def test_zip_url_is_not_local(self):
        self.assertFalse(is_local('zip://C:/a.zip'))


if __name__ == '__main__':
    unittest.main()
