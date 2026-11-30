"""Let a local model look up a football fixture in sample data."""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

FIXTURES = Path(__file__).with_name("fixtures.json")
TOOL = {
    "type": "function",
    "function": {
        "name": "get_next_match",
        "description": "Look up the next fictional sample fixture for one team.",
        "parameters": {
            "type": "object",
            "properties": {"team": {"type": "string", "description": "Team name in English"}},
            "required": ["team"],
            "additionalProperties": False,
        },
    },
}


def get_next_match(team):
    """Return the earliest upcoming fictional fixture for the named team."""
    team_key = team.strip().casefold()
    fixtures = json.loads(FIXTURES.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    upcoming = []
    for fixture in fixtures:
        teams = (fixture["home"].casefold(), fixture["away"].casefold())
        kickoff = datetime.fromisoformat(fixture["kickoff_utc"])
        if team_key in teams and kickoff >= now:
            upcoming.append((kickoff, fixture))
    if upcoming:
        _, fixture = min(upcoming, key=lambda entry: entry[0])
        return {"status": "found", "sample_data": True, **fixture}
    return {"status": "not_found", "sample_data": True, "team": team.strip()}


def chat(model, messages, **options):
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {"temperature": 0},
        **options,
    }
    request = Request(
        "http://127.0.0.1:11434/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=180) as response:
        return json.load(response)["message"]


def answer_question(question, model, trace=False):
    messages = [
        {
            "role": "system",
            "content": (
                "You answer questions about a fictional football fixture dataset. "
                "For a fixture question naming one team, call get_next_match once. "
                "If a team is missing from the question, ask for its name. "
                "Use the tool result as your only source for fixture details. "
                "Call found fixtures fictional samples and report times in UTC. "
                "If the result is not_found, say there is no upcoming fixture "
                "for that team in the sample data. Never invent fixtures."
            ),
        },
        {"role": "user", "content": question},
    ]
    reply = chat(model, messages, tools=[TOOL])
    calls = reply.get("tool_calls") or []
    if not calls:
        if trace:
            print("[model] No tool call")
        return reply.get("content") or "The model returned no answer."

    call = calls[0]["function"]
    arguments = call.get("arguments")
    team = arguments.get("team") if isinstance(arguments, dict) else None
    if call.get("name") != "get_next_match" or not isinstance(team, str) or not team.strip():
        raise ValueError("The model returned an invalid fixture lookup request.")

    if trace:
        print(f"[model] get_next_match({team!r})")
    result = json.dumps(get_next_match(team), ensure_ascii=False)
    if trace:
        print(f"[tool] {result}")

    # Keep only the single call that this beginner demo executes.
    messages.append({**reply, "tool_calls": calls[:1]})
    messages.append({"role": "tool", "tool_name": "get_next_match", "content": result})
    final = chat(model, messages)
    return final.get("content") or f"Fixture lookup result: {result}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question", help="Ask about one team's next sample fixture.")
    parser.add_argument("--model", default=os.getenv("OLLAMA_MODEL", "qwen3:1.7b"))
    parser.add_argument("--trace", action="store_true", help="Print the tool call and result.")
    args = parser.parse_args()
    try:
        print(answer_question(args.question, args.model, args.trace))
    except (URLError, TimeoutError) as error:
        parser.exit(1, f"Ollama request failed: {error}. Check that Ollama is running and pull {args.model}.\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Fixture lookup failed: {error}\n")


if __name__ == "__main__":
    main()
