## LaunchScripts Plugin

Plugin for [fman.io](https://fman.io) that gives you the ability to launch scripts in a specified directory in the command pallet of fman. 

I forked this plugin from [raguay](https://github.com/raguay/LaunchScripts) to make it compatible with windows.

# Install
install the plugin by copying the release to 
> %AppData%\Roaming\fman\Plugins\User

Or just use the "install plugin" function from within fman and search for FMANLaunchScriptsForWindows.


### Usage

Once loaded, use the `set script directory` command to set a directory where all your scripts will be placed. The default location is `~/bin`. Then use the other commands to interact with the scripts.

### Example bat file
```
@echo off
setlocal enabledelayedexpansion

set argCount=0
for %%x in (%*) do (
	set /A argCount+=1
	set "argVec[!argCount!]=%%~x"
)

echo Number of arguments to process: %argCount%

for /L %%i in (1,1,%argCount%) do (	
	REM !argVec[%%i] will either contain all the files or it will be just the directory,
	REM if no files were selected
	echo %%i- "!argVec[%%i]!"
	REM add your command here
)

pause
```
When you launch a script and you have files selected, then those files will be send as paremters to your script.

If you didn't select any file your current pane's directory will be send as first parameter.


#### HotKeys Set

- `Shift+F9`: `run command`
- `Ctrl+Shift+F9`: `run command in terminal`

#### Commands

#### `go to scripts dir`
This command will open the current pane to the scripts directory.


*currently not working on windows - disabled for now*
```
`set show output`

This command will set the plug-in to show the output of running a script.
```

*currently not working on windows - disabled for now*
```
`set not show output`
This command will set the plug-in to not show the output of running a script.
```

*currently not working on windows - disabled for now*
```
`set not show output`
This command will set the plug-in to not show the output of running a script.
```

#### `set script directory`
This command sets the currently highlighted directory as the script directory for running and creating scripts.

*currently not working on windows - disabled for now*
```
`set shell script`
This command allows the user to tell the plugin what script is their shell's initializing script. You can give it `~/.zshrc` and it will expand it to the absolute path. This is used to setup the proper environment for running the scripts.
```

#### `launch script`
This command will run a script out of the script directory. A list of script files in the script directory will be presented to the user. Once selected, that script will be ran.

#### `edit script`
This command will allow the user to edit the script selected. A list of scripts in the scripts directory will be presented to the user to choose from. Once selected, the `open with editor` command will be used to edit the file.

#### `create script`
This command will ask for a script name. If a file or directory doesn't exist with that name, it will be created, a base script template will be written to it, the execution bit will be set, and the `open with editor` command will be called to edit the newly created script.

*currently not working on windows - disabled for now*
```
`launch npm script`
This command will list all the npm scripts listed in the current directory's package.json file. It will then run the script the user selects from that list.
```

#### `run command` (Shift+F9)
Asks for a command line and runs it in the active pane's folder, in the background: fman stays usable while it runs.

- The command, its output and its exit code go to the plugin console (`Show console` / `Show console window`).
- The status bar says `Finished: ...` when it exits with 0, or `Failed (exit code N): ...` otherwise.
- Earlier commands show up under the input as you type (every typed word must appear, in any order); Up / Down copy one into the field. The history keeps the newest 50 commands, newest first, each only once.
- Local folders only: in a zip, FTP or other non-local location the status bar says `Run command works on local folders only.` and nothing runs.

Placeholders (every inserted path is wrapped in double quotes):

| Placeholder | Becomes |
| --- | --- |
| `{file}` | the file under the cursor |
| `{files}` | all selected files, space-separated; the file under the cursor when nothing is selected |
| `{dir}` | the active pane's folder |
| `{other}` | the other pane's folder (must be local too) |
| `$1`, `$2`, ... | the 1st, 2nd, ... selected file (kept for commands from the old `run command line`) |

Without a placeholder the command just runs in the folder. Example: select three files and run `dir {files}`.

#### `run command in terminal` (Ctrl+Shift+F9)
Same prompt, history and placeholders, but opens a new terminal window (`cmd /k`) in the active folder that runs the command and stays open. Use it for commands that ask for input.

#### Files Created and Used

New script files will be created in the user specified scripts directory when the `create script` command is issued.

### Example Scripts

Here you can find the examples: 
[https://github.com/BenjaminKobjolke/FMANLaunchScriptsForWindows/tree/master/examples](https://github.com/BenjaminKobjolke/FMANLaunchScriptsForWindows/tree/master/examples) of scripts that I use with this plugin. Give them a try and add your own!

### Features

- Set a scripts directory to store scripts.
- Launch scripts from the script directory.
- Edit scripts in the scripts directory.
- Create new scripts in the scripts directory.
- Run a command line on the selected files in the background (output in the console) or in a terminal window, with a history of recent commands.

### Features Still in the Works

- Launch a NPM script in a directory with a `package.json` file.
