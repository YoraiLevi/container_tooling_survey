import pytest

from testcontainers.core.container import DockerContainer
from testcontainers.core.waiting_utils import wait_for_logs


def test_testcontainer_with_pytest():
    with DockerContainer("hello-world") as container:
        wait_for_logs(container, "Hello from Docker!")

def test_testcontainer_with_custom_entrypoint():
    # Use a container that stays alive: override ENTRYPOINT to "tail -f /dev/null"
    container = DockerContainer("alpine").with_command(["echo", "hello world"])
    container.start()
    wait_for_logs(container, "hello world")
    logs = container.get_wrapped_container().logs().decode()
    assert logs == "hello world\n"
    container.stop()