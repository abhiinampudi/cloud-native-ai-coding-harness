"""Configure and prepare sandbox environments."""
import docker
dc = docker.from_env()

def create_sandbox(session_id):
    return dc.containers.run(
        "python:3.12-slim", command="sleep infinity", detach =True,
        name = f"sbx-{session_id}",
        network_mode="none",
        mem_limit="1g", nano_cpus=1_000_000_000, pids_limit=256,
        read_only=False, user="1000:1000",
        working_dir = "/workspace",
        

    )
