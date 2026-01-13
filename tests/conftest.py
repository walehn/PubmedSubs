"""
AJAX 버튼 E2E 테스트를 위한 pytest 설정

테스트 환경:
- FastAPI 테스트 서버 실행
- Playwright 브라우저 자동화
"""

from __future__ import annotations

import multiprocessing
import socket
import time
from collections.abc import Generator

import pytest
import uvicorn


def find_free_port() -> int:
    """사용 가능한 포트 찾기"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return s.getsockname()[1]


def run_server(port: int) -> None:
    """별도 프로세스에서 서버 실행"""
    uvicorn.run(
        "pubmed_subs.main:app",
        host="127.0.0.1",
        port=port,
        log_level="error",
    )


@pytest.fixture(scope="session")
def server_port() -> int:
    """테스트용 서버 포트"""
    return find_free_port()


@pytest.fixture(scope="session")
def server_url(server_port: int) -> str:
    """테스트용 서버 URL"""
    return f"http://127.0.0.1:{server_port}"


@pytest.fixture(scope="session")
def live_server(server_port: int) -> Generator[str, None, None]:
    """테스트용 라이브 서버 실행"""
    # 서버를 별도 프로세스에서 실행
    process = multiprocessing.Process(
        target=run_server,
        args=(server_port,),
        daemon=True,
    )
    process.start()

    # 서버가 시작될 때까지 대기
    time.sleep(2)

    yield f"http://127.0.0.1:{server_port}"

    # 테스트 완료 후 서버 종료
    process.terminate()
    process.join(timeout=5)


@pytest.fixture(scope="function")
def page_url(live_server: str) -> str:
    """테스트 페이지 URL"""
    return live_server
