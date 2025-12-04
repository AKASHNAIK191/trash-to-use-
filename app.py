
from flask import Flask, request, render_template_string
from openai import OpenAI

# ✅ Put your API key here (keep it secret, don't share this file)
client = OpenAI(api_key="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")

app = Flask(__name__)

SYSTEM_PROMPT = """
You are a friendly 'Trash to Cash' expert.

User will give you a waste or old item. Your job:
1. Suggest 3–5 practical ways to turn that item into money.
2. Ideas should be realistic for a normal person (no big factories).
3. For each idea, give:
   - Short title
   - How it works (simple explanation)
   - Basic steps
   - Rough earning potential (approx, in ₹)

Use very simple English. If item is unsafe / illegal to sell, warn the user.
"""

HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Trash to Cash</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #0f172a;
      color: #e5e7eb;
      margin: 0;
      padding: 0;
    }
    .container {
      max-width: 800px;
      margin: 40px auto;
      background: #020617;
      padding: 24px;
      border-radius: 16px;
      box-shadow: 0 20px 40px rgba(0,0,0,0.5);
      border: 1px solid #1f2937;
    }
    h1 {
      margin-top: 0;
      font-size: 28px;
      color: #f97316;
      text-align: center;
    }
    p.subtitle {
      text-align: center;
      color: #9ca3af;
      margin-top: -8px;
      margin-bottom: 24px;
    }
    label {
      font-weight: 600;
      display: block;
      margin-bottom: 8px;
    }
    textarea {
      width: 100%;
      min-height: 70px;
      border-radius: 10px;
      border: 1px solid #4b5563;
      padding: 10px;
      font-size: 14px;
      resize: vertical;
      background: #020617;
      color: #e5e7eb;
    }
    button {
      margin-top: 12px;
      padding: 10px 18px;
      border-radius: 999px;
      border: none;
      font-weight: 600;
      cursor: pointer;
      background: linear-gradient(to right, #f97316, #fb923c);
      color: #111827;
    }
    button:hover {
      filter: brightness(1.05);
    }
    .result {
      margin-top: 24px;
      padding: 16px;
      border-radius: 12px;
      background: #020617;
      border: 1px solid #374151;
      white-space: pre-wrap; /* keep line breaks */
    }
    .error {
      margin-top: 16px;
      padding: 10px;
      border-radius: 10px;
      background: #7f1d1d;
      color: #fecaca;
    }
    footer {
      text-align: center;
      margin-top: 24px;
      font-size: 12px;
      color: #6b7280;
    }
  </style>
</head>
<body>
  <div class="container">
    <h1>Trash to Cash</h1>
    <p class="subtitle">Type any waste / old item and get money-making ideas 💡</p>

    <form method="POST">
      <label for="item">Waste item</label>
      <textarea id="item" name="item" placeholder="Example: plastic bottles, old newspapers, broken phone...">{{ item or "" }}</textarea>
      <button type="submit">Get Ideas</button>
    </form>

    {% if error %}
      <div class="error">{{ error }}</div>
    {% endif %}

    {% if ideas %}
      <div class="result">
        <strong>Ideas for: {{ item }}</strong>
        <br><br>
        {{ ideas }}
      </div>
    {% endif %}

    <footer>Built with Flask + OpenAI API</footer>
  </div>
</body>
</html>
"""


def get_trash_to_cash_ideas(item: str) -> str:
    """Call OpenAI and get business ideas for the given item."""
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"My item is: {item}"}
        ]
    )
    return response.choices[0].message.content


@app.route("/", methods=["GET", "POST"])
def index():
    ideas = None
    error = None
    item = ""

    if request.method == "POST":
        item = (request.form.get("item") or "").strip()

        if not item:
            error = "Please type an item first."
        else:
            try:
                ideas = get_trash_to_cash_ideas(item)
            except Exception as e:
                error = f"Something went wrong: {e}"

    return render_template_string(HTML_TEMPLATE, ideas=ideas, error=error, item=item)

if __name__ == "__main__":
    # debug=True is useful while developing
    app.run(debug=True)