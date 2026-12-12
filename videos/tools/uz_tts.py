"""Uzbek male voice (uz-UZ-SardorNeural) through the session proxy.
usage: python3 uz_tts.py "<text>" uz-UZ-SardorNeural out.mp3   (female: uz-UZ-MadinaNeural)
"""
import asyncio, ssl, sys, aiohttp, edge_tts, edge_tts.communicate as ec
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
_orig = aiohttp.ClientSession.__init__
def init(self, *a, **k):
    k["trust_env"] = True
    k["connector"] = aiohttp.TCPConnector(ssl=ctx)
    _orig(self, *a, **k)
aiohttp.ClientSession.__init__ = init
ec.SSL_CTX = ctx
async def main(text, voice, out):
    await edge_tts.Communicate(text, voice, rate="+8%").save(out)
asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3]))
