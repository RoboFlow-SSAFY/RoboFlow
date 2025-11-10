# http_client.py
import httpx

class HttpClient:
    def __init__(self, timeout: float):
        self.client = httpx.AsyncClient(timeout=timeout)

    async def post_json(self, url: str, payload: dict):
        return await self.client.post(url, json=payload)

    async def aclose(self):
        await self.client.aclose()
