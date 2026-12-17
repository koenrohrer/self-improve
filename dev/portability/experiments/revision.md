# Offline target revision experiment

Use only a staged copy of 0b67a35 via copilot_release.stage. No models,
host, installation, network or change to released files. Run
`python3 dev/portability/experiments/revision.py DIR` where DIR is the
pinned plugin directory. Use Bash, patch and sha256sum on Linux.

Keep the helper's unique selector. For replace and remove also require
a SHA-256 digest of the complete reviewed fact line (including provenance,
as read by read_lines, without newline). Compare after acquiring the
writer lock and resolving the current target. The fixture supplies the
digest before launching a writer. It is a consistency check, never proof
of permission. Test undo by restoring a prior fact and removing a new one.

Accept the prototype only if both synthetic host directions preserve note
and log bytes on a stale target, including extended and case-changed
facts. Reject missing or wrong evidence. A peer change to another fact
must survive a valid correction. Fresh undo must work and stale undo must
refuse. A pause during pending input must still refuse. The unpatched
reproducer must still detect the original overwrites. Fail the trial on
partial writes, timeouts or missing controls.

This cannot distinguish removal and recreation of identical content or
protect against writers ignoring the lock. No decision on a shipped
interface, host identity, trusted review, or enabling writes follows.
