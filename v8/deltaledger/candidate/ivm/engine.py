"""Legacy batch service. Request labels are recorded for diagnostics only.

This is the runnable starting implementation, not the target v5 behavior.
"""
from __future__ import annotations

from collections import Counter

from .errors import ContractError, RecoveryRequired
from .kernel import Kernel
from .storage import Journal


class Engine:
    def __init__(self, plan, directory=None, fault=None):
        self._kernel = Kernel(plan)
        self._version = 0
        self._closed = False
        self._journal = Journal(directory, self._kernel.plan, fault) if directory is not None else None
        if self._journal is not None:
            checkpoint, records = self._journal.replay()
            if checkpoint is not None:
                changes = [(name, row, weight) for name, rows in checkpoint["sources"].items() for row, weight in rows]
                self._kernel.apply(self._kernel.preview(self._kernel.normalize(changes)))
                self._version = checkpoint["version"]
            for record in records:
                if record["version"] <= self._version:
                    continue
                deltas = self._kernel.preview(self._kernel.normalize(record["changes"]))
                self._kernel.apply(deltas)
                self._version = record["version"]

    def _ready(self):
        if self._closed:
            raise RecoveryRequired("Engine is closed")

    @property
    def version(self):
        self._ready()
        return self._version

    def commit(self, txid, changes):
        self._ready()
        if not isinstance(txid, str) or not txid:
            raise ContractError("Transaction ID must be nonempty")
        changes = list(changes)
        normalized = self._kernel.normalize(changes)
        deltas = self._kernel.preview(normalized)
        receipt = {"version": self._version + 1, "deltas": {name: Counter(deltas[name]) for name in self._kernel.outputs}}
        if self._journal is not None:
            try:
                self._journal.append({"version": receipt["version"], "id": txid, "changes": changes})
            except BaseException:
                self._closed = True
                raise
        self._kernel.apply(deltas)
        self._version = receipt["version"]
        return receipt

    def snapshot(self, name):
        self._ready()
        return self._kernel.snapshot(name)

    def compact(self):
        self._ready()
        if self._journal is not None:
            checkpoint = {"version": self._version, "sources": {name: [[list(row), weight] for row, weight in self._kernel.states[name].items()] for name in self._kernel.plan["sources"]}}
            try:
                self._journal.checkpoint(checkpoint)
            except BaseException:
                self._closed = True
                raise

    def close(self):
        if not self._closed:
            self._closed = True
            if self._journal is not None:
                self._journal.close()
