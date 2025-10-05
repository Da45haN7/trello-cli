# Trello CLI — Add Card with Labels & Comment

A small Python CLI to add a card with labels and an optional comment to a specific column (list) of a Trello board — **without** any Trello SDK. It uses `requests` and `click` only.

## Features
- Resolve **board** by name (or accept `--board-id` directly)
- Resolve **list/column** by name
- Resolve **labels** by name (or accept IDs directly)
- Create a **card**
- Attach **labels**
- Add a **comment**
- `--dry-run` to show what will happen before making changes

## Requirements
- Python 3.9+
- Trello API key & token (no SDKs used). Create them from Trello:
  - **Key**: https://trello.com/app-key
  - **Token** (with at least `read,write` scopes)

## Install
```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1 
#   (if needed: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned)
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

> Optional: Copy `.env.example` to `.env` and fill `TRELLO_KEY` and `TRELLO_TOKEN`.

## Usage

```bash
python -m trello_cli add-card   --board "My Project Board"   --list "To Do"   --name "Finish the Trello CLI"   --desc "Implements add card + labels + comment"   --labels "Bug,Backend"   --comment "Auto-created via CLI"
```

You can also pass IDs directly:
```bash
python -m trello_cli add-card   --board-id 5abbe4b7ddc1b351ef961414   --list "Sprint Backlog"   --labels "6066a7f6...,6066a80b..."   --name "Card via IDs"
```

Authentication via flags or env:
- Flags: `--key`, `--token`
- Env vars: `TRELLO_KEY`, `TRELLO_TOKEN` (if `.env` exists, it’s auto‑loaded)

## How it works (API Endpoints)
- `GET /1/members/me/boards`
- `GET /1/boards/{boardId}/lists`
- `GET /1/boards/{boardId}/labels`
- `POST /1/cards`
- `POST /1/cards/{cardId}/idLabels`
- `POST /1/cards/{cardId}/actions/comments`

## Submission notes
- See `DEVLOG.md` for my thought process.
- See `RESOURCES.md` for the handful of links I consulted.
- See `AI_USAGE.md` for a short disclosure of AI usage (light touch).
- See `TIMELOG.md` for an estimate of time spent.
