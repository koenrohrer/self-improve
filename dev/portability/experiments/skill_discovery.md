# Discovery without a turn

Use [VS Code's harness table](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference),
[Codex skills](https://developers.openai.com/codex/skills/) and
[app-server](https://developers.openai.com/codex/app-server/). Test the installed
Linux Codex client only. Use two temporary sibling Git repositories, a new
home and config, a rejecting loopback provider, and inert synthetic skills.
Never send a thread, turn or invocation. No model experiment or install.

In one app-server process use skills/list with forceReload. Require no
fixture initially, then exactly the expected enabled .agents/skills names,
paths, descriptions and scopes (repo A only, personal across A and B), then
none following removal. Reject listing errors or provider POSTs. Include
Copilot's .github/skills and ~/.copilot/skills as descriptive controls.
Record any overlap before assuming two copies can coexist. Use explicit-only
metadata for each format. Discovery alone cannot verify invocation policy,
menu visibility, editor discovery, hook execution or recall. A failure keeps
that layout unverified. Repeat on the isolated editor before packaging.
