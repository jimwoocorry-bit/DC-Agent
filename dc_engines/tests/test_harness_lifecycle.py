"""harness 引擎 task 生命周期单元测试。

覆盖：
- create_task → pending
- mark_in_progress → in_progress
- complete_task → completed（含 result dict）
- fail_task → failed（含 reason）
- mark_review_required + approve_task → approved
- mark_review_required + reject_task → rejected
- list_tasks_for_conversation 排序 / 过滤
"""

from __future__ import annotations

from pathlib import Path

import pytest_asyncio
from dc_engines.harness.contracts import HarnessTaskCreateRequest
from dc_engines.harness.engine import HarnessEngine
from dc_engines.harness.task_store import HarnessTaskStore
from dc_engines.harness.workflows import (
    build_workflow_plan,
    create_workflow_request,
    validate_workflow_result,
)


@pytest_asyncio.fixture
async def harness_engine(tmp_path: Path) -> HarnessEngine:
    store = HarnessTaskStore(str(tmp_path / "harness.db"))
    await store.initialize()
    return HarnessEngine(store)


def _make_request(
    title: str = "测试任务",
    conversation_id: str = "conv_1",
    payload: dict | None = None,
) -> HarnessTaskCreateRequest:
    return HarnessTaskCreateRequest(
        title=title,
        conversation_id=conversation_id,
        platform_id="lark",
        session_id="lark:user_1",
        domain="marketing",
        payload=payload or {"workflow_kind": "marketing_plan"},
    )


async def test_create_task_starts_pending(harness_engine: HarnessEngine) -> None:
    task = await harness_engine.create_task(_make_request())
    assert task.status == "pending"
    assert task.title == "测试任务"
    assert task.conversation_id == "conv_1"
    assert task.payload["workflow_kind"] == "marketing_plan"


async def test_mark_in_progress(harness_engine: HarnessEngine) -> None:
    task = await harness_engine.create_task(_make_request())
    updated = await harness_engine.mark_in_progress(task.task_id, note="开始处理")
    assert updated.status == "in_progress"


async def test_complete_task(harness_engine: HarnessEngine) -> None:
    task = await harness_engine.create_task(_make_request())
    await harness_engine.mark_in_progress(task.task_id)
    completed = await harness_engine.complete_task(
        task.task_id,
        result={"summary": "搞定", "output_url": "/tmp/out.md"},
    )
    assert completed.status == "completed"
    assert completed.result.get("summary") == "搞定"


async def test_fail_task(harness_engine: HarnessEngine) -> None:
    task = await harness_engine.create_task(_make_request())
    await harness_engine.mark_in_progress(task.task_id)
    failed = await harness_engine.fail_task(task.task_id, reason="LLM 超时")
    assert failed.status == "failed"


async def test_approve_workflow(harness_engine: HarnessEngine) -> None:
    """approve_task 写 review record，task 自身 status 不变（保留 review_required，
    表示已审过；业务下一步要 complete_task 推到 completed）。
    HarnessTaskStatus 合法值: pending/in_progress/blocked/review_required/completed/cancelled/failed
    """
    task = await harness_engine.create_task(_make_request())
    await harness_engine.mark_in_progress(task.task_id)
    await harness_engine.mark_review_required(task.task_id, reviewer_note="待审核")

    review = await harness_engine.approve_task(
        task.task_id, reviewer_id="ou_boss", note="OK 发布"
    )
    assert review.decision == "approved"
    assert review.reviewer_id == "ou_boss"

    # task status 仍是 review_required（approve 不推进，只盖审章；下一步需要 complete_task）
    reloaded = await harness_engine.store.get_task(task.task_id)
    assert reloaded is not None
    assert reloaded.status == "review_required"


async def test_reject_workflow(harness_engine: HarnessEngine) -> None:
    """reject_task 写 review record + 把 task status 推到 'blocked'（不是 'rejected'，
    rejected 是 ReviewDecision 字段，不是 TaskStatus）。"""
    task = await harness_engine.create_task(_make_request())
    await harness_engine.mark_in_progress(task.task_id)
    await harness_engine.mark_review_required(task.task_id)

    review = await harness_engine.reject_task(
        task.task_id, reviewer_id="ou_boss", note="不够细"
    )
    assert review.decision == "rejected"
    assert review.note == "不够细"

    reloaded = await harness_engine.store.get_task(task.task_id)
    assert reloaded is not None
    assert reloaded.status == "blocked"


async def test_list_tasks_for_conversation_order(harness_engine: HarnessEngine) -> None:
    # 3 个 task 在同一 conversation
    for i in range(3):
        await harness_engine.create_task(
            _make_request(title=f"task #{i}", conversation_id="conv_x")
        )
    # 别的 conversation 也加一个，确保 filter 生效
    await harness_engine.create_task(
        _make_request(title="不该出现", conversation_id="conv_y")
    )

    tasks = await harness_engine.store.list_tasks_for_conversation("conv_x", limit=5)
    assert len(tasks) == 3
    titles = [t.title for t in tasks]
    assert "不该出现" not in titles


async def test_payload_carries_requester_meta(harness_engine: HarnessEngine) -> None:
    """workflow_intent_plugin 集成 employee_directory 后会塞 requester_*；
    验证 payload 字段透传到 task 不丢。"""
    payload = {
        "workflow_kind": "marketing_plan",
        "requester_open_id": "ou_zhangsan",
        "requester_display_name": "张三",
        "requester_department": "业务部",
    }
    task = await harness_engine.create_task(_make_request(payload=payload))
    assert task.payload["requester_display_name"] == "张三"
    assert task.payload["requester_department"] == "业务部"
    assert task.payload["requester_open_id"] == "ou_zhangsan"

    # reload from db 也得有
    reloaded = await harness_engine.store.get_task(task.task_id)
    assert reloaded is not None
    assert reloaded.payload["requester_display_name"] == "张三"


async def test_create_task_attaches_harness_guardrails(
    harness_engine: HarnessEngine,
) -> None:
    task = await harness_engine.create_task(
        _make_request(
            title="给老板看前先确认私聊内容",
            payload={
                "workflow_kind": "project_followup",
                "brief": "老板要结论先行，同事执行风险先别发群里",
                "message_text": "私聊里提到预算和客户数据，需要确认来源。",
            },
        )
    )

    guardrails = task.payload["guardrails"]
    assert guardrails["policy_version"] == "2026-05-21"
    assert "boss_formal_address_required" in guardrails["required_rules"]
    assert "colleague_persona_boundary_required" in guardrails["required_rules"]
    assert "private_chat_scope_required" in guardrails["required_rules"]
    assert "business_fact_source_required" in guardrails["required_rules"]
    assert "boss_skill_candidate" in guardrails["routing_hints"]
    assert "colleague_skill_candidate" in guardrails["routing_hints"]

    events = await harness_engine.store.list_events(task.task_id)
    assert any(event.event_type == "guardrails_attached" for event in events)


def test_employee_memory_identity_audit_workflow_is_registered() -> None:
    plan = build_workflow_plan(
        "employee_memory_identity_audit",
        "检查杨总称呼和员工记忆注入",
        source="concierge_feature",
        message_text="检查员工记忆和杨总称呼护栏",
    )

    assert plan.workflow_kind == "employee_memory_identity_audit"
    assert plan.domain == "employee_memory"
    assert plan.title.startswith("员工身份记忆治理审计")
    assert plan.payload["required_outputs"] == [
        "entrypoint_coverage",
        "identity_policy",
        "memory_eval",
        "boss_guard",
        "regression_cases",
        "next_actions",
    ]


def test_employee_memory_identity_audit_workflow_validation() -> None:
    request = create_workflow_request(
        "employee_memory_identity_audit",
        "灰度验收员工记忆护栏",
        conversation_id="conv_identity",
        platform_id="巅池-Agent小助手",
        session_id="session_identity",
        source="test",
        message_text="员工记忆灰度",
    )
    validation = validate_workflow_result(
        request.payload,
        {
            "entrypoint_coverage": "飞书日常 LLM hook 已覆盖",
            "identity_policy": "已定义固定称呼和敬语策略",
            "memory_eval": "身份覆盖、长期记忆、画像覆盖均可评估",
            "boss_guard": "杨总回复出口自检已启用",
            "regression_cases": ["直呼姓名纠偏", "普通员工不误改"],
            "next_actions": ["飞书真机灰度"],
        },
    )

    assert request.domain == "employee_memory"
    assert validation is not None
    assert validation.workflow_kind == "employee_memory_identity_audit"
    assert validation.is_valid is True


def test_employee_memory_identity_audit_validation_requires_all_outputs() -> None:
    request = create_workflow_request(
        "employee_memory_identity_audit",
        "检查缺项",
        conversation_id="conv_identity",
        platform_id="巅池-Agent小助手",
        session_id="session_identity",
        source="test",
        message_text="员工记忆灰度",
    )
    validation = validate_workflow_result(
        request.payload,
        {"identity_policy": "已定义"},
    )

    assert validation is not None
    assert validation.is_valid is False
    assert validation.missing_outputs == [
        "entrypoint_coverage",
        "memory_eval",
        "boss_guard",
        "regression_cases",
        "next_actions",
    ]
