"""Base autonomous marketing agent with persistent task tracking, retries, and audit logging."""

from __future__ import annotations

import time
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from app.ai.base import AIResult
from app.ai.router import get_ai_router
from app.core.audit import record_audit
from app.models.entities import AgentTask, WorkspaceSettings


class BaseMarketingAgent:
    """Shared execution harness for all 8 specialized OpenMarketing agents."""

    agent_name: str = "base_agent"
    display_name: str = "Base Agent"
    role_code: str = "Agent"
    description: str = ""
    system_prompt: str = "You are a specialized autonomous marketing agent."
    default_task_kind: str = "generic"

    def run(
        self,
        db: Session,
        *,
        task_type: str,
        payload: Dict[str, Any],
        actor_id: Optional[int] = None,
        actor_email: str = "system",
        parent_workflow_id: Optional[int] = None,
        ai_provider: Optional[str] = None,
        max_retries: int = 2,
        untrusted_text: Optional[str] = None,
    ) -> AgentTask:
        """Execute an agent task with persistent state, retry handling, and audit trail."""
        ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
        if ws and ws.emergency_stop_active:
            task = AgentTask(
                agent_name=self.agent_name,
                task_type=task_type,
                status="cancelled",
                input_payload_json=payload,
                error_message=f"Blocked by Emergency Stop: {ws.emergency_stop_reason or 'Active'}",
                parent_workflow_id=parent_workflow_id,
                created_by=actor_id,
                max_retries=max_retries,
            )
            db.add(task)
            record_audit(
                db,
                action="agent.task.blocked_emergency_stop",
                resource_type="agent_task",
                actor_id=actor_id,
                actor_email=actor_email,
                actor_type="agent",
                status="blocked",
                details={"agent_name": self.agent_name, "task_type": task_type},
            )
            db.commit()
            db.refresh(task)
            return task

        effective_provider = ai_provider or (ws.default_ai_provider if ws else "auto")
        task = AgentTask(
            agent_name=self.agent_name,
            task_type=task_type,
            status="queued",
            input_payload_json=payload,
            parent_workflow_id=parent_workflow_id,
            created_by=actor_id,
            max_retries=max_retries,
        )
        db.add(task)
        db.commit()
        db.refresh(task)

        return self._execute_with_retries(
            db,
            task,
            payload=payload,
            actor_id=actor_id,
            actor_email=actor_email,
            effective_provider=effective_provider,
            untrusted_text=untrusted_text,
        )

    def retry_task(
        self,
        db: Session,
        task: AgentTask,
        *,
        actor_id: Optional[int] = None,
        actor_email: str = "system",
        ai_provider: Optional[str] = None,
    ) -> AgentTask:
        """Retry an existing failed agent task."""
        ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
        effective_provider = ai_provider or (ws.default_ai_provider if ws else "auto")
        task.status = "retrying"
        task.error_message = None
        db.commit()
        return self._execute_with_retries(
            db,
            task,
            payload=task.input_payload_json or {},
            actor_id=actor_id,
            actor_email=actor_email,
            effective_provider=effective_provider,
            untrusted_text=str((task.input_payload_json or {}).get("external_notes") or ""),
        )

    def _execute_with_retries(
        self,
        db: Session,
        task: AgentTask,
        *,
        payload: Dict[str, Any],
        actor_id: Optional[int],
        actor_email: str,
        effective_provider: str,
        untrusted_text: Optional[str],
    ) -> AgentTask:
        router = get_ai_router()
        attempt = 0
        last_error = ""

        while attempt <= task.max_retries:
            try:
                task.status = "running" if attempt == 0 else "retrying"
                task.started_at = task.started_at or datetime.now(timezone.utc)
                db.commit()

                # Support deterministic failure simulation for automated resilience testing
                if payload.get("_simulate_failure") and attempt < int(payload.get("_fail_times", 1)):
                    raise RuntimeError("Simulated transient upstream error for retry verification.")

                ai_result: AIResult = router.generate(
                    task_kind=self.default_task_kind,
                    system_prompt=self.system_prompt,
                    task_instruction=self.build_instruction(payload),
                    context=payload,
                    untrusted_text=untrusted_text,
                    provider_override=effective_provider,
                )

                output = self.post_process(db, ai_result, payload, actor_id)
                if ai_result.security_warnings:
                    output["security_warnings"] = ai_result.security_warnings

                task.status = "completed"
                task.output_payload_json = output
                task.structured_summary = ai_result.summary
                task.provider_used = ai_result.provider
                task.model_used = ai_result.model
                task.retries = attempt
                task.error_message = None
                task.completed_at = datetime.now(timezone.utc)

                record_audit(
                    db,
                    action=f"agent.{self.agent_name}.completed",
                    resource_type="agent_task",
                    resource_id=str(task.id),
                    actor_id=actor_id,
                    actor_email=actor_email,
                    actor_type="agent",
                    details={
                        "task_type": task.task_type,
                        "provider": ai_result.provider,
                        "retries": attempt,
                        "security_warnings": ai_result.security_warnings,
                    },
                )
                db.commit()
                db.refresh(task)
                return task
            except Exception as exc:
                last_error = str(exc)
                attempt += 1
                task.retries = min(attempt, task.max_retries)
                task.error_message = last_error
                if attempt <= task.max_retries:
                    time.sleep(0.05 * attempt)

        task.status = "failed"
        task.completed_at = datetime.now(timezone.utc)
        record_audit(
            db,
            action=f"agent.{self.agent_name}.failed",
            resource_type="agent_task",
            resource_id=str(task.id),
            actor_id=actor_id,
            actor_email=actor_email,
            actor_type="agent",
            status="error",
            details={"error": last_error, "retries": task.retries},
        )
        db.commit()
        db.refresh(task)
        return task

    def build_instruction(self, payload: Dict[str, Any]) -> str:
        return f"Execute {self.display_name} structured analysis using the provided parameters."

    def post_process(
        self,
        db: Session,
        ai_result: AIResult,
        payload: Dict[str, Any],
        actor_id: Optional[int],
    ) -> Dict[str, Any]:
        return ai_result.data
