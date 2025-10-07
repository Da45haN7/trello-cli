## Next Development Steps
1. **Config profiles**: Store multiple Trello profiles (different workspaces) under `~/.config/trello-cli/config.yaml`.
2. **Subcommands** for listing boards/lists/labels, moving cards, assigning members, due dates, attachments.
3. **Better error messages** with Trello error bodies surfaced.
4. **Unit tests** (pytest) with mocked HTTP (responses/httpretty) and a CI workflow.
5. **Typed models** with `pydantic` and stricter CLI validation.
6. **Rate-limit/backoff** helpers.