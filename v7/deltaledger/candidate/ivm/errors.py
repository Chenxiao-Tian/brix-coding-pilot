"""Public exceptions for DeltaLedger."""


class ContractError(ValueError):
    """The plan, transaction, or persisted data violates the public contract."""


class RecoveryRequired(RuntimeError):
    """The instance is closed or must be reopened after a persistence fault."""
