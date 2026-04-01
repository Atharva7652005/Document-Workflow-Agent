# Document Workflow Agent Environment

An OpenEnv-style simulation where an AI agent acts as a back-office employee processing invoices.  
The agent identifies missing/incorrect fields, requests correction, validates, and then approves or rejects.

## Project Workflow

1. Environment loads a task (`easy`, `medium`, `hard`) from `data/documents.json`.
2. Agent receives an observation and chooses an action:
   - `request_info`
   - `validate`
   - `approve`
   - `reject`
3. Environment updates state, computes reward, checks completion, and returns next observation.
4. Grader assigns deterministic outcome quality:
   - `1.0` fully correct
   - `0.5` partial
   - `0.0` wrong

## Setup

1. Activate your existing virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Add Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_real_key_here
```

## Run

```bash
python inference.py
```

## Sample Output (illustrative)

```text
=== Running task: easy ===
Initial observation: {...}
Action: {'action_type': 'request_info', 'field': 'po_number', 'message': 'PO number missing.'} | Reward: 0.30 | Done: False
Action: {'action_type': 'validate', 'field': None, 'message': 'Validating document.'} | Reward: 0.30 | Done: False
Action: {'action_type': 'approve', 'field': None, 'message': 'Document approved.'} | Reward: 0.70 | Done: True
Info: {'issues_remaining': [], 'grade': 1.0, 'status': 'approved'}
Total reward for easy: 1.30
```

## Notes

- Gemini model configured as `gemini-3-flash-preview`.
- Agent includes safe JSON parsing and deterministic fallback behavior.
- Environment behavior is deterministic by selecting the first document for each difficulty.
