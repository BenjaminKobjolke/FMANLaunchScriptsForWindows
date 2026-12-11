#
# Load the libraries that are used in these commands.
#
import subprocess
from core.quicksearch_matchers import contains_chars
from fman import (
    DirectoryPaneCommand,
    show_quicksearch,
    QuicksearchItem,
    show_status_message,
    clear_status_message,
    show_alert,
)
# Redundant aliases mark explicit re-exports: fman registers commands found here.
from .run_command import RunCommand as RunCommand
from .run_command import RunCommandInTerminal as RunCommandInTerminal
from .script_editing import CreateScript as CreateScript
from .script_editing import EditScript as EditScript
from .npm_script import LaunchNpmScript as LaunchNpmScript
from .script_vars import _GetScriptVars, _SaveScriptVars
import os
from fman.url import as_human_readable
from fman.url import as_url
from subprocess import run

#
# Function:    GoToScriptsDir
#
# Description: This class performs the operation of going
#              to the scripts directory.
#
class GoToScriptsDir(DirectoryPaneCommand):
    #
    # This directory command is for showing the scripts
    # directory in the current Directory Pane.
    #
    def __call__(self):
        scriptDir = _GetScriptVars()
        self.pane.set_path(as_url(os.path.expanduser(scriptDir['directory'] + os.sep)))

#
# Function:   SetShellScript
#
# Description: This function sets the path to the users
#              shell script or initializing the shell.
#
'''
class SetShellScript(DirectoryPaneCommand):
    def __call__(self):
        scriptVars = _GetScriptVars()
        shellFile, status = show_prompt("What is your shell script?")
        shellFile = os.path.expanduser(shellFile)
        if not os.path.isfile(shellFile):
            show_alert("Not a real file.")
        else:
            scriptVars['local_shell'] = shellFile
            _SaveScriptVars(scriptVars)
'''
#
# Function:   SetShowOutput
#
# Description: This function sets the flag to show
#              the output of the script.
#
'''
class SetShowOutput(DirectoryPaneCommand):
    def __call__(self):
        scriptVars = _GetScriptVars()
        scriptVars['show_output'] = True
        _SaveScriptVars(scriptVars)
'''
#
# Function:   SetNotShowOutput
#
# Description: This function sets the flag to not show
#              the output of the script.
#
'''
class SetNotShowOutput(DirectoryPaneCommand):
    def __call__(self):
        scriptVars = _GetScriptVars()
        scriptVars['show_output'] = False
        _SaveScriptVars(scriptVars)
'''
#
# Function:   SetTheScriptsDirectory(DirectoryPaneCommand)
#
# Description: This class performs the function of
#              setting the Scripts Directory location.
#
class SetTheScriptsDirectory(DirectoryPaneCommand):
    #
    # This directory command is for setting the
    # Scripts Directory location.
    #
    def __call__(self):
        show_status_message('Setting the Scripts Directory')
        selected_files = self.pane.get_selected_files()
        if len(selected_files) >= 1 or (
            len(selected_files) == 0 and self.get_chosen_files()
        ):
            if len(selected_files) == 0 and self.get_chosen_files():
                selected_files.append(self.get_chosen_files()[0])
            dirName = as_human_readable(selected_files[0])
            if os.path.isfile(dirName):
                #
                # It's a file, not a directory. Get the directory
                # name for this file's parent directory.
                #
                dirName = os.path.dirname(dirName)
            scriptDir = _GetScriptVars()
            scriptDir['directory'] = dirName
            _SaveScriptVars(scriptDir)
        else:
            show_alert("Directory not selected.")
        clear_status_message()

#
# Function:    LaunchScript
#
# Description: This class performs the function of
#              launching a script from the scripts
#              directory.
#
class LaunchScript(DirectoryPaneCommand):
    #
    # This directory command is for launching
    # a selected script.
    #
    def __call__(self):
        show_status_message('Launching a Script...')

        # Get the variables for this plugin
        scriptVars = _GetScriptVars()

        # Use standard show_quicksearch without additional parameters
        result = show_quicksearch(self._suggest_script)

        if result:
            #
            # Launch the script given. Show the output.
            #
            query, script = result

            # Check if this is our special "last used script" entry
            if script.startswith("000 - last used script - "):
                # Extract the actual script name
                script = script[len("000 - last used script - "):]

            # Save the selected script as the last used script
            scriptVars['last_used_script'] = script
            _SaveScriptVars(scriptVars)

            #
            # Run the script.
            #


            comm = [scriptVars['directory'] + "/" + script]
            #files = self.get_chosen_files()
            files = self.pane.get_selected_files()

            if len(files) >= 1:
                for file in files:
                    comm.append(as_human_readable(file))
            else:
                currentDir = as_human_readable(self.pane.get_path())
                comm.append(currentDir)

            #show_alert(comm)
            # this should hide the output but it still shows up for a second
            #Output = run(comm,stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            # Force a fresh console so the OS "Default terminal application"
            # setting hosts it (Windows Terminal). Without this flag the child
            # inherits fman's console, which lands in ConEmu when fman was
            # started from a ConEmu shell.
            run(comm, creationflags=subprocess.CREATE_NEW_CONSOLE)

        clear_status_message()

    def _suggest_script(self, query):
        scripts = ["No scripts are setup."]
        #
        # Get a list of scripts.
        #
        scriptDir = _GetScriptVars()
        scripts = os.listdir(scriptDir['directory'])

        # Get the last used script
        last_used_script = scriptDir.get('last_used_script', "")

        # Create a special entry for the last used script
        if last_used_script and last_used_script in scripts:
            special_entry = "000 - last used script - " + last_used_script

            # If there's no query or the query matches our special entry, suggest it
            # first
            if not query or contains_chars(special_entry.lower(), query.lower()):
                yield QuicksearchItem(special_entry)

        #
        # Suggest other scripts to the user
        #
        for script in scripts:
            scriptName = script.strip()
            if scriptName != "":
                match = False
                if query:
                    match = contains_chars(script.lower(), query.lower())
                else:
                    match = True
                if scriptName[0] == '.' or scriptName[0] == 'L' or scriptName[0] == 'R':
                    match = False
                if match:
                    yield QuicksearchItem(scriptName)
