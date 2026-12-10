from __future__ import annotations

from typing import Any, overload
import httpx2
from inline_snapshot import Snapshot

from .._models import Headers, Request, Response
from .._serializer import snapshot_to_internal
from .._typing import assert_never


@overload
def httpx2_to_internal(
    model: httpx2.Request,
) -> Request: ...


@overload
def httpx2_to_internal(
    model: httpx2.Response,
) -> Response: ...


def httpx2_to_internal(
    model: httpx2.Request | httpx2.Response,
) -> Request | Response:
    if isinstance(model, httpx2.Request):
        return Request(
            method=model.method,
            url=str(model.url),
            headers=Headers(model.headers),
            body=model.content,
        )
    elif isinstance(model, httpx2.Response):
        model.aiter_bytes
        return Response(
            status_code=model.status_code,
            headers=Headers(model.headers),
            body=model.content,
        )
    else:
        assert_never(model, "Unsupported model type for serialization")


def internal_to_httpx2(model: Response) -> httpx2.Response:
    return httpx2.Response(
        status_code=model.status_code,
        headers=model.headers,
        content=model.body,
    )


class AsyncSnapshotTransport(httpx2.AsyncBaseTransport, httpx2.BaseTransport):
    def __init__(
        self,
        next_transport: httpx2.AsyncBaseTransport,
        snapshot: Snapshot[list[dict[str, Any]]],
        is_recording: bool,
    ) -> None:
        self.is_recording = is_recording
        self.next_transport = next_transport
        self.collected_pairs: list[tuple[Request, Response]] = []
        self.snapshot = snapshot
        self._request_number = -1

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        self._request_number += 1

        if self.is_recording:
            # In live mode, we would normally send the request to the server.
            response = await self.next_transport.handle_async_request(request)
            await response.aread()
            self.collected_pairs.append(
                (httpx2_to_internal(request), httpx2_to_internal(response))
            )
        else:
            internal = snapshot_to_internal(self.snapshot)
            response = internal_to_httpx2(internal[self._request_number])
        return response

    async def aclose(self) -> None:
        await self.next_transport.aclose()


class SyncSnapshotTransport(httpx2.AsyncBaseTransport, httpx2.BaseTransport):
    def __init__(
        self,
        next_transport: httpx2.BaseTransport,
        snapshot: Snapshot[list[dict[str, Any]]],
        is_recording: bool,
    ) -> None:
        self.is_recording = is_recording
        self.next_transport = next_transport
        self.collected_pairs: list[tuple[Request, Response]] = []
        self.snapshot = snapshot
        self._request_number = -1

    def handle_request(self, request: httpx2.Request) -> httpx2.Response:
        self._request_number += 1

        if self.is_recording:
            # In live mode, we would normally send the request to the server.
            response = self.next_transport.handle_request(request)
            response.read()
            self.collected_pairs.append(
                (httpx2_to_internal(request), httpx2_to_internal(response))
            )
        else:
            internal = snapshot_to_internal(self.snapshot)
            response = internal_to_httpx2(internal[self._request_number])
        return response

    def close(self) -> None:
        self.next_transport.close()
