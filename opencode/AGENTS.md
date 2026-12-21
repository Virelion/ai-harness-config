# Global instructions

- Do not run `git push` or any command that publishes changes to a remote.
- Do not run `git commit`, `git merge`, `git rebase`, or other commands that finalize or rewrite history unless the user explicitly asks.
- Leave code changes uncommitted and ready for review unless the user explicitly asks otherwise.
- When using shell `sed`, only use the read-only printing form (`sed -n ...`). Do not use in-place or other modifying `sed` forms; prefer the Read/Edit tools for file changes.
