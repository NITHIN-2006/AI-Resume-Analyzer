import asyncio
from app.services.ai_service import ai_service

async def main():
    result = await ai_service.generate("Say hello in one short sentence.")
    print(result)

asyncio.run(main())