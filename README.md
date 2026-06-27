Transcribe audio with OpenAI and generate meeting minutes as Markdown.

## Setup

```bash
pip install openai
```

Add your API key to `audi_to_md.py`:

```python
OPENAI_API_KEY = "sk-..."
```

## Usage

Place an audio file (`.mp3`, `.wav`, `.m4a`, etc.) in the project folder, then run:

```bash
python audi_to_md.py
```

Or specify a file:

```bash
python audi_to_md.py meeting.mp3
```

## Output

- `{name}_transkript.md` — raw transcript
- `{name}_tutanak.md` — meeting minutes (summary, discussion points, action items)
