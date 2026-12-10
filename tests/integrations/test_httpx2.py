from pathlib import Path
from typing import Any

import inline_snapshot
import pytest

from http_snapshot._serializer import SnapshotSerializerOptions
from http_snapshot.httpx2 import Httpx2AsyncSnapshotClient, Httpx2SyncSnapshotClient


@pytest.mark.anyio
@pytest.mark.parametrize(
    "http_snapshot",
    [inline_snapshot.external("uuid:8af93573-0f2f-4e04-8d1e-437c4df212d7.json")],
)
async def test_basic_snapshot(
    http_snapshot: inline_snapshot.Snapshot[Any],
    http_snapshot_serializer_options: SnapshotSerializerOptions,
    is_recording: bool,
) -> None:
    async with Httpx2AsyncSnapshotClient(
        snapshot=http_snapshot,
        is_recording=is_recording,
    ) as client:
        await client.get("https://hishel.com")


@pytest.mark.anyio
@pytest.mark.parametrize(
    "http_snapshot, http_snapshot_serializer_options",
    [
        (
            inline_snapshot.external("uuid:8df03af0-d838-4ccd-8c8e-7be19b933e77.json"),
            SnapshotSerializerOptions(exclude_request_headers=["X-Secret-Key"]),
        ),
    ],
)
async def test_with_excluded_request_header(
    http_snapshot: inline_snapshot.Snapshot[Any],
    http_snapshot_serializer_options: SnapshotSerializerOptions,
    is_recording: bool,
) -> None:
    async with Httpx2AsyncSnapshotClient(
        snapshot=http_snapshot,
        is_recording=is_recording,
    ) as client:
        await client.get(
            "https://jsonplaceholder.typicode.com/todos/1",
            headers={"X-Secret-Key": "secret"},
        )


@pytest.mark.parametrize(
    "http_snapshot",
    [inline_snapshot.external("uuid:96f534c9-d8df-48ad-b889-ec3a66f05736.json")],
)
def test_basic_sync_snapshot(
    http_snapshot: inline_snapshot.Snapshot[Any],
    http_snapshot_serializer_options: SnapshotSerializerOptions,
    is_recording: bool,
) -> None:
    with Httpx2SyncSnapshotClient(
        snapshot=http_snapshot,
        is_recording=is_recording,
    ) as client:
        resp = client.get("https://hishel.com")

    assert resp.status_code == 200


@pytest.mark.parametrize(
    "http_snapshot, http_snapshot_serializer_options",
    [
        (
            inline_snapshot.external("uuid:74d4988a-6290-4e0d-a558-e9261dcf3ecb.json"),
            SnapshotSerializerOptions(exclude_request_headers=["X-Secret-Key"]),
        ),
    ],
)
def test_sync_with_excluded_request_header(
    http_snapshot: inline_snapshot.Snapshot[Any],
    http_snapshot_serializer_options: SnapshotSerializerOptions,
    is_recording: bool,
) -> None:
    with Httpx2SyncSnapshotClient(
        snapshot=http_snapshot,
        is_recording=is_recording,
    ) as client:
        client.get(
            "https://jsonplaceholder.typicode.com/todos/1",
            headers={"X-Secret-Key": "secret"},
        )


@pytest.mark.parametrize("module", ["httpx.py", "_integrations/_httpx.py"])
def test_httpx2_modules_stay_in_sync(module: str) -> None:
    """The httpx2 modules are the httpx ones with httpx renamed to httpx2."""
    package = Path(__file__).resolve().parents[2] / "src" / "http_snapshot"
    original = (package / module).read_text()
    variant = (package / module.replace("httpx", "httpx2")).read_text()

    assert variant == original.replace("httpx", "httpx2").replace("Httpx", "Httpx2")
