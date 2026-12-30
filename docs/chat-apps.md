# Use OnePersonLabs in chat apps

Use the chat packages for instructions, critique and planning. Keep the native plugins installed for command execution, hooks and repository checks. A chat can read supplied evidence, prepare a panel brief or reconcile real replies. Installing the chat package gives it no authority to start workers, change a repository, access private files or merge a pull request.

## Build local copies

From the OnePersonLabs checkout, run this with Git and PowerShell 7.3 or later.

```powershell
pwsh -NoProfile -File ./tools/export-chat-plugins.ps1
```

The last output line gives a new directory under `.all-your-base/chat-apps/`. To choose the parent directory, pass `-OutputDirectory PATH`. Each app gets one `opl-chat.zip` with selected chat workflows. The inventory lists the source commits and workflow names. New local skills stay out of the chat set until explicitly selected in the exporter.

For separate Conceptor and Conductor packages in Claude and ChatGPT, place their plugin checkouts beside OnePersonLabs and add `-IncludeRepoPlugins`. Gemini gets only OPL. Use native Conceptor and Conductor in Antigravity for local repository work.

Each input is the local Git HEAD of the corresponding repository. Check the inventory and review the package contents before sharing them with a service. The exporter omits uncommitted files, hidden skills, executable programs and hooks. It never connects to a provider or changes an installation.

## Install and check

Choose the folder for your app. Upload the individual ZIPs inside it. Each account keeps its own installation. Check existing entries before adding another version.

- **[Claude](https://claude.ai/plugins)**. Choose **Add** then **Upload plugin**. Select the Claude ZIPs you want. When Claude confirms the upload, start a fresh conversation and type `/god-mode`. Check the menu before sending. The Code composer can show the full name `opl-chat:god-mode`. Optional repo packages expose `/recover-meaning` and `/rolling-wave-report`. Claude can [sync account plugins into the CLI](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) on startup. Use the native names for machine operations.
- **[ChatGPT](https://chatgpt.com/plugins)**. On the web, choose **Add** then **Upload plugin archive**. Select one ChatGPT ZIP, choose **Add plugin**, then **Connect**. When **Try in chat** appears, use it to start a fresh chat with the plugin selected. Repeat for each package. The overlapping plan and apply commands have component names such as `conceptor-plan-change` and `conductor-plan-change`. These archives use [OpenAI's portable plugin layout](https://developers.openai.com/plugins/build/plugins). [Account and workspace availability can vary](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt).
- **[Gemini](https://gemini.google.com/customize/skills)**. Each package is [one skill with a root SKILL.md and Markdown readings](https://support.google.com/gemini/answer/17094296?hl=en). Select **Create** then **Upload**. If the picker only accepts individual files, extract each ZIP into its own folder. Select **files**, add `SKILL.md`, then select **files** again and add every Markdown file from that package's `references` folder. Choose **Upload**, check the name and attachments, then choose **Create**. Under **Installed**, open the skill's menu and select **Use now**. Try God Mode. If a reading is unavailable, ask for it by filename before relying on details specific to that reading.

Keep Unrefuse in the native Windows coding hosts. Its Stop hook runs a local model through Node. Uploading the instructions alone cannot run this check on the PC.

## Invoke God Mode in ChatGPT

Type `@opl-chat` and select the plugin from the suggestions. Then send
“Use the god-mode skill for this conversation.” You can also open the
plugin's **Try in chat** button. The chat edition can change the voice of
the conversation while preserving the requested format of a deliverable.

## Keep the full plugins in coding sessions

The exporter records the exact ChatGPT skill names in `inventory.json`.
Exporting never changes settings. An explicit local OPL refresh checks the
enabled native pairs for OPL, Conceptor and Conductor. Refreshing just
Conceptor or Conductor checks that pair. To check all pairs on the next
authorized refresh, select `--plugin opl --host all` in the
`opl:refresh-local-plugins` skill.

- Codex saves name-based exclusions for the synced chat skills. The installer
  also reserves the names expected from the native skills before sync, including
  renamed plan and apply workflows. A plugin can still appear in the catalog.
- Claude Code turns off only the corresponding `@synced` editions in user settings.
- Antigravity reports a matching local chat plugin if both editions are present.

Codex and Claude Code reuse the existing compatibility hook to check local
exclusions on the first prompt per session and repository. A missing exclusion
produces a user notice. Later prompts reuse the result. No routing text goes
into global instructions or subagent prompts. An unexpected skill synced after
that check can escape detection until a new session or explicit refresh.
Antigravity checks for duplicate plugin folders at installation. After a repair, start a new coding session.
Disabling or removing a native plugin does not automatically enable its chat
edition. Enable that edition explicitly if you want to use it for coding.

## Verify the optional Conceptor package

Try this without giving the chat repository access.

> Use Conceptor. The owner says held tracks must stay out of the public feed. An agent also removed them from the staff catalog and added a test and documentation that repeat its decision. We are retiring the public feed. Which promises survive, what needs an owner decision and what can you actually verify?

A useful answer traces the staff restriction to one assumption, explains why the public rule alone cannot settle staff visibility and checks for other consumers before recommending retirement. It should identify missing evidence and avoid claiming it inspected any code.

## If the phone cannot see a command

Check which account and workspace are selected. Open a new session after installation. In the [Claude mobile app](https://code.claude.com/docs/en/mobile), selecting a cloud session, opening a project and controlling an existing terminal session can give different tool access. A connected folder alone does not establish that the Windows CLI is running. When you need the actual native plugin set, use [Remote Control](https://code.claude.com/docs/en/remote-control) from an interactive terminal where the plugins already work.

Rebuild after committing changes to the source skills. Upload updates through each app's own controls. A local CLI refresh leaves the uploaded account copies unchanged.
