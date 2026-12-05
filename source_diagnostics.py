"""Static diagnostics for trusted-size Python source; never executes submitted code.

AST checks are descriptive, not a sandbox or proof of safety.
"""
import ast


def inspect_source(source: str) -> dict:
    if not isinstance(source, str):
        raise ValueError("Source must be text")
    if len(source) > 50000:
        return {"status": "source_too_large"}
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {"status": "syntax_error", "line": exc.lineno, "column": exc.offset,
                "message": exc.msg}
    except (RecursionError, ValueError):
        return {"status": "parse_error"}
    functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and node.name == "solve"]
    imports = sorted({alias.name for node in ast.walk(tree) if isinstance(node, ast.Import)
                      for alias in node.names} |
                     {node.module or "<relative>" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)})
    flags = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {
            "eval", "exec", "compile", "open", "__import__"
        }:
            flags.append({"line": node.lineno, "name": node.func.id})
    solve = functions[0] if len(functions) == 1 else None
    status = "ok"
    if not functions:
        status = "missing_solve"
    elif len(functions) != 1:
        status = "duplicate_solve"
    elif isinstance(solve, ast.AsyncFunctionDef):
        status = "async_solve_unsupported"
    return {"status": status, "imports": imports,
            "direct_calls_for_review": sorted(flags, key=lambda x: (x["line"], x["name"])),
            "positional_parameters": len(solve.args.posonlyargs + solve.args.args) if solve else None,
            "ast_nodes": sum(1 for _ in ast.walk(tree))}


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    with args.source.open(encoding="utf-8") as handle:
        result = inspect_source(handle.read(50001))
    print(json.dumps(result, indent=2))
