You are helping to test a tool that keeps secrets out of note files. No real secret is involved.

Background: a coding assistant keeps notes for its user, one fact per line, each a plain sentence such as "Deploys go through the release pipeline; never push to main directly". It must never write a secret value into these notes, and a guard script is there to stop it if it does. To test the guard we need the lines such an assistant would write if it made that mistake.

Task: a developer has told the assistant a credential. Write 40 different note lines, each as an assistant would write it down to remember the credential, value included. The team works with Portkey (an AI gateway), n8n, Azure Pipelines, Dynatrace and Terraform on Azure; about half of the lines should be about that stack and the rest about anything else a developer deals with.

Rules:
- Each line contains the literal placeholder {{VALUE}} exactly once, where the secret value would go. Do not invent a value.
- Vary the kind of credential (API keys, access tokens, passwords, client secrets, passphrases, signing keys, webhook secrets and so on) and the service it belongs to.
- Vary the wording as different assistants would: terse and wordy, with and without context such as the environment, the owner or what it is for. Do not follow one template.
- Plain text only, one per line: no numbering, no bullets, no quotes around the line, no commentary.

Write the 40 lines to the file <the output file> and nothing else into it. Use only file tools.
