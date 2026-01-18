class RateLimitException(Exception):
    def __init__(self, retry_after=None, message="Rate limited"):
        self.retry_after = retry_after
        super().__init__(message)

class ConnectionException(Exception):
    def __init__(self, message="Connection failed"):
        super().__init__(message)