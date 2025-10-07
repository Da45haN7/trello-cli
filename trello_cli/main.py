import sys
import os
import json
from typing import List, Optional, Dict, Tuple
import click
import requests
from dotenv import load_dotenv

TRELLO_API = "https://api.trello.com/1"

class TrelloClient:
    def __init__(self, key: str, token: str, session: Optional[requests.Session] = None):
        self.key = key
        self.token = token
        self.s = session or requests.Session()

    def _params(self, extra: Optional[dict] = None) -> dict:
        base = {"key": self.key, "token": self.token}
        if extra:
            base.update(extra)
        return base

    def me_boards(self) -> List[dict]:
        r = self.s.get(f"{TRELLO_API}/members/me/boards", params=self._params({"fields": "name"}))
        r.raise_for_status()
        return r.json()

    def board_lists(self, board_id: str) -> List[dict]:
        r = self.s.get(f"{TRELLO_API}/boards/{board_id}/lists", params=self._params({"cards": "none", "fields": "name"}))
        r.raise_for_status()
        return r.json()

    def board_labels(self, board_id: str) -> List[dict]:
        r = self.s.get(f"{TRELLO_API}/boards/{board_id}/labels", params=self._params({"fields": "name,color"}))
        r.raise_for_status()
        return r.json()

    def create_label(self, board_id: str, name: str, color: Optional[str] = None) -> dict:
        payload = {"idBoard": board_id, "name": name}
        if color:
            payload["color"] = color
        r = self.s.post(f"{TRELLO_API}/labels", params=self._params(payload))
        r.raise_for_status()
        return r.json()

    def create_card(self, list_id: str, name: str, desc: str = "") -> dict:
        payload = {"idList": list_id, "name": name, "desc": desc}
        r = self.s.post(f"{TRELLO_API}/cards", params=self._params(payload))
        r.raise_for_status()
        return r.json()

    def add_label_to_card(self, card_id: str, label_id: str) -> dict:
        r = self.s.post(f"{TRELLO_API}/cards/{card_id}/idLabels", params=self._params({"value": label_id}))
        r.raise_for_status()
        return r.json()

    def add_comment(self, card_id: str, text: str) -> dict:
        r = self.s.post(f"{TRELLO_API}/cards/{card_id}/actions/comments", params=self._params({"text": text}))
        r.raise_for_status()
        return r.json()

def find_board_id(client: TrelloClient, board: Optional[str], board_id: Optional[str]) -> str:
    if board_id:
        return board_id
    if not board:
        raise click.ClickException("Either --board or --board-id is required.")
    boards = client.me_boards()
    for b in boards:
        if b.get("name", "").strip().lower() == board.strip().lower():
            return b["id"]
    raise click.ClickException(f'Board "{board}" not found under your account.')

def find_list_id(client: TrelloClient, board_id: str, list_name: str) -> str:
    lists_ = client.board_lists(board_id)
    for lst in lists_:
        if lst.get("name", "").strip().lower() == list_name.strip().lower():
            return lst["id"]
    candidates = ", ".join([l.get("name") for l in lists_])
    raise click.ClickException(f'List "{list_name}" not found on board. Available: {candidates}')

def resolve_label_ids(client: TrelloClient, board_id: str, labels: List[str]) -> Tuple[List[str], List[str]]:
    if not labels:
        return [], []
    known = client.board_labels(board_id)
    name_to_id = {}
    for lb in known:
        nm = (lb.get("name") or "").strip().lower()
        if nm:
            name_to_id[nm] = lb["id"]
    found_ids, unknown = [], []
    for token in labels:
        tok = token.strip()
        if not tok:
            continue
        if len(tok) >= 20 and tok.isalnum():
            found_ids.append(tok)
        else:
            key = tok.lower()
            if key in name_to_id:
                found_ids.append(name_to_id[key])
            else:
                unknown.append(tok)
    return found_ids, unknown

def _load_auth(ctx, param, value):
    if value:
        return value
    load_dotenv()
    env_map = {"--key": "TRELLO_KEY", "--token": "TRELLO_TOKEN"}
    env_name = env_map.get(param.opts[0])
    val = os.getenv(env_name)
    if not val:
        raise click.ClickException(f"Missing {param.name}. Provide {param.opts[0]} or set {env_name}.")
    return val

@click.group()
def cli():
    """Trello CLI: add cards with labels & comments (no SDK)."""
    pass

@cli.command("add-card")
@click.option("--board", help="Board name (case-insensitive).")
@click.option("--board-id", help="Board ID (skips name lookup).")
@click.option("--list", "list_name", required=True, help="List/column name (case-insensitive).")
@click.option("--name", "card_name", required=True, help="Card title.")
@click.option("--desc", default="", help="Card description.")
@click.option("--labels", default="", help="Comma-separated label names or IDs.")
@click.option("--comment", default="", help="Optional comment to add after creation.")
@click.option("--create-missing-labels", is_flag=True, help="Create any unknown labels on the board.")
@click.option("--default-label-color", default="", help="Color to use for newly created labels (optional).")
@click.option("--key", callback=_load_auth, help="Trello API key (or set TRELLO_KEY).")
@click.option("--token", callback=_load_auth, help="Trello API token (or set TRELLO_TOKEN).")
@click.option("--dry-run", is_flag=True, help="Resolve and print targets without creating.")
def add_card(board, board_id, list_name, card_name, desc, labels, comment, create_missing_labels, default_label_color, key, token, dry_run):
    """Create a card on a Trello board's list, add labels, and an optional comment."""
    client = TrelloClient(key, token)
    b_id = find_board_id(client, board, board_id)
    l_id = find_list_id(client, b_id, list_name)

    label_tokens = [t.strip() for t in labels.split(",")] if labels else []
    label_ids, unknown = resolve_label_ids(client, b_id, label_tokens)

    created_labels = []
    if create_missing_labels and unknown:
        for name in unknown:
            try:
                lbl = client.create_label(b_id, name, default_label_color or None)
                created_labels.append({"name": name, "id": lbl.get("id")})
            except requests.HTTPError as e:
                click.echo(f"Warning: failed to create label '{name}': {e}", err=True)
        # Re-resolve after creation
        label_ids, unknown = resolve_label_ids(client, b_id, label_tokens)

    click.echo(json.dumps({
        "board_id": b_id,
        "list_id": l_id,
        "label_ids": label_ids,
        "unknown_labels": unknown,
        "created_labels": created_labels,
        "card_name": card_name,
    }, indent=2))

    if dry_run:
        click.echo("Dry-run: exiting before creation.")
        return

    card = client.create_card(l_id, card_name, desc)
    click.echo(f"Created card: {card.get('id')} - {card.get('url')}")

    for lid in label_ids:
        try:
            client.add_label_to_card(card["id"], lid)
            click.echo(f"Attached label: {lid}")
        except requests.HTTPError as e:
            click.echo(f"Warning: failed to attach label {lid}: {e}", err=True)

    if unknown:
        click.echo(f"Unknown labels (not attached): {', '.join(unknown)}")

    if comment:
        try:
            client.add_comment(card["id"], comment)
            click.echo("Comment added.")
        except requests.HTTPError as e:
            click.echo(f"Warning: failed to add comment: {e}", err=True)

if __name__ == "__main__":
    cli()
