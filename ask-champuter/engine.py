"""Local CPython engine, loaded in a browser worker. No server execution."""
import ast
import contextlib
import io
import json
import sys
import traceback

class LimitedOutput(io.StringIO):
    def write(self, s):
        if self.tell() + len(s) > 20000:
            raise RuntimeError("Output limit exceeded (20,000 characters)")
        return super().write(s)

def short_value(value):
    # Avoid calling custom __repr__ while tracing.
    if type(value) in (str, int, float, bool, type(None)):
        return repr(value[:120] if isinstance(value, str) else value)[:180]
    if type(value) in (list, tuple, set, dict):
        if type(value) in (list, tuple) and len(value) <= 12 and all(type(v) in (str, int, float, bool, type(None)) for v in value):
            return ("[" if type(value) is list else "(") + ", ".join(short_value(v) for v in value) + ("]" if type(value) is list else (",)" if len(value)==1 else ")"))
        return type(value).__name__ + " (length " + str(len(value)) + ")"
    return "<" + type(value).__name__ + ">"

def explain_node(n, hi=False):
    names = {
        ast.Assign: ("Assigns a value to a name or target.", "Naam ya target ko value assign karta hai."),
        ast.AnnAssign: ("Assigns a value with a type annotation.", "Type annotation ke saath value assign karta hai."),
        ast.AugAssign: ("Updates the target using an operator.", "Operator se target update karta hai."),
        ast.For: ("Repeats the block for each item in an iterable.", "Iterable ki har item ke liye block repeat karta hai."),
        ast.While: ("Repeats the block while its condition is true.", "Condition true ho to block repeat karta hai."),
        ast.If: ("Tests a condition and chooses a branch.", "Condition check karke branch choose karta hai."),
        ast.FunctionDef: ("Defines a reusable function.", "Reusable function define karta hai."),
        ast.ClassDef: ("Defines a class (object blueprint).", "Class (object ka blueprint) define karta hai."),
        ast.Return: ("Returns a value to the caller.", "Caller ko value return karta hai."),
        ast.Import: ("Imports a module.", "Module import karta hai."),
        ast.ImportFrom: ("Imports selected names from a module.", "Module se selected names import karta hai."),
        ast.Try: ("Runs instructions with exception handling.", "Exception handling ke saath instructions chalata hai."),
        ast.With: ("Manages a resource with a context manager.", "Context manager se resource sambhalta hai."),
        ast.Break: ("Exits the innermost loop.", "Sabse andar wale loop se bahar nikalta hai."),
        ast.Continue: ("Moves to the next loop iteration.", "Agli iteration par jaata hai."),
        ast.Pass: ("Does nothing.", "Kuch nahi karta."),
        ast.Raise: ("Raises an exception.", "Exception raise karta hai."),
        ast.Assert: ("Checks an assertion.", "Assertion check karta hai.")
    }
    if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call):
        call = n.value.func
        if isinstance(call, ast.Name) and call.id == "print":
            return "Screen par output dikhata hai." if hi else "Displays output."
        name = ast.unparse(call)
        return ("Function call: " if not hi else "Function ko call karta hai: ") + name[:100]
    return names.get(type(n), ("Evaluates this statement.", "Is statement ko evaluate karta hai."))[int(hi)]

def execute(source, stdin="", mode="run", lang="en"):
    result = {"output": "", "error": "", "steps": [], "explanations": [], "ok": False}
    try:
        tree = ast.parse(source, filename="<student>")
        if mode == "explain":
            result["explanations"] = [
                {"line": n.lineno, "code": source.splitlines()[n.lineno-1], "description": explain_node(n, lang == "hi")}
                for n in sorted((x for x in ast.walk(tree) if isinstance(x, ast.stmt)), key=lambda x:x.lineno)
            ][:150]
            result["ok"] = True
            return result
        program = compile(tree, "<student>", "exec")
    except Exception as exc:
        result["error"] = "".join(traceback.format_exception_only(type(exc), exc))
        return result
    out = LimitedOutput()
    old_input = sys.stdin
    def tracer(frame,event,arg):
        if frame.f_code.co_filename != "<student>":
            return None
        if event in ("line","return"):
            if len(result["steps"]) >= 250:
                raise RuntimeError("Dry run stopped after 250 trace events. Use Run for longer programs.")
            values = {k:short_value(v) for k,v in list(frame.f_locals.items())[:40] if not k.startswith("__")}
            result["steps"].append({"line":frame.f_lineno,"event":event,"scope":frame.f_code.co_name,"values":values})
        return tracer
    try:
        sys.stdin = io.StringIO(stdin + ("\n" if stdin and not stdin.endswith("\n") else ""))
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            if mode == "trace":
                sys.settrace(tracer)
            exec(program, {"__name__":"__main__"})
        result["ok"] = True
    except BaseException as exc:
        frames = traceback.extract_tb(exc.__traceback__)
        loc = next((f for f in reversed(frames) if f.filename == "<student>"), None)
        result["error"] = (("Line " + str(loc.lineno) + ": ") if loc else "") + type(exc).__name__ + ": " + str(exc)
    finally:
        sys.settrace(None)
        sys.stdin = old_input
        result["output"] = out.getvalue()
    return result
