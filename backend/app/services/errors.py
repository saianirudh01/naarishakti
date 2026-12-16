class ChatServiceError(Exception):
    """Base class for failures safe to report with the fixed retryable response."""


class ProviderUnavailable(ChatServiceError):
    pass


class ProviderTimeout(ChatServiceError):
    pass


class ProviderFailure(ChatServiceError):
    pass


class InvalidModelOutput(ChatServiceError):
    pass


class InvalidCitation(InvalidModelOutput):
    pass


class UnsafeAnswer(InvalidModelOutput):
    pass
