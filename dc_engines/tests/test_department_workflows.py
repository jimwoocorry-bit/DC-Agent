from __future__ import annotations

from dc_engines.department_workflows import (
    DEFAULT_DEPARTMENT_WORKFLOWS,
    assess_material_intake,
    build_department_workflow_request,
    match_department_workflow,
    workflow_catalog,
)


def test_default_registry_covers_required_departments() -> None:
    names = {workflow.department_name for workflow in DEFAULT_DEPARTMENT_WORKFLOWS}

    assert names == {
        "总经办",
        "客户部",
        "策划",
        "品宣部",
        "执行运营",
        "综合部",
        "财务部",
    }


def test_department_and_text_match_best_scenario() -> None:
    match = match_department_workflow(
        employee_department="市场部",
        text="帮我做一份端午营销活动方案，包含渠道规划和 KPI",
    )

    assert match is not None
    assert match.department_id == "client_dept"
    assert match.scenario_id == "campaign_plan"
    assert "department_alias" in match.reasons
    assert "scenario_keyword" in match.reasons


def test_department_only_does_not_match_by_default() -> None:
    match = match_department_workflow(
        employee_department="市场部",
        text="你好，今天辛苦了",
    )

    assert match is None


def test_text_can_match_department_scenario_without_employee_profile() -> None:
    match = match_department_workflow(
        text="帮我整理一份报销发票材料检查清单和缺失材料提醒",
    )

    assert match is not None
    assert match.department_id == "finance"
    assert match.scenario_id == "reimbursement_invoice_check"


def test_finance_department_matches_budget_summary() -> None:
    match = match_department_workflow(
        employee_department="财务",
        text="帮我把本月费用明细做一个预算执行差异汇总",
    )

    assert match is not None
    assert match.department_id == "finance"
    assert match.scenario_id == "budget_cost_summary"


def test_legacy_department_ids_resolve_to_current_workflows() -> None:
    catalog = workflow_catalog()
    ids = {item["department_id"] for item in catalog}

    assert "client_dept" in ids
    assert "planning" in ids
    assert "general_affairs" in ids

    match = match_department_workflow(
        employee_department="strategy",
        text="帮我做一份竞品洞察和行动建议",
    )

    assert match is not None
    assert match.department_id == "planning"


def test_build_request_payload_contains_harness_requirements() -> None:
    match = match_department_workflow(
        employee_department="总经办",
        text="把昨天会议要点整理成正式会议纪要，列出决策和行动项",
    )

    assert match is not None
    request = build_department_workflow_request(
        match,
        conversation_id="conv_1",
        platform_id="巅池-Agent小助手",
        session_id="lark:chat_1",
        source="test",
        message_text="把昨天会议要点整理成正式会议纪要，列出决策和行动项",
        requester_meta={
            "requester_open_id": "ou_admin",
            "requester_department": "总经办",
        },
    )

    assert request.domain == "department_workflow:executive_office"
    assert request.title.startswith("部门工作流 | 总经办 | 会议纪要整理")
    assert request.payload["workflow_kind"] == "department_workflow"
    assert request.payload["department_id"] == "executive_office"
    assert request.payload["scenario_id"] == "meeting_minutes"
    assert request.payload["requester_open_id"] == "ou_admin"
    assert request.payload["required_inputs"][0]["key"] == "meeting_topic"
    assert {item["key"] for item in request.payload["expected_outputs"]} >= {
        "summary",
        "decisions",
        "action_items",
    }
    assert request.payload["truth_requirements"]
    assert request.payload["material_requirements"]


def test_material_assessment_marks_missing_inputs_without_materials() -> None:
    match = match_department_workflow(
        employee_department="市场部",
        text="帮我做一份端午营销活动方案",
    )

    assert match is not None
    assessment = assess_material_intake(match.scenario, "帮我做一份端午营销活动方案")

    assert assessment.status == "needs_materials"
    assert assessment.needs_followup is True
    assert {item.key for item in assessment.missing_required_inputs} >= {
        "brand_or_product",
        "goal",
        "audience",
    }


def test_request_payload_records_material_loop_state() -> None:
    match = match_department_workflow(
        employee_department="财务",
        text="这是发票截图 [image]，帮我整理报销材料检查清单",
    )

    assert match is not None
    request = build_department_workflow_request(
        match,
        conversation_id="conv_2",
        platform_id="巅池-Agent小助手",
        session_id="lark:chat_2",
        source="test",
        message_text="这是截图 [image]，帮我整理短视频拍摄脚本结构",
    )

    assert request.payload["material_status"] in {"partial", "ready"}
    assert request.payload["truth_status"] in {
        "needs_materials",
        "ready_for_execution",
    }
    assert request.payload["next_actions"]


def test_workflow_catalog_is_json_ready() -> None:
    catalog = workflow_catalog()

    assert len(catalog) == 7
    client = next(item for item in catalog if item["department_id"] == "client_dept")
    assert client["department_name"] == "客户部"
    assert client["scenarios"][0]["required_inputs"][0]["key"]
