"""Edit or create a script in the scripts directory."""
import os
from core.quicksearch_matchers import contains_chars
from fman import (
    DirectoryPaneCommand,
    show_prompt,
    show_quicksearch,
    QuicksearchItem,
    show_status_message,
    clear_status_message,
    show_alert,
)
from fman.url import as_url
from .script_vars import _GetScriptVars

#
# Function:    EditScript
#
# Description: This class performs the function of
#              editing a script from the scripts
#              directory.
#
class EditScript(DirectoryPaneCommand):
    #
    # This directory command is for launching
    # a selected script.
    #
    def __call__(self):
        show_status_message('Editing a Script...')
        result = show_quicksearch(self._suggest_script)
        if result:
            #
            # Launch the script given. Show the output.
            #
            query, script = result

            #
            # Get the variables for this plugin
            #
            scriptVars = _GetScriptVars()

            #
            # Edit the script file.
            #
            if self.pane.is_command_visible('open_with_editor'):
                self.pane.run_command(
                    'open_with_editor',
                    {'url': as_url(scriptVars['directory'] + os.sep + script)},
                )
            else:
                show_alert("OpenWithEditor command not found.")
        clear_status_message()

    def _suggest_script(self, query):
        scripts = ["No scripts are setup."]
        #
        # Get a list of scripts.
        #
        scriptDir = _GetScriptVars()
        scripts = os.listdir(scriptDir['directory'])

        #
        # Suggested one to the user and let them pick.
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

#
# Function:    CreateScript
#
# Description: This class performs the function of
#              creating a script and then editing the newly
#              created script from the scripts
#              directory.
#
class CreateScript(DirectoryPaneCommand):
    #
    # This directory command is for launching
    # a selected script.
    #
    def __call__(self):
        show_status_message('Creating a Script...')
        scriptVars = _GetScriptVars()
        script, flags = show_prompt("New Script Name?")
        newScript = scriptVars['directory'] + os.sep + script
        if os.path.isdir(newScript):
            show_alert("This is a directory.")
        else:
            if os.path.isfile(newScript):
                show_alert("Script already exists.")
            else:
                #
                # Create the script file.
                #
                fp = open(newScript,"w+")
                fp.write("@echo off\n")
                fp.write("setlocal enabledelayedexpansion\n\n")
                fp.write("set argCount=0\n")
                fp.write("for %%x in (%*) do (\n")
                fp.write("\tset /A argCount+=1\n")
                fp.write("\tset \"argVec[!argCount!]=%%~x\"\n")
                fp.write(")\n\n")
                fp.write("echo Number of arguments to process: %argCount%\n\n")
                fp.write("for /L %%i in (1,1,%argCount%) do (\n")
                fp.write(
                    "\tREM !argVec[%%i] will either contain all the files or it will "
                    "be just the directory,\n"
                )
                fp.write("\tREM if no files were selected\n")
                fp.write("\techo %%i- \"!argVec[%%i]!\"\n")
                fp.write(")\n\n")
                fp.write("pause")
                fp.close()
                os.chmod(newScript,0o755)

                #
                # Edit the script file.
                #
                if self.pane.is_command_visible('open_with_editor'):
                    self.pane.run_command('open_with_editor',{'url': as_url(newScript)})
        clear_status_message()
