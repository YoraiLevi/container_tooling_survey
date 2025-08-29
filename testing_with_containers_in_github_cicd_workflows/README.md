#

## Setup

```bash
uv sync
source .venv/bin/activate
pytest .
```

##

### Test Containers

```python
<class 'testcontainers.core.container.DockerContainer'>
# >>> dir(container)
[
    "env",
    "exec",
    "get_container_host_ip",
    "get_docker_client",
    "get_exposed_port",
    "get_logs",
    "get_wrapped_container",
    "image",
    "maybe_emulate_amd64",
    "ports",
    "start",
    "stop",
    "volumes",
    "with_bind_ports",
    "with_command",
    "with_env",
    "with_env_file",
    "with_envs",
    "with_exposed_ports",
    "with_kwargs",
    "with_name",
    "with_network",
    "with_network_aliases",
    "with_volume_mapping",
]
```
