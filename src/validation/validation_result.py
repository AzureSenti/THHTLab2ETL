from dataclasses import dataclass
import pandas as pd


@dataclass
class ValidationResult:
    valid: pd.DataFrame
    rejected: pd.DataFrame

    @property
    def total_records(self) -> int:
        return len(self.valid) + len(self.rejected)

    @property
    def valid_count(self) -> int:
        return len(self.valid)

    @property
    def rejected_count(self) -> int:
        return len(self.rejected)