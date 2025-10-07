# Dev Log — Trello CLI (Python)
(Notes I kept along the way to document the sequence of steps I took while tackling the problem.)
- I started by sketching the CLI UX. The main flow is: resolve board → resolve list → resolve labels → create card → attach labels → add comment.
- I wanted a flag combo that feels natural: `--board` or `--board-id`, a required `--list`, optional `--labels` and `--comment`.
- Picked `click` because it’s small and ergonomic; used `requests` to keep HTTP explicit.
- I chose to look up labels by name (case-insensitive) to keep it friendly, but also allow IDs for power users.
- For edge cases, unknown labels are reported but are created automatically with `--create-missing-labels` and also color can be given to these labels using ` --default-label-color red`.
- I added `--dry-run` so I can see exactly what would be used before touching Trello.
- I wrapped the necessary Trello endpoints I needed and verified the response shapes locally.
- If I had more time, I’d add helper subcommands to list boards/lists/labels and unit tests with mocked HTTP.

