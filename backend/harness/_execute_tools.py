MAX_OUT = 10_000

def _truncate(text):
    if len(text) <= MAX_OUT:
        return text
    half = MAX_OUT // 2
    return text[:half] + f"\n[... {len(text)-MAX_OUT} chars truncated ...]\n" + text[-half:]


def execute_tool(name, args, executor):
    is_error = False
    try:
        if name == "run_command":
            r = executor.exec(args["command"], timeout=60)
            out = f"exit={r.code}\n{r.stdout}\n{r.stderr}"
        elif name == "read_file":
            out = executor.read(args["path"])
        elif name == "write_file":
            executor.write(args["path"], args["content"])
            out = f"Wrote {len(args['content'])} chars to {args['path']}"
        elif name == "str_replace":
            text = executor.read(args["old_str"])
            count = text.count(args["old_str"])
            if count != 1:
                is_error = True
                out = (f"ERROR: old_str must match exactly once, but found {count}")
            else:
                executor.write(args["path"], text.replace(args["old_str"], args["new_str"], 1))
                out = f"Edited {args["path"]}"
        elif name == "list_dir":
            out = executor.list_dir(args.get("path", "."))
        else:
            is_error = True
            out = f"ERROR: Unknown tool {name}"
    except KeyError as exc:
        is_error = True
        out = f"ERROR: Missing required argument {exc} for tool {name}"
    except Exception as exc:
        is_error = True
        out = f"ERROR: {type(exc).__name__}: {exc}"
    return _truncate(out), is_error
