try:
    import httpx2
except ImportError:
    raise ImportError(
        "httpx2 is not installed. Please install http-snapshot with httpx2 feature [pip install http-snapshot[httpx2]]"
    )

from typing import TYPE_CHECKING, Any, Optional
import inline_snapshot


if TYPE_CHECKING:
    from http_snapshot._integrations._httpx2 import AsyncSnapshotTransport
    from http_snapshot._integrations._httpx2 import SyncSnapshotTransport

from ._serializer import SnapshotSerializerOptions, internal_to_snapshot


__all__ = [
    "Httpx2AsyncSnapshotClient",
    "Httpx2SyncSnapshotClient",
]


class Httpx2AsyncSnapshotClient:
    def __init__(
        self,
        snapshot: inline_snapshot.Snapshot[list[dict[str, Any]]],
        is_recording: bool,
        serializer_options: Optional[SnapshotSerializerOptions] = None,
        base_transport: Optional[httpx2.AsyncBaseTransport] = None,
    ):
        self.snapshot = snapshot
        self.is_recording = is_recording
        self.serializer_options = serializer_options or SnapshotSerializerOptions()
        self.base_transport = base_transport or httpx2.AsyncHTTPTransport()
        self._client: Optional[httpx2.AsyncClient] = None
        self._transport: Optional["AsyncSnapshotTransport"] = None

    async def __aenter__(self) -> httpx2.AsyncClient:
        from ._integrations._httpx2 import AsyncSnapshotTransport

        self._transport = AsyncSnapshotTransport(
            self.base_transport,
            self.snapshot,
            is_recording=self.is_recording,
        )

        self._client = httpx2.AsyncClient(transport=self._transport)
        return self._client

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        try:
            if self._transport and self._transport.is_recording:
                assert (
                    internal_to_snapshot(
                        self._transport.collected_pairs,
                        self.serializer_options,
                    )
                    == self._transport.snapshot
                )
        finally:
            if self._client:
                await self._client.aclose()
            if self._transport:
                await self._transport.aclose()
            await self.base_transport.aclose()


class Httpx2SyncSnapshotClient:
    def __init__(
        self,
        snapshot: inline_snapshot.Snapshot[list[dict[str, Any]]],
        is_recording: bool,
        serializer_options: Optional[SnapshotSerializerOptions] = None,
        base_transport: Optional[httpx2.BaseTransport] = None,
    ):
        self.snapshot = snapshot
        self.is_recording = is_recording
        self.serializer_options = serializer_options or SnapshotSerializerOptions()
        self.base_transport = base_transport or httpx2.HTTPTransport()
        self._client: Optional[httpx2.Client] = None
        self._transport: Optional["SyncSnapshotTransport"] = None

    def __enter__(self) -> httpx2.Client:
        from ._integrations._httpx2 import SyncSnapshotTransport

        self._transport = SyncSnapshotTransport(
            self.base_transport,
            self.snapshot,
            is_recording=self.is_recording,
        )

        self._client = httpx2.Client(transport=self._transport)
        return self._client

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        try:
            if self._transport and self._transport.is_recording:
                assert (
                    internal_to_snapshot(
                        self._transport.collected_pairs,
                        self.serializer_options,
                    )
                    == self._transport.snapshot
                )
        finally:
            if self._client:
                self._client.close()
            if self._transport:
                self._transport.close()
            self.base_transport.close()
