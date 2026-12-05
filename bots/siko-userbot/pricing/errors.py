class ProviderError(Exception):
    """A provider failed or returned unusable data. str(e) is the error key
    that the health tracker inspects ("empty", "no_cg_id", "HTTP 404", ...)."""

class HttpError(ProviderError):
    def __init__(self, status):
        super().__init__(f"HTTP {status}")
        self.status = status
