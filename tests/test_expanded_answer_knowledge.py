import pytest
from fastapi.testclient import TestClient
from main import app
import main as backend_main


@pytest.fixture(autouse=True)
def reset_process_local_ask_rate_limit_between_tests():
    # The abuse guard is process-local; tests share the same TestClient IP.
    # Reset its state so unrelated tests cannot exhaust one another's quota.
    with backend_main._ask_rate_lock:
        backend_main._ask_rate_windows.clear()
    yield
    with backend_main._ask_rate_lock:
        backend_main._ask_rate_windows.clear()


client = TestClient(app)
undefined