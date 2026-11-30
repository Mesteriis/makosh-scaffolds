"""The request id of each HTTP request: the caller's X-Request-ID when it is a sane one, a new one otherwise; it is in
the context of everything the request does (its log lines, the jobs it queues) and in the response's header."""

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from core.observability.context import REQUEST_ID_HEADER, accepted_request_id, bound


class RequestIdMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        header = REQUEST_ID_HEADER.lower().encode()
        given = next((value.decode("latin-1") for name, value in scope["headers"] if name == header), None)
        request = accepted_request_id(given)
{{#contract}}
        # Kept in the scope too: the answer to an unhandled error is made outside this middleware (core/errors/http.py).
        scope.setdefault("state", {})["request_id"] = request
{{/contract}}

        async def with_header(message: Message) -> None:
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).append((header, request.encode()))
            await send(message)

        with bound(request=request):
            await self.app(scope, receive, with_header)
