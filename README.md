# OnePersonLabs

OnePersonLabs gives Codex and Claude Code reusable skills, shared instructions, and hooks for
investigating problems, making engineering decisions, collaborating with people,
and delivering checked changes.

**To use the plugin, start with the [plugin README](plugins/opl/README.md)**
for installation, a first useful request, and the user guides. Those guides ship
with the plugin and cover everyday work, configuration, and recovery.

For Claude, ChatGPT and Gemini, see [Build and use the chat packages](docs/chat-apps.md).

## Develop the plugin

This repository owns the source, development tools, and verification. Read
[AGENTS.md](AGENTS.md), then follow [Contributing](docs/contributing.md) to set up
the checkout, change source, and verify the installed package. Publishing and
refreshing active installations are separate delivery steps.

| Location | Owns |
| --- | --- |
| [`plugins/opl/`](plugins/opl/) | Shipping skills, instructions, hooks, scripts, profiles, and user documentation. |
| [`docs/`](docs/contributing.md) | Contributor guidance. |
| [`tools/`](tools/) and [`tests/`](tests/) | Repository drivers, checks, and fixtures; these do not ship. |

OnePersonLabs is [MIT licensed](LICENSE). Bundled third-party code retains its own notices.
