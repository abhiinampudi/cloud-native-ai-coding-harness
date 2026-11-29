MAX_OUT = 10_000


def execute_tool(name, args, executor):
    try:
        if name == "run_command":
            r = executor.exec(args["command"], timeout=60)
            out = f"exit={r.code}\n{r.stdout}\n{r.stderr}"
        elif name == "write_file":
            executor.write(args["path"], args["content"])
            out = "ok"
        else:
            out = f"ERROR: Unknown tool: {name}"
    except Exception as exc:
        out = f"ERROR: {exc}"
    return out[:MAX_OUT]