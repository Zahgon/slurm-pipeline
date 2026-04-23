import pandas as pd
from typing import Union, Optional, Iterable
from pathlib import Path

from .base import SlurmPipelineBase
from .error import SpecificationError
from .sacct import SAcct
from .utils import secondsToTime, elapsedToSeconds


class SlurmPipelineStatus(SlurmPipelineBase):
    """
    Read a pipeline execution status specification and supply methods for
    examining job ids, step status, etc.

    @param specification: Either a C{str} or C{Path} giving the name of a file
        containing a JSON execution specification, or a C{dict} holding a correctly
        formatted execution specification.
    @param fieldNames: A C{str} of comma-separated job field names to obtain from
        sacct. If C{None}, a default set will be used (determined by sacct.py).
        See man sacct for the full list of possible field names.
    """

    def __init__(
        self, specification: Union[str, Path, dict], fieldNames: Optional[str] = None
    ) -> None:
        SlurmPipelineBase.__init__(self, specification)
        jobIds = self.jobs() | set(self.specification["startAfter"] or ())
        self.sacct = SAcct(jobIds, fieldNames=fieldNames)

    @staticmethod
    def checkSpecification(specification: dict) -> None:
        """
        Check an execution specification is as expected.

        @param specification: A C{dict} containing an execution specification.
        @raise SpecificationError: if there is anything wrong with the
            specification.
        """
        pass

    def finalJobs(self) -> set[int]:
        """
        Get the job ids emitted by the final steps of a specification.

        @return: A C{set} of C{int} job ids.
        """
        pass

    def finishedJobs(self) -> set[int]:
        """
        Get the ids of finished jobs emitted by a specification.

        @return: A C{set} of C{int} finished job ids.
        """
        pass

    def unfinishedJobs(self) -> set[int]:
        """
        Get the ids of unfinished jobs emitted by a specification.

        @return: A C{set} of C{int} unfinished job ids.
        """
        pass

    def jobs(self) -> set[int]:
        """
        Get the ids of all jobs emitted by a specification.

        @return: A C{set} of C{int} job ids.
        """
        pass

    def stepDependentJobIds(self, stepName: str) -> set[int]:
        """
        Which dependent jobs must a step wait on?

        @param stepName: The C{str} name of a step.
        @return: A C{set} of C{int} job ids that a step is dependent on.
        """
        pass

    def stepJobIds(self, stepName: str) -> set[int]:
        """
        Which jobs did a step emit?

        @param stepName: The C{str} name of a step.
        @return: A C{set} of C{int} emitted job ids for the step.
        """
        pass

    def _stepSummary(self, stepName: str) -> list[str]:
        """
        Collect information about a step.

        @param stepName: The C{str} name of a step.
        @return: A C{list} of C{str}s with information about the step.
        """
        pass

    def _stepsSummary(self) -> list[str]:
        """
        Collect information summarizing all steps.

        @return: A C{list} of C{str}s with information about all steps.
        """
        pass

    def toStr(self) -> str:
        """
        Get a printable summary of a status specification, including job
        status.

        @return: A C{str} representation of the status specification.
        """
        pass


class SlurmPipelineStatusCollection:
    """
    Manage SlurmPipelineStatus instances collected from the same pipeline.

    E.g., if you have a pipeline and you run ten samples through the pipeline, you
    can use this class to gather the SlurmPipelineStatus instances for each sample
    so you can treat them together. For this reason, the specifications passed must
    all result from running the same pipeline (i.e., have identical pipeline steps).

    @param specifications: An iterable of either a) C{str} or C{Path} instances, each
        giving the names of a file, containing a JSON execution specification, or b) a
        C{dict} holding a correctly formatted execution specification.
    @param names: If not C{None}, an iterable of C{str} names for the passed
        C{specifications}. These must be unique because they are used as dictionary
        keys. If C{None}, names "unnamed-1", "unnamed-2", etc. will be used.
    """

    def __init__(
        self,
        specifications: Iterable[Union[str, Path, dict]],
        names: Optional[Iterable[str]] = None,
    ) -> None:
        self.data = {}
        self.stepNames = None
        self.nonEmptyStepNames = []
        specifications = list(specifications)
        names = (
            list(names)
            if names
            else [f"unnamed-{i}" for i in range(len(specifications))]
        )

        if len(names) != len(specifications):
            raise ValueError(
                "The specifications and names lists are not the same lengths "
                f"({len(specifications)} != {len(names)})."
            )

        if len(set(names)) != len(names):
            raise ValueError(
                "The list of specification names contains at least one duplicate: "
                f"{names!r}."
            )

        for count, (specification, name) in enumerate(
            zip(specifications, names), start=1
        ):
            self.data[name] = SlurmPipelineStatus(specification)

            # Make sure the list of steps is the same for all specifications.
            theseSteps = list(self.data[name].specification["steps"])
            if self.stepNames is None:
                self.stepNames = theseSteps
            else:
                if self.stepNames != theseSteps:
                    raise ValueError(
                        f"The list of steps found in the first specification "
                        f"{self.stepNames!r} does not match that found in "
                        f"specification number {count}: {theseSteps!r}."
                    )

        assert self.stepNames is not None

        names = []
        steps = []
        tasks = []
        jobIds = []
        statuses = []
        nodes = []
        elapsed = []
        seconds = []

        for name, status in self.data.items():
            for stepName, stepInfo in status.specification["steps"].items():
                for taskName, taskJobIds in stepInfo["tasks"].items():
                    for jobId in taskJobIds:
                        sacct = status.sacct.jobs[jobId]
                        names.append(name)
                        steps.append(stepName)
                        tasks.append(taskName)
                        jobIds.append(jobId)
                        statuses.append(sacct["state"])
                        nodes.append(sacct["nodelist"])

                        elapsedStr = sacct["elapsed"]
                        elapsed.append(elapsedStr)
                        seconds.append(elapsedToSeconds(elapsedStr))

        self.nonEmptyStepNames = [
            stepName for stepName in self.stepNames if stepName in steps
        ]

        self.df = pd.DataFrame(
            {
                "name": names,
                "step": steps,
                "task": tasks,
                "jobId": jobIds,
                "status": statuses,
                "node": nodes,
                "elapsed": elapsed,
                "seconds": seconds,
            }
        )
