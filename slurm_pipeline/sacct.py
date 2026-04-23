from os import environ
import subprocess
from collections import defaultdict
from typing import Optional

from .error import SAcctError


class SAcct:
    """
    Fetch information about job id status from sacct.

    @param jobIds: A C{set} of C{int} job ids to retrieve accounting information for.
    @param fieldNames: A C{str} of comma-separated job field names to obtain from
        sacct. If C{None}, C{self.DEFAULT_FIELD_NAMES} will be used. See man
        sacct for the full list of possible field names.
    """

    DEFAULT_FIELD_NAMES = "JobName,State,Elapsed,Nodelist"

    def __init__(self, jobIds: set[int], fieldNames: Optional[str] = None) -> None:
        self.fieldNames = (
            fieldNames
            or environ.get("SP_STATUS_FIELD_NAMES")
            or self.DEFAULT_FIELD_NAMES
        )
        self.jobs = self._callSacct(jobIds) if jobIds else {}

    def _callSacct(self, jobIds: set[int]) -> defaultdict[int, dict[str, str]]:
        """
        Call sacct to collect information about the job ids of interest.

        @param jobIds: A C{set} of C{int} job ids to get accounting information for.
        @return: A C{dict} of job information from sacct.
        """
        pass

    def finished(self, jobId: int) -> bool:
        """
        Has a job finished yet?

        @param jobId: An C{int} job id.
        @raise KeyError: If the job id cannot be found.
        @return: A C{bool} indicating whether the job has finished.
        """
        pass

    def failed(self, jobId: int) -> bool:
        """
        Did a job fail?

        @param jobId: An C{int} job id.
        @raise KeyError: If the job id cannot be found.
        @return: A C{bool} indicating whether the job failed.
        """
        pass

    def completed(self, jobId: int) -> bool:
        """
        Did a job complete?

        @param jobId: An C{int} job id.
        @raise KeyError: If the job id cannot be found.
        @return: A C{bool} indicating whether the job completed.
        """
        pass

    def state(self, jobId: int) -> str:
        """
        Get a job's state.

        @param jobId: An C{int} job id.
        @raise KeyError: If the job id cannot be found.
        @return: The C{str} job state.
        """
        pass

    def summarize(self, jobId: int) -> str:
        """
        Summarize a job's state.

        @param jobId: An C{int} job id.
        @raise KeyError: If the job has not yet terminated.
        @return: a C{str} describing the job's state.
        """
        pass
