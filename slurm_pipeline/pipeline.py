import os
from os import path, environ
import re
import time
import subprocess
from collections import defaultdict
from getpass import getuser
from subprocess import DEVNULL
from typing import Optional, Iterable

from .base import SlurmPipelineBase
from .error import SchedulingError, SpecificationError


class SlurmPipeline(SlurmPipelineBase):
    """
    Read a pipeline execution specification and make it possible to schedule
    it via SLURM.
    """

    # In task script output, look for lines of the form
    #   TASK: NAME 297483 297485 297490
    # containing a task name (with no spaces) followed by zero or more numeric
    # job ids. The following regex just matches 'TASK' and the task name.
    TASK_NAME_LINE = re.compile(r"^TASK:\s*(\S+)")

    # Limits on the --nice argument to sbatch. In later SLURM versions the
    # limits are +/-2147483645. See https://slurm.schedmd.com/sbatch.html
    NICE_HIGHEST = -10000
    NICE_LOWEST = 10000

    ENV_VARS = (
        "SP_DEPENDENCY_ARG",
        "SP_FORCE",
        "SP_NICE_ARG",
        "SP_SKIP",
        "SP_ORIGINAL_ARGS",
    )

    @staticmethod
    def checkSpecification(specification: dict) -> None:
        """
        Check an execution specification is as expected.

        @param specification: A C{dict} containing an execution specification.
        @raise SpecificationError: if there is anything wrong with the
            specification.
        """
        pass

    def schedule(
        self,
        force: bool = False,
        firstStep: Optional[str] = None,
        lastStep: Optional[str] = None,
        sleep: float = 0.0,
        scriptArgs: Optional[Iterable[str]] = None,
        skip: Optional[Iterable[str]] = None,
        startAfter: Optional[Iterable[int]] = None,
        nice: Optional[int] = None,
        printOutput: bool = False,
    ) -> dict:
        """
        Schedule the running of our execution specification.

        @param force: If C{True}, step scripts will be told (via the
            environment variable SP_FORCE=1) that they may overwrite
            pre-existing result files. I.e., that --force was used on the
            slurm-pipeline.py command line.
        @param firstStep: If not C{None}, the name of the first specification
            step to execute. Earlier steps will actually be executed but they
            will have SP_SKIPE=1 in their environment, allowing them to not
            do actual work (while still emitting task names without job
            numbers so that later steps receive the correct tasks to operate
            on.
        @param lastStep: If not C{None}, the name of the last specification
            step to execute. See above docs for C{firstStep} for how this
            affects the calling of step scripts.
        @param sleep: Gives the C{float} number of seconds to sleep for between
            running step scripts. This can be used to allow a distributed file
            system to settle, so that jobs that have been scheduled can be seen
            when used as dependencies in later invocations of sbatch. Pass 0.0
            for no sleep.
        @param scriptArgs: A C{list} of C{str} arguments that should be put on
            the command line of all steps that have no dependencies.
        @param skip: An iterable of C{str} step names that should be skipped.
            Those step scripts will still be run, but will have C{SP_SKIP=1}
            in their environment. Steps may also be skipped by using
            C{skip: "true"} in the pipeline specification file.
        @param startAfter: A C{list} of C{int} job ids that must complete
            (either successully or unsuccessully, it doesn't matter) before
            steps in the current specification may start. If C{None}, steps in
            the current specification may start immediately.
        @param nice: An C{int} nice (priority) value, in the range
            self.NICE_HIGHEST to self.NICE_LOWEST. Note that only
            privileged users can specify a negative adjustment.
        @param printOutput: If C{True}, print the output of each step.
        @raise SchedulingError: If there is a problem with the first, last, or
            skipped steps, as determined by self._checkRuntime. ValueError if
            C{nice} is not numeric or is out of its allowed range.
        @return: A specification C{dict}. This is a copy of the original
            specification, updated with information about this scheduling.
        """
        pass

    def _scheduleStep(
        self,
        stepName: str,
        steps: dict,
        scriptArgs: Iterable[str],
        skip: bool,
        startAfter: Optional[Iterable[int]],
    ) -> None:
        """
        Schedule a single execution step.

        @param stepName: A C{str} step name.
        @param steps: A C{dict} of steps.
        @param scriptArgs: A C{list} of C{str} arguments that should be put on
            the command line of all steps that have no dependencies.
        @param skip: If C{True}, the step should be skipped, which will be
            indicated to the script by SP_SKIP=1 in its environment. SP_SKIP
            will be 0 in non-skipped steps. It is up to the script, which is
            run in either case, to decide how to behave.
        @param startAfter: A C{list} of C{int} job ids that must complete
            (either successully or unsuccessully, it doesn't matter) before
            steps in the current specification may start. If C{None}, steps in
            the current specification may start immediately.
        """
        pass

    def _runStepScript(self, step: dict, args: list[str], env: dict) -> None:
        """
        Run the script for a step, using a given environment and parse its
        output for tasks it scheduled via sbatch.

        @param step: A C{dict} with a job specification.
        @param env: A C{str} key to C{str} value environment for the script.
        @param args: A C{list} of command-line arguments.
        @raise SchedulingError: If a script outputs a task name more than once
            or if the step script cannot be executed.
        """
        pass

    def _checkRuntime(
        self,
        steps: dict,
        firstStep: Optional[str] = None,
        lastStep: Optional[str] = None,
        skip: Optional[set[str]] = None,
        nice: Optional[int] = None,
    ) -> None:
        """
        Check that a proposed scheduling makes sense.

        @param steps: An C{OrderedDict} of specification steps, keyed by step
            name.
        @param firstStep: If not C{None}, the name of the first specification
            step to execute.
        @param lastStep: If not C{None}, the name of the last specification
            step to execute.
        @param skip: A C{set} of C{str} step names that should be skipped.
        @param nice: An C{int} nice (priority) value, in the range
            self.NICE_HIGHEST to self.NICE_LOWEST. Note that only privileged
            users can specify a negative adjustment.
        @raise SchedulingError: if the last step occurs before the first, if
            the last or first step are unknown, if asked to skip a
            non-existent step, or if C{nice} is not numeric or is out of its
            allowed range (see above).
        @return: An C{OrderedDict} keyed by specification step name,
            with values that are step C{dict}s. This provides convenient /
            direct access to steps by name.
        """
        pass
