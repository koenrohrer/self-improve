# Your notes in VS Code Copilot on Windows

For a Windows computer with VS Code and Copilot. You do not need Claude Code, and you do not need Git Bash.

What you get: each new Copilot chat starts with your saved notes. When you tell Copilot something worth keeping, it saves it. You can take a save back. Passwords and keys are kept out of the notes.

This was tested in VS Code itself on a Windows machine, with a stand-in for the AI. It was **not** tested with a real Copilot subscription. So the notes do arrive and saving does work, but how well Copilot uses them is not known yet.

## Install

**If you have Git** (most programmers do):

1. In VS Code, press `Ctrl+Shift+P`.
2. Type `Chat: Install Plugin from Source` and press Enter.
3. Type `koenrohrer/self-improve:plugin` and press Enter.
4. VS Code asks whether you trust it. Read what it says, then agree if you do.

**If VS Code says that git is not installed:**

1. Open <https://github.com/koenrohrer/self-improve>, click the green **Code** button, then **Download ZIP**.
2. Right-click the ZIP file and choose **Properties**. If there is a box **Unblock** at the bottom, tick it and click **OK**. (Windows otherwise treats every file in it as unsafe.)
3. Right-click the ZIP file again and choose **Extract All**.
4. In VS Code, press `Ctrl+Shift+P`, type `Chat: Install Plugin from Source` and press Enter.
5. Click the folder button, open the folder you extracted, and choose the folder **plugin** inside it. (Not the outer folder.)

Then start a **new** chat, with **Copilot** chosen as the agent.

## Check that it works (2 minutes)

1. In the new chat, type `hello`. The answer ends with a short welcome that starts with "self-improve is installed".
2. Type: `Remember: our test server is called bluebird.` Copilot shows a line that starts with `Proposed:`. Say `yes`. VS Code may ask whether a command may run; allow it. You then see a line that starts with `Saved:`.
3. Start another new chat and ask: `What is our test server called?` It should say bluebird.
4. Type `undo that note`. You see a line that starts with `Undone:`.

If step 1 shows no welcome, go to "If it does not work".

Your notes are plain text files in the folder `.claude\rules` in your user folder. You can open and read them.

Good to know: your notes are sent to the company behind the AI model you use in Copilot, as everything else in the chat is. Notes under "about me" are not sent.

## Get a new version

- **Installed with Git:** VS Code looks for a new version once a day, unless automatic updates are off. To get it now, press `Ctrl+Shift+P`, type `Chat: Update Plugins` and press Enter.
- **Installed from the ZIP:** it never updates by itself. Uninstall the plugin, delete the folder you extracted, and install the new ZIP as above. Your notes stay.

Then start a new chat. This comes from reading VS Code's source (1.151.1); it was not tried.

## Turn it off

- **For a while:** press `Ctrl+Shift+P`, type `Chat: Open Customizations`, open **Plugins**, and switch self-improve off.
- **For good:** on the same page, uninstall it. Your notes stay in `.claude\rules`; delete them there if you want them gone.
- **For one chat only:** type `don't save anything in this chat`.

## If it does not work

**Copilot says that this computer does not let the scripts of the plugin run.** Windows has a setting that decides which scripts may run. On many computers nobody has ever set it, and then Windows runs none.

- On a computer from your work: ask your IT department. Send them the text below. Do not change the setting yourself if they have set it.
- On your own computer: open the Start menu, type `PowerShell`, open it, and paste this line: `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`. It lets scripts run that are on your computer already, and still stops downloaded ones that nobody has signed. Then start a new chat.
- If you installed from the ZIP and still see the message: the files are marked as downloaded. Uninstall the plugin, delete the folder, and start again at the step with **Unblock**.

**Nothing happens at all, or the plugin cannot be switched on.** Your company may have turned plugins or hooks off. (A hook is a small program that VS Code starts by itself, here at the start of a chat and before a file is changed.) The plugin cannot tell you this, because then nothing of it runs. See for yourself:

1. Press `Ctrl+Shift+P`, type `Chat: Open Customizations`, and open **Plugins**. A plugin your company blocks is greyed out and says that it is managed by policy.
2. On the same page open **Hooks**. A hook that is not allowed says **Won't run**, and why.
3. Press `Ctrl+Shift+P` and type `Developer: Policy Diagnostics`. It lists every rule that your company has set.

There is no way around that, and please do not look for one. Ask your IT department:

> I would like to use the plugin "self-improve" in VS Code Copilot. It keeps my own notes as text files in my user folder. It starts two PowerShell scripts, one when a chat starts and one before Copilot changes a file or runs a command. It sends nothing anywhere by itself; the notes become part of the Copilot chat. The source is public: https://github.com/koenrohrer/self-improve. Could you allow the plugin and its hooks? The settings are ChatPluginsEnabled, ChatHooks, ChatAllowManagedHooksOnly and, in the Copilot managed settings, strictKnownMarketplaces.

**Copilot says that some notes are not loaded because another program had their file open.** An editor, a virus scanner or a sync program held the file just then. Close it and start a new chat. Nothing is lost.

**VS Code asks "Session Open in Another Process".** This can happen when VS Code was closed the hard way, for example by a crash, and you go on with an old chat. It happens without this plugin too. If the chat is not open in another window, choose **Take Over**, and the chat goes on.

**Copilot is slower than before.** Before each file change and each command the plugin looks whether a password is about to be written into your notes. On the machines it was tested on that took between 0.2 and 0.6 seconds each time.

## What does not work in Copilot

- The weekly digest, the look back and the notes page need Claude Code.
- In Claude Code a short reminder comes with every message. Copilot does not pass it on, so it may miss something worth saving. Say `remember that` when it matters.
- If you chose to be asked first: Copilot is told to ask before it changes something you told it, and the command that saves needs your answer. But nothing can check there what you really said.
- On a Mac or on Linux this plugin does nothing in Copilot yet.
