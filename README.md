week2-cli-chatbot

Streaming CLI chatbot built for Week 2 of the AI Engineer Career Pivot Program. Chats with Claude via the Anthropic Messages API, keeps full conversation history, tracks token usage/cost, saves transcripts, and can load a PDF as extra reference context.

Features
1. Streaming replies (tokens appear as they're generated, not all at once)
2. Custom system prompt — bot acts as an experienced IT PMO analyst
3. Full conversation history maintained across turns (the bot remembers earlier questions in the same session)
4. /tokens — shows running input/output token totals and estimated cost so far
5. /save — writes the full transcript to a timestamped JSON file
6. /load_pdf <path> — reads a PDF and uses its text as reference context for the rest of the conversation

Cost Math
1 giliran chat (~1.500 token in, ~300 token out) ≈ $0.009
1 sesi latihan (~15 giliran) ≈ $0.135
1 minggu (~4 sesi) ≈ $0.54
1 bulan (~4.3 minggu) ≈ $2.32

