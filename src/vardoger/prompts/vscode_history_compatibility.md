## Choose the Copilot history source

Choose the platform before the first `vardoger status` command.

- Use `--platform copilot` for GitHub Copilot CLI or VS Code's default
  Copilot harness. Both use the Copilot CLI history in `~/.copilot/session-state`.
- Use `--platform vscode` for VS Code's Local harness or when the user asks to
  analyze chats saved with "Chat: Export Chat..." into `~/.vardoger/imports/vscode/`.

If you cannot tell which history the user wants, ask which source to use.
Keep the chosen platform for every command in the workflow. The examples below
use `vscode`. Substitute `copilot` throughout for Copilot CLI and the default
Copilot harness. Both platforms write the same fenced instructions block.
