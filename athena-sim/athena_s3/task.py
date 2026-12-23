"""The tasks of Study 3 on the Study 1 runner: the naming task (B4, B5) and the rewrite task (B6).

Naming tasks use the Study 1 rename prompt, parser and grader without a change; the record gets `core_ok_s3`, which
is the core_ok of Study 1 (the proposed name passes every core naming rule of its kind). B4 has a reference (the name
the developer chose), so exact match and the similarity index are kept for B4 only; B5 has none, and those fields are
None there.

The rewrite task (B6) shows the model the whole unit (a function or a method), names the line that breaks the standard
and asks for the complete rewritten unit in one code block. core_ok_s3 of a rewrite task is s3_rules.core_ok_nonnaming:
the rewritten unit parses, the rule of the task is gone, no other non-naming rule of the standard is newly violated,
the signature is kept, a message that the rule requires is not empty, and no core naming rule is newly violated.

The Study 1 `run_trial` is used as it is; this module supplies the functions it calls (make_prompt, parse_completion,
the graders, the unit inputs) and adds the fields of Study 3 to the record it returns.
"""
from __future__ import annotations

import difflib
import hashlib
import importlib.util
import os
import re
import sys

from athena import evaluate as EV
from athena import pipeline as P1
from athena import runner as RN
from athena.evaluate import ParsedOutput
from athena.llm import Backend, Completion, LLMError, _completion_text, autofix_name
from athena.llm import make_backend as _study1_make_backend
from athena.packs import select_split
from athena.prompts import build_prompt as _study1_build_prompt

from . import __version__

_study1_run_trial = RN.run_trial
_study1_sample_units = RN.sample_units

SIM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # .../athena-sim
TASKS = ("rename", "rewrite")

# ------------------------------------------------------------------------------------------------ the prompt
REWRITE_TEMPLATE = """You are Athena, a code assistant that makes source code follow a team's coding standard.

TASK
The {language} code below breaks the coding standard at line {line} of the code: `{line_text}`
Rewrite the code so that it follows the standard.
- Change only what the standard requires and keep what the code does.
- Keep the name and the parameters of the function or method.
- Return the complete rewritten code (the whole function or method), not a fragment and not a diff.

CODING STANDARD
{context}

CODE
```{language}
{code}
```

OUTPUT FORMAT
First write "Reasoning:" and 1-3 sentences naming the rule(s) you applied. Do not use a code block in the reasoning.
Then write the complete rewritten code in ONE code block (```{language} ... ```) and nothing after it.
"""


def build_prompt(task: str, *, language: str, kind: str, name: str, code: str, context: str,
                 line: int = 0, line_text: str = "") -> str:
    if task == "rewrite":
        return REWRITE_TEMPLATE.format(language=language, line=line, line_text=line_text.strip(), code=code,
                                       context=context)
    return _study1_build_prompt(task, language=language, kind=kind, name=name, code=code, context=context)


def unit_inputs(task: str, unit):
    """(name, code) that the retrieval conditions and the prompt use. For a rewrite task the name is the text of the
    line that breaks the standard."""
    if task == "rename":
        return unit.injected, unit.code_violation
    return unit.name, unit.code


def make_prompt(pack, retriever, task, unit, condition, kind=None):
    """Prompt for one unit. `kind` is the identifier kind (the construct kind for a rewrite task) to use; the kind of the
    benchmark when it is not given (the meta family). The infer family passes the kind inferred from the code."""
    kind = kind or unit.kind
    name, code = unit_inputs(task, unit)
    ctx = retriever.context(condition, task=task, standard_id=unit.standard_id, language=unit.language, kind=kind,
                            name=name, code=code, rule_id=getattr(unit, "rule_id", ""))
    prompt = build_prompt(task, language=unit.language, kind=kind, name=name, code=code.rstrip("\n"), context=ctx.text,
                          line=getattr(unit, "line", 0), line_text=getattr(unit, "line_text", ""))
    return prompt, ctx


# ------------------------------------------------------------------------------------------------ parsing
_THINK = re.compile(r"<think>.*?</think>", re.S)
_FENCE = re.compile(r"^(?P<f>`{3,}|~{3,})[^\n`]*\n(?P<body>.*?)^(?P=f)[ \t]*$", re.S | re.M)


def parse_rewrite(text: str) -> ParsedOutput:
    """The first complete fenced code block of the answer is the rewritten code. A block that is not closed (an answer
    that was cut off) or an answer with no block is a failed parse; the code is then left unchanged."""
    text = _THINK.sub("", text or "")
    text = text.replace("\r\n", "\n")
    m = _FENCE.search(text)
    if not m:
        why = "code block is not closed" if re.search(r"^(`{3,}|~{3,})", text, re.M) else "no code block"
        return ParsedOutput(ok=False, errors=[why], raw=text)
    code = m.group("body")
    if not code.strip():
        return ParsedOutput(ok=False, errors=["empty code block"], raw=text)
    before = text[: m.start()].strip()
    reasoning = re.sub(r"^\W*Reasoning:\s*", "", before).strip()
    return ParsedOutput(ok=True, data={"code": code if code.endswith("\n") else code + "\n", "reasoning": reasoning}, raw=text)


def parse_completion(task: str, text: str) -> ParsedOutput:
    if task == "rewrite":
        return parse_rewrite(text)
    return EV.parse_completion(task, text)


# ------------------------------------------------------------------------------------------------ the checkers
_RULES = None


def rules_path() -> str:
    """The module that checks the non-naming rules: $ATHENA_S3_CHECKERS, athena_s3/s3_rules.py or the folder
    s3_checkers next to the repository."""
    cands = [os.environ.get("ATHENA_S3_CHECKERS"), os.path.join(SIM, "athena_s3", "s3_rules.py"),
             os.path.join(SIM, "..", "s3_checkers", "s3_rules.py"), os.path.join(SIM, "..", "..", "s3_checkers", "s3_rules.py")]
    for c in cands:
        if not c:
            continue
        if os.path.isdir(c):
            c = os.path.join(c, "s3_rules.py")
        if os.path.exists(c):
            return os.path.abspath(c)
    raise FileNotFoundError("s3_rules.py not found: set $ATHENA_S3_CHECKERS to the folder s3_checkers or copy "
                            "s3_rules.py to athena_s3/")


def rules_module():
    global _RULES
    if _RULES is None:
        path = rules_path()
        spec = importlib.util.spec_from_file_location("s3_rules", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["s3_rules"] = mod
        spec.loader.exec_module(mod)
        mod.configure(curation=P1.curation_dir())
        _RULES = mod
    return _RULES


def rules_sha256() -> str:
    with open(rules_path(), "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


# ------------------------------------------------------------------------------------------------ grading
def grade_rename(unit, parsed, pack) -> dict:
    """The Study 1 grader, plus core_ok_s3. B5 has no reference name, so the fields that compare with one are None."""
    m = EV.grade_rename(unit, parsed, pack)
    m["core_ok_s3"] = m["core_ok"]
    if unit.benchmark != "B4":
        for k in ("exact_match", "name_sim", "prefix_match", "violated_rule_ok", "sim_char_before", "sim_char_after",
                  "sim_token_before", "sim_token_after"):
            m[k] = None
        m["violated_rule_reasons"] = []
    return m


def _line_ratio(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.split("\n"), b.split("\n"), autojunk=False).ratio()


def grade_rewrite(unit, parsed, pack) -> dict:
    """core_ok_s3 of a rewrite task (s3_rules.core_ok_nonnaming) and what changed. An answer that does not parse leaves
    the code unchanged, which fails the task."""
    m = {"parse_ok": bool(parsed.ok), "core_ok_s3": False, "reasons": [], "rule_id": unit.rule_id}
    if not parsed.ok:
        m.update(reasons=["no_code"], unchanged=None, lines_changed=None, edit_ratio=None)
        return m
    new = parsed.data["code"]
    old = unit.code
    res = rules_module().core_ok_nonnaming(unit.rule_id, old, new, scope=unit.scope or "src",
                                           exemptions=pack.exemptions())
    reasons = list(res.reasons)
    sa, sb = [x.rstrip() for x in old.split("\n")], [x.rstrip() for x in new.split("\n")]
    while sa and not sa[-1]:
        sa.pop()
    while sb and not sb[-1]:
        sb.pop()
    changed = sum(1 for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes()
                  if tag != "equal" for _ in range(max(i2 - i1, j2 - j1)))
    m.update(core_ok_s3=bool(res.ok), reasons=reasons, unchanged=(sa == sb), lines_changed=changed,
             edit_ratio=round(1.0 - _line_ratio("\n".join(sa), "\n".join(sb)), 4),
             parse_error="parse_error" in reasons, rule_remains="rule_remains" in reasons,
             signature_changed="signature_changed" in reasons, empty_message="empty_message" in reasons,
             new_violation=any(r.startswith("new_violation") for r in reasons),
             new_naming_violation="new_naming_violation" in reasons, detail=res.detail)
    return m


# ------------------------------------------------------------------------------------------------ units
def get_units(pack, args) -> list:
    """Tasks for this run: the split first (dev by default), then the seeded stratified sample of Study 1. Study 3 runs
    every task of the split, so --per-language defaults to 0 (all)."""
    if args.task != pack.task:
        raise SystemExit(f"pack {pack.id!r} holds {pack.task} tasks, not {args.task} tasks")
    languages = [x.strip() for x in args.languages.split(",")] if args.languages else None
    units = _study1_sample_units(select_split(pack.units(languages), getattr(args, "split", "dev")),
                                 args.per_language, args.seed)
    return units[: args.limit] if args.limit else units


def check_pack(pack) -> None:
    """--no-oracle (the infer family). A naming pair uses the inference of Study 2 unchanged (athena_s2.pipeline: the
    Study 2 kinds for C++ and C#, the Study 1 inference for Python). A rewrite pair is refused: there is no inference of
    a construct kind."""
    if getattr(pack, "task", None) != "rename":
        raise P1.PipelineError("no inference of the construct kind of a rewrite task (B6) is built; "
                               "run --no-oracle on the B4 and B5 pairs only")
    from athena_s2 import pipeline as P2
    P2._load()


# ------------------------------------------------------------------------------------------------ the trial record
def run_trial(pack, retriever, backend, task, unit, condition, repeat, run_id, price_in, price_out, store_prompt,
              no_oracle=False):
    """The Study 1 trial, with the fields that Study 3 analyses by added to the record."""
    rec = _study1_run_trial(pack, retriever, backend, task, unit, condition, repeat, run_id, price_in, price_out,
                            store_prompt, no_oracle)
    rec.update(pair=unit.pair, benchmark=unit.benchmark, stratum=unit.stratum, path=unit.path, line=unit.line,
               unit_sha256=unit.unit_sha256)
    if task == "rewrite":
        rec["rule"] = unit.rule_id
        rec["construct_kind"] = unit.kind
        rec["unit_scope"] = unit.scope          # src or tests (the key `scope` is the scope check of the infer family)
        rec["hit_sub"] = unit.method
    meta = rec.get("retrieval")
    if meta is not None and condition == "graph" and "retrieved_ids" in meta:
        if task == "rename":
            core = pack.core_rules(unit.language, unit.kind)
            meta["hit"] = None
            meta["core_hit"] = bool(core) and set(core) <= set(meta["retrieved_ids"])
        else:
            meta["hit"] = unit.rule_id in meta["retrieved_ids"]
    return rec


# ------------------------------------------------------------------------------------------------ mock back ends
class MockS3(Backend):
    """Stand-ins that are not language models, as in Study 1. rename: oracle (the developer's name for B4, the rule-based
    fix for B5, which has no reference), echo (the name unchanged), autofix (the rule-based fix). rewrite: echo (the code
    unchanged, which the grader must fail); there is no reference rewrite, so oracle and autofix are refused."""
    is_llm = False

    def __init__(self, mode):
        if mode not in ("oracle", "echo", "autofix"):
            raise LLMError("mock mode must be oracle, echo or autofix")
        self.mode, self.spec = mode, f"mock:{mode}"

    def describe(self):
        return {"spec": self.spec, "is_llm": False,
                "note": "deterministic stand-in, not a language model; results are not LLM results"}

    def _fixed_name(self, unit, pack):
        name = unit.injected
        for rid in pack.core_rules(unit.language, unit.kind):
            name = autofix_name(name, pack.ontology.rule(rid))
        return name

    def complete(self, prompt, ctx):
        unit, pack, task = ctx["unit"], ctx["pack"], ctx["task"]
        if task == "rename":
            if self.mode == "oracle":
                name, why = (unit.original or self._fixed_name(unit, pack)), "reference name or rule-based fix"
            elif self.mode == "echo":
                name, why = unit.injected, "unchanged"
            else:
                name, why = self._fixed_name(unit, pack), "rule-based recasing"
            data = {"original_name": unit.injected, "suggested_name": name, "rule_ids_applied": [unit.rule_id],
                    "reasoning": f"mock:{self.mode} ({why})"}
            return Completion(_completion_text(task, f"mock:{self.mode}", data), 0, 0, 0.0, f"mock:{self.mode}", "stop")
        if self.mode != "echo":
            raise LLMError(f"mock:{self.mode} has no answer for a rewrite task (there is no reference rewrite); use "
                           f"mock:echo or replay:<file>")
        text = f"Reasoning: mock:echo returns the code unchanged.\n```{unit.language}\n{unit.code}```\n"
        return Completion(text, 0, 0, 0.0, "mock:echo", "stop")


def make_backend(spec: str, **kw) -> Backend:
    if spec.startswith("mock:"):
        return MockS3(spec.split(":", 1)[1])
    return _study1_make_backend(spec, **kw)
