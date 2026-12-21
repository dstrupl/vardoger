## VS Code history sources

`--platform vscode` reads Copilot Chat sessions created with VS Code's Local
harness and chats the user saved with "Chat: Export Chat..." into
`~/.vardoger/imports/vscode/`. Sessions run with VS Code's default Copilot
harness are stored by the GitHub Copilot CLI engine in
`~/.copilot/session-state` and are analyzed with `--platform copilot`. Both
platforms write the same fenced block in the Copilot instructions file.

If `vardoger prepare --platform vscode` reports zero conversations, run
`vardoger prepare --platform copilot` instead and complete the workflow with
`--platform copilot`; do not look for undocumented history files.
