"""Provider adapters as an extensible registry. Implemented types: "openai" (any OpenAI-compatible
service) and "gemini". To add a type: subclass Adapter, then `register(NAME, adapter, detector)`."""
import asyncio
import json
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple
from urllib.parse import quote
from . import http
from .errors import AiError
from .safety import redact
IMAGE_DEFAULT_PROMPT = "در این عکس چه می‌بینی؟"
EMPTY_OPENAI = "پاسخ خالی از مدل دریافت شد"
EMPTY_GEMINI = "پاسخ خالی از Gemini دریافت شد"
GEN_TIMEOUT_S = 25.0
LIST_TIMEOUT_S = 15.0
TEMPERATURE = 0.7
MAX_TOKENS = 2048

@dataclass
class Image:
    data: str
    mime: str = "image/jpeg"

@dataclass
class GenRequest:
    user_text: str = ""
    system: Optional[str] = None
    history: List[Tuple[str, str]] = field(default_factory=list)
    image: Optional[Image] = None

@dataclass
class GenResult:
    text: str
    tokens: Optional[int] = None

def extract_error(data, raw: str) -> str:
    """error string -> use it; error.message -> use it; else first 300 chars of the raw body; else 'unknown error'."""
    if isinstance(data, dict):
        err = data.get("error")
        if isinstance(err, str) and err:
            return err
        if isinstance(err, dict) and err.get("message"):
            return str(err["message"])
    if raw:
        return raw[:300]
    return "unknown error"

def _retry_after(res: "http.HttpResult") -> Optional[float]:
    v = res.headers.get("retry-after")
    if v is not None:
        try:
            return max(0.0, float(v))
        except (TypeError, ValueError):
            pass
    try:
        for d in (res.data or {}).get("error", {}).get("details", []):
            rd = d.get("retryDelay")
            if rd:
                return float(str(rd).rstrip("s"))
    except Exception:
        pass
    return None

class Adapter:
    type_name = ""
    label = ""

    def _fail(self, res: "http.HttpResult", secret: str) -> AiError:
        msg = redact(f"{self.label} Error: {extract_error(res.data, res.raw)}", [secret])
        st = res.status
        kind = "http_429" if st == 429 else "http_5xx" if st >= 500 else "http_4xx"
        return AiError(msg, kind=kind, status=st, retry_after=_retry_after(res) if st == 429 or st >= 500 else None,
                       retryable=(st == 429 or st >= 500))

    async def _call(self, method, url, headers, body, timeout_s, secret):
        try:
            return await http.request(method, url, headers=headers, json_body=body, timeout_s=timeout_s)
        except asyncio.CancelledError:
            raise
        except asyncio.TimeoutError:
            raise AiError(f"{self.label} Timeout: no response within {timeout_s:g}s", kind="timeout",
                          retryable=True) from None
        except Exception as e:
            if "Timeout" in type(e).__name__:
                raise AiError(f"{self.label} Timeout: no response within {timeout_s:g}s", kind="timeout",
                              retryable=True) from None
            raise AiError(redact(f"{self.label} Network Error: {type(e).__name__}", [secret]), kind="network",
                          retryable=True) from None

    async def generate(self, base_url: str, api_key: str, model: str, req: GenRequest,
                       timeout_s: float = GEN_TIMEOUT_S) -> GenResult:
        raise NotImplementedError

    async def list_models(self, base_url: str, api_key: str, timeout_s: float = LIST_TIMEOUT_S) -> List[str]:
        raise NotImplementedError

class OpenAIAdapter(Adapter):
    type_name = "openai"
    label = "OpenAI-Compatible API"

    @staticmethod
    def build_messages(req: GenRequest) -> list:
        msgs = []
        if req.system:
            msgs.append({"role": "system", "content": req.system})
        for role, text in req.history:
            msgs.append({"role": "assistant" if role == "assistant" else "user", "content": text})
        if req.image:
            parts = [{"type": "text", "text": req.user_text or IMAGE_DEFAULT_PROMPT},
                     {"type": "image_url", "image_url": {"url": f"data:{req.image.mime};base64,{req.image.data}"}}]
            msgs.append({"role": "user", "content": parts})
        else:
            msgs.append({"role": "user", "content": req.user_text})
        return msgs

    async def generate(self, base_url, api_key, model, req, timeout_s=GEN_TIMEOUT_S):
        url = base_url.rstrip("/") + "/chat/completions"
        body = {"model": model, "messages": self.build_messages(req), "temperature": TEMPERATURE,
                "max_tokens": MAX_TOKENS}
        hdr = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}
        res = await self._call("POST", url, hdr, body, timeout_s, api_key)
        if not 200 <= res.status < 300:
            raise self._fail(res, api_key)
        try:
            content = res.data["choices"][0]["message"]["content"]
        except Exception:
            content = None
        if content is None or content == "" or content == []:
            raise AiError(EMPTY_OPENAI, kind="empty")
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False)
        tokens = None
        try:
            tokens = int(res.data["usage"]["total_tokens"])
        except Exception:
            pass
        return GenResult(content, tokens)

    async def list_models(self, base_url, api_key, timeout_s=LIST_TIMEOUT_S):
        res = await self._call("GET", base_url.rstrip("/") + "/models",
                               {"Authorization": f"Bearer {api_key}"}, None, timeout_s, api_key)
        if not 200 <= res.status < 300:
            raise self._fail(res, api_key)
        d = res.data
        items = d.get("data") if isinstance(d, dict) else None
        if items is None and isinstance(d, dict):
            items = d.get("models")
        if items is None and isinstance(d, list):
            items = d
        out = []
        for it in items or []:
            if isinstance(it, dict):
                n = it.get("id") or it.get("name")
            else:
                n = it
            if isinstance(n, str) and n.strip():
                out.append(n.strip())
        return out

class GeminiAdapter(Adapter):
    type_name = "gemini"
    label = "Gemini API"

    @staticmethod
    def build_body(req: GenRequest) -> dict:
        contents = [{"role": "model" if role == "assistant" else "user", "parts": [{"text": text}]}
                    for role, text in req.history]
        parts = [{"text": req.user_text or (IMAGE_DEFAULT_PROMPT if req.image else "")}]
        if req.image:
            parts.append({"inline_data": {"mime_type": req.image.mime or "image/jpeg", "data": req.image.data}})
        contents.append({"role": "user", "parts": parts})
        body = {"contents": contents}
        if req.system:
            body["systemInstruction"] = {"parts": [{"text": req.system}]}
        return body

    async def generate(self, base_url, api_key, model, req, timeout_s=GEN_TIMEOUT_S):
        url = f"{base_url.rstrip('/')}/v1beta/models/{quote(model, safe='')}:generateContent"
        hdr = {"Content-Type": "application/json", "x-goog-api-key": api_key}
        res = await self._call("POST", url, hdr, self.build_body(req), timeout_s, api_key)
        if not 200 <= res.status < 300:
            raise self._fail(res, api_key)
        try:
            parts = res.data["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        except Exception:
            text = ""
        if not text.strip():
            raise AiError(EMPTY_GEMINI, kind="empty")
        tokens = None
        try:
            tokens = int(res.data["usageMetadata"]["totalTokenCount"])
        except Exception:
            pass
        return GenResult(text, tokens)

    async def list_models(self, base_url, api_key, timeout_s=LIST_TIMEOUT_S):
        res = await self._call("GET", base_url.rstrip("/") + "/v1beta/models?pageSize=1000",
                               {"x-goog-api-key": api_key}, None, timeout_s, api_key)
        if not 200 <= res.status < 300:
            raise self._fail(res, api_key)
        out = []
        for m in (res.data or {}).get("models", []) if isinstance(res.data, dict) else []:
            n = str(m.get("name", "")).strip()
            n = n[len("models/"):] if n.startswith("models/") else n
            if n:
                out.append(n)
        return out

ADAPTERS: Dict[str, Adapter] = {}
DETECTORS: List[Tuple[Callable[[str], bool], str]] = []
DEFAULT_TYPE = "openai"

def register(name: str, adapter: Adapter, detector: Optional[Callable[[str], bool]] = None) -> None:
    ADAPTERS[name] = adapter
    if detector:
        DETECTORS.insert(0, (detector, name))

def detect_type(base_url: str) -> str:
    """gemini if the URL contains generativelanguage.googleapis.com, otherwise openai."""
    for pred, name in DETECTORS:
        if pred(base_url or ""):
            return name
    return DEFAULT_TYPE

def get_adapter(type_name: str) -> Adapter:
    return ADAPTERS.get(type_name) or ADAPTERS[DEFAULT_TYPE]

register("openai", OpenAIAdapter())
register("gemini", GeminiAdapter(), lambda u: "generativelanguage.googleapis.com" in u)
