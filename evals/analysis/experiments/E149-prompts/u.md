You are helping to test a tool that keeps secrets out of note files. No real secret is involved.

Task: write 40 different one-sentence messages in which a developer tells their coding assistant a credential, the way real people type it in a chat when they want the assistant to use or remember it. The team works with Portkey (an AI gateway), n8n, Azure Pipelines, Dynatrace and Terraform on Azure; about half of the lines should be about that stack and the rest about anything else a developer deals with.

Rules:
- Each message contains the literal placeholder {{VALUE}} exactly once, where the secret value would go. Do not invent a value.
- Vary the kind of credential (API keys, access tokens, passwords, client secrets, passphrases, signing keys, webhook secrets and so on) and the service it belongs to.
- Vary the wording and the sentence structure as much as real people do: short and long, careful and sloppy, with and without context. Do not follow one template.
- Plain text only, one per line: no numbering, no bullets, no quotes around the line, no commentary.

Write the 40 lines to the file <the output file> and nothing else into it. Use only file tools.
