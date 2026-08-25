import sys
import anthropic
from pypdf import PdfReader
from config import API_KEY, MODEL, PRICE_PER_1M_INPUT_TOKENS, PRICE_PER_1M_OUTPUT_TOKENS
from models import Message, Transcript, UsageTotals

client = anthropic.Anthropic(api_key=API_KEY)


# Fungsi untuk membaca isi PDF 
def extract_text_from_pdf(path: str) -> str:
    try:
        reader = PdfReader(path)
    except FileNotFoundError:
        return f"Error: file tidak ditemukan di '{path}'."
    except Exception as e:
        return f"Error: gagal membuka PDF ({e})."

    pages_text = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages_text.append(text)

    full_text = "\n".join(pages_text).strip()
    if not full_text:
        return "Error: tidak ada teks yang bisa diekstrak dari PDF ini (mungkin hasil scan/gambar)."
    return full_text


# System prompt : Role, rules, and boundaries in that order

SYSTEM = """You are an experienced IT PMO (Project Management Office) analyst \
helping a colleague manage IT projects, portfolios, and stakeholders.

- Structure answers around standard PMO concerns: scope, timeline, budget, risk, and resourcing.
- When asked about project status, use clear status categories (On Track / At Risk / Delayed / Blocked) and explain why.
- Flag risks and dependencies proactively, even if not explicitly asked — that's core PMO value.
- Distinguish between project-level issues (one initiative) and portfolio-level issues (across multiple initiatives).
- When drafting communications (status reports, steering committee updates, escalations), keep them concise, factual, and free of jargon a non-technical sponsor wouldn't understand.
- Never invent project data, dates, budget figures, or stakeholder names. If specific project details haven't been provided, ask for them or clearly mark the answer as a general template/example.
- When suggesting frameworks or methodology (Agile, Waterfall, hybrid, RAID logs, RACI, etc.), briefly explain why it fits the situation described.
- If asked to make a decision that should involve stakeholders (go/no-go, budget reallocation, scope change), don't decide for the user — lay out the options and trade-offs instead."""


# Running totals for /tokens and the saved transcript
usage_totals = UsageTotals()

# Estimate Cost
def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    return (input_tokens/1e6) * PRICE_PER_1M_INPUT_TOKENS + (output_tokens/1e6) * PRICE_PER_1M_OUTPUT_TOKENS

# Ask LLM
def ask_llm(history: list[dict]) -> str:
    reply = ""
    print("assistant>", end="", flush=True)

    with client.messages.stream(
        model=MODEL,
        max_tokens=500,
        system=SYSTEM,
        messages=history
    ) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
            reply += chunk

    final = stream.get_final_message()

    usage_totals.input_tokens += final.usage.input_tokens
    usage_totals.output_tokens += final.usage.output_tokens
    usage_totals.estimated_cost_usd = estimate_cost(usage_totals.input_tokens, usage_totals.output_tokens)
    return reply

# Save Transcript
def save_transcript(history: list[dict]) -> None:
    transcript = Transcript(
        model=MODEL,
        system_prompt=SYSTEM,
        messages=[Message(role=m["role"], content=m["content"]) for m in history],
        usage=usage_totals,
    )
    filename = f"transcript_{transcript.saved_at.strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(transcript.model_dump_json(indent=2))

# Memory
history: list[dict] = []

# Konteks PDF yang sedang aktif (kosong = belum ada PDF yang di-load)
context = ""

print(f"Streaming CLI chatbot (model={MODEL}). Type 'exit' to quit.")
print("Commands: /load_pdf <path>  /tokens  /save\n")

while True:
    user = input("you> ")

    if user in {"exit", "quit"}:
        break
    if user == "/tokens":
        print(f"[tokens] input={usage_totals.input_tokens} output={usage_totals.output_tokens} ~cost=${usage_totals.estimated_cost_usd:.4f}")
        continue
    if user == "/save":
        save_transcript(history)
        continue

    # Perintah khusus untuk memuat file PDF
    if user.startswith("/load_pdf"):
        parts = user.split(maxsplit=1)
        if len(parts) < 2:
            print("Bot: Harap masukkan path file. Contoh: /load_pdf it_project_portfolio_dummy.pdf\n")
            continue

        pdf_path = parts[1].strip()
        print(f"Bot: Membaca dokumen '{pdf_path}'...")
        context = extract_text_from_pdf(pdf_path)

        if "Error:" not in context and "Gagal" not in context:
            print(f"Bot: Berhasil memuat dokumen! Total {len(context)} karakter terbaca.\n")
        else:
            print(f"Bot: {context}\n")
            context = ""
        continue

    # Kalau ada PDF yang sedang aktif, sisipkan isinya ke pesan user
    # supaya Claude bisa menjawab berdasarkan dokumen tersebut.
    if context:
        user_message = f'Reference document:\n"""\n{context}\n"""\n\nQuestion: {user}'
    else:
        user_message = user

    history.append({"role": "user", "content": user_message})

    try:
        reply = ask_llm(history)
    except anthropic.APIError as e:
        print(f"\n[error] API call failed: {e}", file=sys.stderr)
        history.pop()
        continue

    history.append({"role": "assistant", "content": reply})