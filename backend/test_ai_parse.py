import asyncio
from app.services.resume_parser_service import resume_parser_service

async def main():
    with open("sample_resume.pdf", "rb") as f:
        file_bytes = f.read()

    raw = await resume_parser_service.extract_raw_text(file_bytes, "application/pdf")
    print("--- RAW TEXT (first 300 chars) ---")
    print(raw[:300])

    parsed = await resume_parser_service.parse_structured_fields(raw)
    print("--- PARSED ---")
    print(parsed)

if __name__ == "__main__":
    asyncio.run(main())