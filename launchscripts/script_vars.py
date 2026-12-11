"""Load and save the plugin settings through fman's JSON store."""
import os
from fman import save_json, load_json


#
# Function:       _GetScriptVars
#
# Description:    This function gets the variables for this
#                 plugin.
#
def _GetScriptVars():
    #
    # Get the scripts directory.
    #
    scriptVars = load_json("LaunchScriptWindows.json")
    if scriptVars is None:
        scriptVars = dict()
        scriptVars['show_output'] = True
        scriptVars['directory'] = os.path.expanduser('~/bin')
        scriptVars['local_shell'] = os.path.expanduser('~/.bashrc')
        scriptVars['last_used_script'] = ""
        #scriptVars['command_line_history'] = ['ls -la']
        save_json("LaunchScriptWindows.json", scriptVars)
    elif 'last_used_script' not in scriptVars:
        scriptVars['last_used_script'] = ""
        save_json("LaunchScriptWindows.json", scriptVars)
    return(scriptVars)

#
# Function:    _SaveScriptVars
#
# Description: This function saves a new set of variables
#              for this plugin.
#
def _SaveScriptVars(scriptVars):
    save_json("LaunchScriptWindows.json", scriptVars)
