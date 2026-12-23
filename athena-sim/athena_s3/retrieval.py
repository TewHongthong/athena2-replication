"""The conditions of Study 3: those of Study 1 (athena.retrieval, unchanged) with `section` added.

  none, fulldoc, chunk, bm25, dense   as in Study 1, over the pinned documents of the pack (athena_s3.packs)
  section  the passages of the section of the pinned document that states the rules of the task's family.
           Naming tasks (B4, B5): the passages whose heading path or own text matches NAMING_RE (the pattern of the
           naming condition of Study 2, addendum A11), in the documents that section_map.json names under "naming"
           and, if it lists "headings" there, only inside those headings (Odoo: the Python part of the guidelines).
           Rewrite tasks (B6): the passages under the heading(s) that section_map.json gives for the rule of the
           task, in document order.
  graph    as in Studies 1 and 2 for naming tasks (NamingRule nodes). For a rewrite task, the CodeRule nodes of the
           ontology that APPLY TO the language and the construct kind of the task, with the examples of the rule.

`section` is the condition `naming` of Study 2 for the naming tasks; the words of the prompt are the same.
"""
from __future__ import annotations

import re

from athena.ontology import render_rule  # noqa: F401  (naming rules are rendered by Study 1 code)
from athena.retrieval import CONDITIONS as STUDY1_CONDITIONS
from athena.retrieval import Context, Retriever

CONDITIONS = ("none", "fulldoc", "section") + tuple(c for c in STUDY1_CONDITIONS if c not in ("none", "fulldoc"))
# what a run uses when --conditions is not given (dense needs --embed-pin and is asked for by name, as in Study 1)
DEFAULT_CONDITIONS = tuple(c for c in CONDITIONS if c != "dense")

# identical to athena_s2.retrieval.NAMING_RE (addendum A11); tests_s3 checks that the two stay equal
NAMING_RE = re.compile(r"\bnam(e|es|ing)\b|\bidentifier|\bcasing\b|camelcase|snake_case|pascalcase"
                       r"|\bprefix|\bsuffix|\babbreviat", re.I)


def naming_passages(chunks: list) -> list:
    """(passage id, text) of the passages whose heading path or own text concerns naming, in document order."""
    out = []
    for pid, body in chunks:
        head = body.split("\n\n", 1)[0] if "\n\n" in body else ""
        if (head and NAMING_RE.search(head)) or NAMING_RE.search(body):
            out.append((pid, body))
    return out


def heading_passages(chunks: list, headings: list) -> list:
    """The passages whose heading path equals one of `headings` or lies below it (path elements joined by ' > ')."""
    out = []
    for pid, body in chunks:
        head = body.split("\n\n", 1)[0] if "\n\n" in body else ""
        if any(head == h or head.startswith(h + " > ") for h in headings):
            out.append((pid, body))
    return out


def render_code_rule(rule: dict, examples: list | None = None) -> str:
    """A CodeRule as prompt text: its id and description, then its examples as in athena.ontology.render_rule.
    A CodeRule has no severity, so the line is `id: description`."""
    lines = [f"{rule['id']}: {rule.get('description', '').strip()}"]
    for ex in examples or []:
        tag = "OK " if ex.get("isCompliant") else "BAD"
        note = f" -- {ex['explanation']}" if ex.get("explanation") else ""
        code = str(ex.get("code", "")).replace("\n", " ⏎ ")
        lines.append(f"  {tag}: `{code}`{note}")
    return "\n".join(lines)


class RetrieverS3(Retriever):
    """athena.retrieval.Retriever with `section`, and `graph` over CodeRule nodes for a rewrite task. `rule_id` is the
    rule of a rewrite task (the retrieval of the other conditions does not use it, as in Study 1)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._section: dict = {}

    def _naming_section(self) -> list:
        if "naming" not in self._section:
            spec = self.pack.section_map.get("naming") or {}
            ids = spec.get("documents")
            if ids:
                chunks = [c for d in ids for c in self.pack.doc_chunks(d)]
            else:
                chunks = self.pack.chunks(None)
            headings = spec.get("headings")
            if headings:
                # optional: the pattern is applied only inside these headings (and the headings below them)
                chunks = heading_passages(chunks, headings)
                if not chunks:
                    raise ValueError(f"no passage lies under the naming headings {headings} of pack {self.pack.id!r}")
            self._section["naming"] = naming_passages(chunks)
        return self._section["naming"]

    def _rule_section(self, rule_id: str) -> list:
        key = ("rule", rule_id)
        if key not in self._section:
            spec = (self.pack.section_map.get("rules") or {}).get(rule_id)
            if not spec:
                raise ValueError(f"section_map.json of pack {self.pack.id!r} has no section for rule {rule_id!r}")
            self._section[key] = heading_passages(self.pack.doc_chunks(spec["document"]), spec["headings"])
            if not self._section[key]:
                raise ValueError(f"no passage of {spec['document']!r} lies under the headings {spec['headings']} "
                                 f"given for rule {rule_id!r}")
        return self._section[key]

    def context(self, condition: str, *, task: str, standard_id: str, language: str, kind: str,
                name: str, code: str, rule_id: str = "") -> Context:
        pack = self.pack
        sname = pack.standard_name(standard_id)
        if condition == "section":
            if task == "rewrite":
                hits = self._rule_section(rule_id)
                what = f"the {len(hits)} passage(s) of the standard under the section of rule {rule_id}"
            else:
                hits = self._naming_section()
                what = f"the {len(hits)} passage(s) of the standard about naming"
            body = "\n\n".join(b for _, b in hits) or "(no matching passage found)"
            return Context(f"{sname} - {what}:\n{body}", {"n_items": len(hits), "retrieved_ids": [p for p, _ in hits]})
        if condition == "graph" and task == "rewrite":
            onto = pack.rules_ontology
            res = onto.resolve_rules(language, kind, types=("CodeRule",), standard_id=standard_id)
            rules = res.rules[: self.top_k] if self.top_k else res.rules
            if not rules:
                return Context(f"{sname}: the ontology holds no specific rule for {kind} in {language}; "
                               f"apply the general conventions of the standard.", {"n_items": 0, "retrieved_ids": []})
            body = "\n\n".join(render_code_rule(r, onto.examples(r["id"], self.n_examples) if self.n_examples else None)
                               for r in rules)
            meta = {"n_items": len(rules), "retrieved_ids": [r["id"] for r in rules]}
            return Context(f"{sname} - rules retrieved for {kind} in {language}:\n{body}", meta)
        return super().context(condition, task=task, standard_id=standard_id, language=language, kind=kind,
                               name=name, code=code)
