"""The nine packs of Study 3, one for each (standard, benchmark) pair of HYPOTHESES_v2_study3 Section 1.3.

A pack name is the name of its pair (godot-b4, dotnet-b5, mozilla-b5, django-b5, odoo-b5, godot-b6, mozilla-b6,
odoo-b6, django-b6). The ontology, the core table, the documents and the section table of a pack belong to its
standard and are read from packs/<standard>-s3/ (or from $ATHENA_S3_PACKS/<standard>-s3/); the tasks are read from
the benchmark folder written by s3_export_bench.py (<folder>/tasks.jsonl), which is $ATHENA_S3_BENCH/<pair> unless
--corpus names it.

  packs/<standard>-s3/<standard ontology file>   the human ontology of Study 3 (naming kinds and rules; construct
                                                 kinds and CodeRule nodes for the non-naming rules)
  packs/<standard>-s3/core_rules.json            the naming core (kind -> rule ids), as in Studies 1 and 2
  packs/<standard>-s3/documents.json             the pinned documents: id, title, path, format, sha256
  packs/<standard>-s3/section_map.json           the documents of the naming section and the heading of each rule
  packs/<standard>-s3/core_exemptions.json       optional; the exemptions by rule of the naming core (every Study 3 pack has one)
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from typing import Optional

from athena.ontology import Ontology
from athena.packs import ROOT, Pack, _read_json
from athena.passages import split_passages

# pair -> (standard, benchmark, language, task); the task is rename (B4, B5) or rewrite (B6)
S3_PAIRS = {
    "godot-b4": ("godot", "B4", "cpp", "rename"),
    "dotnet-b5": ("dotnet-runtime", "B5", "csharp", "rename"),
    "mozilla-b5": ("mozilla", "B5", "cpp", "rename"),
    "django-b5": ("django", "B5", "python", "rename"),
    "odoo-b5": ("odoo", "B5", "python", "rename"),
    "godot-b6": ("godot", "B6", "cpp", "rewrite"),
    "mozilla-b6": ("mozilla", "B6", "cpp", "rewrite"),
    "odoo-b6": ("odoo", "B6", "python", "rewrite"),
    "django-b6": ("django", "B6", "python", "rewrite"),
}
ONTOLOGY_FILES = {"godot": "godot_ontology.json", "dotnet-runtime": "dotnet_ontology.json",
                  "odoo": "odoo_ontology.json", "mozilla": "mozilla_ontology.json", "django": "django_ontology.json"}
PACKS_ENV = "ATHENA_S3_PACKS"
BENCH_ENV = "ATHENA_S3_BENCH"


class PackError(Exception):
    pass


def packs_root() -> str:
    return os.path.normpath(os.environ.get(PACKS_ENV) or os.path.join(ROOT, "packs"))


def pack_dir(standard: str) -> str:
    return os.path.join(packs_root(), standard + "-s3")


@dataclass
class S3Unit:
    """One task. The fields of the Study 1 unit that the runner and the report read are filled for rename tasks
    (original = the developer's name for B4 and empty for B5, injected = the name shown to the model)."""
    unit_id: str
    snippet_id: str
    language: str
    standard_id: str
    kind: str
    split: str
    file: str
    pair: str
    benchmark: str
    task: str
    stratum: str
    path: str
    code: str
    line: int
    line_text: str
    name: str = ""
    developer_name: str = ""
    rule_id: str = ""
    scope: str = ""
    origin: str = ""
    method: str = ""
    original: str = ""
    injected: str = ""
    code_original: str = ""
    code_violation: str = ""
    unit_sha256: str = ""
    rule_ids: list = field(default_factory=list)      # the rule of a rewrite task (what a comment unit calls its rules)


def _sha_text(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


class Study3Pack(Pack):
    def __init__(self, name: str, bench_dir: Optional[str] = None, variant: str = "human"):
        if name not in S3_PAIRS:
            raise ValueError(f"unknown Study 3 pack {name!r} (choose {', '.join(S3_PAIRS)})")
        if variant != "human":
            raise ValueError("the Study 3 packs have only the human ontology")
        self.id, self.variant = name, variant
        self.standard_doc_id, self.benchmark, self.language, self.task = S3_PAIRS[name]
        self.base = pack_dir(self.standard_doc_id)
        onto_path = os.path.join(self.base, ONTOLOGY_FILES[self.standard_doc_id])
        self._core_path = os.path.join(self.base, "core_rules.json")
        for pth in (onto_path, self._core_path):
            if not os.path.exists(pth):
                raise FileNotFoundError(f"pack {name!r} needs {pth}")
        Pack.__init__(self, Ontology(onto_path))
        # The benchmark names the standard as the repository does ("godot", "dotnet-runtime"); the ontologies of
        # Studies 1 and 2 name it with their own Standard node ("GODOT", "DOTNET"). The graph condition and the
        # name of the standard in a prompt look the standard up by the id of that node, so a task carries it.
        sids = self.standard_ids()
        self.ontology_standard_id = sids[0] if len(sids) == 1 else None
        self.title = f"{self.ontology.name} - {self.benchmark} ({self.task})"
        core = _read_json(self._core_path).get("core", {})
        self._core = {(lang, kind): list(ids) for lang, kinds in core.items() for kind, ids in kinds.items()}
        self.rules_ontology = self.ontology
        self.rules_comparable = True
        self.exemptions_path = os.path.join(self.base, "core_exemptions.json")
        if not os.path.exists(self.exemptions_path):
            self.exemptions_path = None
        self._docs_meta = _read_json(os.path.join(self.base, "documents.json"))["documents"] \
            if os.path.exists(os.path.join(self.base, "documents.json")) else []
        self._section_path = os.path.join(self.base, "section_map.json")
        self.section_map = _read_json(self._section_path) if os.path.exists(self._section_path) else {}
        bench = bench_dir or (os.path.join(os.environ[BENCH_ENV], name) if os.environ.get(BENCH_ENV) else None)
        if not bench or not os.path.exists(os.path.join(bench, "tasks.jsonl")):
            raise FileNotFoundError(f"pack {name!r} needs the benchmark folder written by s3_export_bench.py "
                                    f"(tasks.jsonl); pass --corpus <folder> or set ${BENCH_ENV} to the folder "
                                    f"that holds one such folder per pair")
        self.bench_dir = bench
        self._units = None
        self._docs = None
        self._exemptions = None

    # -- documents ---------------------------------------------------------------------------
    def documents(self) -> list:
        """[(meta, text)] of the pinned documents, each checked against its recorded SHA-256."""
        if self._docs is None:
            docs = []
            for meta in self._docs_meta:
                path = os.path.normpath(os.path.join(self.base, meta["path"]))
                if not os.path.exists(path):
                    raise PackError(f"document {meta['id']!r} of pack {self.id!r} not found: {path}")
                if meta.get("sha256") and _sha_text(path) != meta["sha256"]:
                    raise PackError(f"document {meta['id']!r} of pack {self.id!r} differs from its pin "
                                    f"(sha256 {_sha_text(path)[:12]} vs {meta['sha256'][:12]})")
                with open(path, "r", encoding="utf-8", newline="") as f:
                    docs.append((meta, f.read().replace("\r\n", "\n")))
            if not docs:
                raise PackError(f"pack {self.id!r} has no documents.json")
            self._docs = docs
        return self._docs

    def fulltext(self, sid):
        docs = self.documents()
        if len(docs) == 1:
            return docs[0][1].strip()
        return "\n\n".join(f"{m.get('title', m['id'])}\n\n{t.strip()}" for m, t in docs)

    def doc_chunks(self, doc_id: str) -> list:
        """The passages of one document, with the id of the document in front of each passage id."""
        for meta, text in self.documents():
            if meta["id"] == doc_id:
                return [(f"{doc_id}:{pid}", body) for pid, body in split_passages(text, meta.get("format", "md"))]
        raise PackError(f"pack {self.id!r} has no document {doc_id!r}")

    def chunks(self, sid):
        out = []
        for meta, _ in self.documents():
            out += self.doc_chunks(meta["id"])
        return out

    # -- rules and units ---------------------------------------------------------------------
    def exemptions(self) -> Optional[dict]:
        """core_exemptions.json of the standard (the exemptions of the naming core), or None when the pack has none."""
        if self.exemptions_path is None:
            return None
        if self._exemptions is None:
            self._exemptions = _read_json(self.exemptions_path)
        return self._exemptions

    def core_rules(self, lang, kind):
        return list(self._core.get((lang, kind), []))

    def code_rule(self, rule_id: str) -> dict:
        return self.ontology.rule(rule_id)

    def construct_kind(self, rule_id: str) -> Optional[str]:
        """The construct kind of a non-naming rule (the constructKind of its CodeRule node)."""
        node = self.ontology.nodes.get(rule_id)
        return node.get("constructKind") if node and node.get("type") == "CodeRule" else None

    def _load_units(self) -> list:
        units = []
        with open(os.path.join(self.bench_dir, "tasks.jsonl"), "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                t = json.loads(line)
                if t["pair"] != self.id:
                    raise PackError(f"{self.bench_dir}/tasks.jsonl holds a task of pair {t['pair']!r}, not {self.id!r}")
                units.append(self._unit(t))
        return units

    def _unit(self, t: dict) -> S3Unit:
        u = S3Unit(unit_id=t["task_id"], snippet_id=t["task_id"], language=t["language"], standard_id=self.ontology_standard_id or t["standard_id"],
                   kind="", split=t["split"], file=t["file"], pair=t["pair"], benchmark=t["benchmark"], task=t["task"],
                   stratum=t["stratum"], path=t["path"], code=t["code"], line=t["line"], line_text=t["line_text"],
                   unit_sha256=t["unit_sha256"])
        if t["task"] == "rename":
            u.kind, u.name = t["kind"], t["name"]
            core = self.core_rules(u.language, u.kind)
            u.rule_id = core[0] if core else ""
            u.injected, u.code_violation = t["name"], t["code"]
            u.developer_name, u.origin = t.get("developer_name", ""), t.get("origin", "")
            u.method = u.origin or "real"
            u.original = u.developer_name
            u.code_original = t["code"]
            if u.developer_name:
                from athena.evaluate import apply_rename
                u.code_original = apply_rename(t["code"], t["name"], u.developer_name)[0]
        else:
            u.rule_id, u.scope, u.method = t["rule"], t.get("scope", ""), t.get("hit_sub", "")
            u.rule_ids = [u.rule_id]
            u.name = t["line_text"].strip()           # what the lexical conditions use as the name of a rewrite task
            u.kind = self.construct_kind(u.rule_id) or ""
        return u

    def units(self, languages=None) -> list:
        if self._units is None:
            self._units = self._load_units()
        return [u for u in self._units if not languages or u.language in languages]

    rename_units = units            # the Study 1 runner asks for rename_units; a pack holds the tasks of its pair

    def fingerprint(self):
        fp = super().fingerprint()
        fp["standard_document_id"] = self.standard_doc_id
        fp["benchmark"] = self.benchmark
        fp["core_rules_sha256"] = _sha_text(self._core_path)
        fp["documents"] = {m["id"]: m.get("sha256") or None for m, _ in self.documents()}
        fp["section_map_sha256"] = _sha_text(self._section_path) if os.path.exists(self._section_path) else None
        fp["core_exemptions_sha256"] = _sha_text(self.exemptions_path) if self.exemptions_path else None
        fp["tasks_sha256"] = _sha_text(os.path.join(self.bench_dir, "tasks.jsonl"))
        return fp


def load_pack(name: str, corpus_dir: Optional[str] = None, variant: str = "human") -> Study3Pack:
    return Study3Pack(name, corpus_dir, variant)
