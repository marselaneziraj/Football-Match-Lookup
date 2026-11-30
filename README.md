# Football Match Lookup

Nexlevr Agentic AI Developer · Beginner Quest 1 — Your first tool-using AI

Ask a local AI model about a football team. It can call one Python function, `get_next_match(team)`, to find the team's earliest upcoming fixture in `fixtures.json`. All fixtures are fictional sample data.

## Run on Windows

1. Install [Python 3.10 or newer](https://www.python.org/downloads/) and [Ollama](https://ollama.com/download).
2. Open PowerShell in this project folder and run:

   ```powershell
   ollama pull qwen3:1.7b
   python main.py --trace "When does Albania play next?"
   python main.py --trace "When does Brazil play next?"
   ```

If PowerShell uses the Python launcher, replace `python` with `py`. If the connection fails, open Ollama or run `ollama serve` in a separate terminal. The initial model download requires internet access. The script sends requests to Ollama on your computer and uses no API key or third-party Python packages.

## How the tool-use loop works

1. **Send the question and tool definition.** Python sends the messages and a schema for `get_next_match` to Ollama. The schema describes its one required argument, `team`.
2. **Read the model's decision.** The model can answer immediately or return a structured tool call, such as `get_next_match("Albania")`. Python checks the function name and argument and runs at most one call.
3. **Run the lookup in Python.** The function reads the local JSON file, matches either team without regard to case, excludes past fixtures, and picks the earliest kickoff. If there is no match, it returns `not_found`.
4. **Return the result to the model.** Python preserves the model's tool-call message and appends the JSON result as a tool message. It sends both messages back to Ollama.
5. **Print the final answer.** The model describes the lookup result in natural language. `--trace` prints the requested function and raw JSON so you can see exactly what the model received.

## Expected demo results

| Question | Expected tool result |
| --- | --- |
| When does Albania play next? | Fictional Italy vs Albania fixture in Rome on 10 September 2030 at 18:00 UTC |
| When does Brazil play next? | No upcoming fixture for Brazil in the sample data |

The examples assume a system date before September 2030. The model's wording can vary. The `[tool]` trace shows the exact lookup result.

[Ollama tool-calling documentation](https://docs.ollama.com/capabilities/tool-calling)
