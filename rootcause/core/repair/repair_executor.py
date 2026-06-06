"""Execute multi-step repair suites with logging, restore points, and progress."""

from __future__ import annotations

import logging
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from rootcause.config import LOGS_DIR
from rootcause.core.repair.repair_models import RepairStep, RepairSuite

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[dict[str, Any]], None]

CREATE_NO_WINDOW = subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0


class RepairExecutor:
    """Runs repair suites step-by-step with file logging and progress reporting."""

    def __init__(self) -> None:
        self._log_dir = LOGS_DIR / "repairs"
        self._log_dir.mkdir(parents=True, exist_ok=True)
        self._progress_callback: ProgressCallback | None = None
        self._log_lines: list[str] = []
        self._log_path: Path | None = None

    def set_progress_callback(self, callback: ProgressCallback | None) -> None:
        self._progress_callback = callback

    def execute(
        self,
        suite: RepairSuite,
        *,
        create_restore_point: bool | None = None,
    ) -> dict[str, Any]:
        self._log_lines = []
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        self._log_path = self._log_dir / f"{suite.id}_{stamp}.log"
        self._log(f"=== RootCause Repair Suite: {suite.name} ===")
        self._log(f"Started: {datetime.now(timezone.utc).isoformat()}")
        self._log(f"Steps: {suite.step_count} | Risk: {suite.risk_level}")

        should_restore = (
            suite.create_restore_point if create_restore_point is None else create_restore_point
        )

        completed_weight = 0
        total_weight = suite.total_weight
        step_results: list[dict[str, Any]] = []
        failed = False
        error_msg = ""

        steps = list(suite.steps)
        if should_restore and not any(s.step_type == "restore_point" for s in steps):
            steps.insert(0, RepairStep(
                id="auto_restore_point",
                name="Create System Restore Point",
                description="Automatic restore point before repair suite execution.",
                step_type="restore_point",
                weight=2,
            ))

        for index, step in enumerate(steps, start=1):
            percent = int((completed_weight / total_weight) * 100)
            self._emit({
                "phase": "running",
                "step_index": index,
                "step_total": len(steps),
                "step_id": step.id,
                "step_name": step.name,
                "percent": percent,
                "message": f"Step {index}/{len(steps)}: {step.name}",
            })

            self._log(f"\n--- Step {index}/{len(steps)}: {step.name} ---")
            self._log(step.description)

            try:
                output = self._run_step(step)
                step_results.append({
                    "step_id": step.id,
                    "name": step.name,
                    "success": True,
                    "output": output[:8000],
                })
                self._log(output or "(no output)")

                if step.verify_powershell:
                    verify_out = self._run_powershell(step.verify_powershell, 120, optional=True)
                    self._log(f"Verification: {verify_out[:2000]}")

            except Exception as exc:
                step_results.append({
                    "step_id": step.id,
                    "name": step.name,
                    "success": False,
                    "error": str(exc),
                })
                self._log(f"ERROR: {exc}")
                if not step.optional:
                    failed = True
                    error_msg = f"Step '{step.name}' failed: {exc}"
                    break

            completed_weight += step.weight
            percent = int((completed_weight / total_weight) * 100)
            self._emit({
                "phase": "step_complete",
                "step_index": index,
                "step_total": len(steps),
                "step_id": step.id,
                "step_name": step.name,
                "percent": min(percent, 99),
                "message": f"Completed: {step.name}",
            })

        self._write_log_file()
        final_percent = 100 if not failed else int((completed_weight / total_weight) * 100)

        result = {
            "success": not failed,
            "repair_id": suite.id,
            "name": suite.name,
            "log_path": str(self._log_path),
            "output": "\n".join(self._log_lines),
            "step_results": step_results,
            "steps_completed": sum(1 for s in step_results if s.get("success")),
            "steps_total": len(steps),
            "percent": final_percent,
            "expected_outcome": suite.expected_outcome,
            "post_repair_notes": suite.post_repair_notes,
        }
        if failed:
            result["error"] = error_msg

        self._emit({
            "phase": "completed" if not failed else "failed",
            "percent": final_percent,
            "message": "Repair suite finished" if not failed else error_msg,
            **result,
        })
        return result

    def _run_step(self, step: RepairStep) -> str:
        if step.step_type == "restore_point":
            return self._create_restore_point(step.name)
        if step.step_type == "log_only":
            if step.powershell:
                return self._run_powershell(step.powershell, min(step.timeout, 120))
            if step.command:
                return self._run_command(step.command, min(step.timeout, 120))
            return step.description
        if step.step_type == "verification":
            if step.verify_powershell:
                return self._run_powershell(step.verify_powershell, step.timeout, optional=step.optional)
            if step.powershell:
                return self._run_powershell(step.powershell, step.timeout, optional=step.optional)
            if step.command:
                return self._run_command(step.command, step.timeout)
            return "Verification step (no command configured)"
        if step.powershell:
            return self._run_powershell(step.powershell, step.timeout, optional=step.optional)
        if step.command:
            return self._run_command(step.command, step.timeout)
        return "No action configured for step"

    def _create_restore_point(self, description: str) -> str:
        ps = (
            f"$desc = 'RootCause: {description}'\n"
            "try {\n"
            "  Enable-ComputerRestore -Drive 'C:\\' -ErrorAction SilentlyContinue\n"
            "  Checkpoint-Computer -Description $desc -RestorePointType MODIFY_SETTINGS\n"
            "  'Restore point created successfully on C:\\'\n"
            "} catch {\n"
            "  'Restore point creation failed (System Restore may be disabled): ' + $_.Exception.Message\n"
            "}"
        )
        return self._run_powershell(ps, timeout=180, optional=True)

    def _run_command(self, command: list[str], timeout: int) -> str:
        self._log(f"CMD: {' '.join(command)}")
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        output = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0:
            raise RuntimeError(f"Exit code {result.returncode}: {output[:1500]}")
        return output

    def _run_powershell(self, script: str, timeout: int, *, optional: bool = False) -> str:
        self._log(f"PowerShell: {script[:200]}...")
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True,
            text=True,
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        output = (result.stdout or "") + (result.stderr or "")
        if result.returncode != 0 and not optional:
            raise RuntimeError(f"PowerShell exit {result.returncode}: {output[:1500]}")
        return output

    def _log(self, line: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        entry = f"[{ts}] {line}"
        self._log_lines.append(entry)
        logger.info("Repair: %s", line)
        self._emit({"log_line": entry})

    def _emit(self, payload: dict[str, Any]) -> None:
        if self._progress_callback:
            self._progress_callback(payload)

    def _write_log_file(self) -> None:
        if self._log_path:
            self._log_path.write_text("\n".join(self._log_lines), encoding="utf-8")
