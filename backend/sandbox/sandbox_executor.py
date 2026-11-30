"""Execute agent operations in an isolated sandbox."""
import io
import shlex
import tarfile
import posixpath
from dataclasses import dataclass

WORKDIR = "/workspace"


@dataclass
class ExecResult:
    code: int
    stdout: str
    stderr: str


class SandboxExecutor:
    def __init__(self, container):
        self.container = container

    def _resolve(self, path: str) -> str:
        full = posixpath.normpath(posixpath.join(WORKDIR, path))
        if full != WORKDIR and not full.startswith(WORKDIR + "/"):
            raise ValueError(f"Path escapes workspace: {path}")
        return full

    def exec(self, command: str, timeout: int = 60) -> ExecResult:
        wrapped = ["timeout", "--kill-after=5", str(timeout), "bash", "-lc", command]
        code, (out, err) = self.container.exec_run(
            wrapped, workdir=WORKDIR, demux=True, user="1000:1000"
        )
        stdout = (out or b"").decode("utf-8", errors="replace")
        stderr = (err or b"").decode("utf-8", errors="replace")
        if code == 124:
            stderr += f"\n[timed out after {timeout}s]"
        return ExecResult(code, stdout, stderr)

    def write(self, path: str, content: str) -> None:
        full = self._resolve(path)
        parent, name = posixpath.split(full)
        self.exec(f"mkdir -p {shlex.quote(parent)}")

        data = content.encode("utf-8")
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as tar:
            info = tarfile.TarInfo(name=name)
            info.size = len(data)
            info.uid = info.gid = 1000
            info.mode = 0o644
            tar.addfile(info, io.BytesIO(data))
        buf.seek(0)
        if not self.container.put_archive(parent, buf.getvalue()):
            raise RuntimeError(f"Failed to write {path}")

    def read(self, path: str, max_bytes: int = 20_000) -> str:
        full = self._resolve(path)
        r = self.exec(f"head -c {max_bytes} {shlex.quote(full)}")
        if r.code != 0:
            raise FileNotFoundError(r.stderr.strip() or path)
        return r.stdout

    def list_dir(self, path: str = ".") -> str:
        full = self._resolve(path)
        return self.exec(f"ls -la {shlex.quote(full)}").stdout

    def destroy(self) -> None:
        self.container.remove(force=True)








