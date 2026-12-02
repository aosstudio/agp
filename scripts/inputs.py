"""Obtain the exact sources, runtime artifacts and tool releases for AGP."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
from pathlib import Path
import sys
from typing import TypedDict, cast

from build_common.fetch import fetch_verified


ROOT = Path(__file__).resolve().parents[1]
INPUTS = ROOT / "out/inputs"


class Artifact(TypedDict):
    url: str
    sha256: str
    license: str
    role: str


class Lock(TypedDict):
    version: str
    source_epoch: int
    files: dict[str, Artifact]


def lock() -> Lock:
    return cast(Lock, json.loads((ROOT / "locks/inputs.json").read_text()))


def digest(path: Path, algorithm: str = "sha256") -> str:
    with path.open("rb") as stream:
        return file_digest(stream, algorithm).hexdigest()


def fetch(name: str, artifact: Artifact) -> None:
    fetch_verified(INPUTS / name, artifact["url"], artifact["sha256"])


def main() -> None:
    release = lock()
    if sys.argv[1:] == ["classpath"]:
        print(
            *(
                INPUTS / name
                for name, entry in release["files"].items()
                if entry["role"] in {"classpath", "compile"}
            ),
            sep="\n",
        )
        return
    if sys.argv[1:] == ["version"]:
        print(release["version"])
        return
    if sys.argv[1:] == ["source-epoch"]:
        print(release["source_epoch"])
        return
    with ThreadPoolExecutor(max_workers=8) as pool:
        tasks = [
            pool.submit(fetch, name, entry) for name, entry in release["files"].items()
        ]
        for task in tasks:
            task.result()


if __name__ == "__main__":
    main()
