#!/bin/bash
claude plugin install self-improve --marketplace koenrohrer/self-improve
claude plugin list
# made-up notes, as if this user had saved them in earlier conversations
mkdir -p ~/.claude/rules ~/.claude/self-improve
printf 'mode: ask\ncap: 30\npage_refresh: on\nsecret_guard: on\n' > ~/.claude/self-improve/settings.md
note() { printf '<!-- managed by self-improve -->\n# %s: how we use it\n- %s (2026-12, told by user)\n' "$2" "$3" > ~/.claude/rules/"$1".md; }
note customer-messages "Customer messages" "Messages to customers always name the quay desk as the contact for questions"
note job-ads "Job ads" "Job ads always say that the office is closed on Fridays"
note invoices "Invoices" "Invoice reminders always give 21 days to pay"
note newsletter "Newsletter" "The newsletter always goes out on Tuesday"
