from __future__ import annotations

from .contracts import DepartmentWorkflow, OutputSpec, RequiredInput, Scenario


def _input(
    key: str,
    label: str,
    description: str = "",
    *,
    required: bool = True,
    examples: tuple[str, ...] = (),
) -> RequiredInput:
    return RequiredInput(
        key=key,
        label=label,
        description=description,
        required=required,
        examples=examples,
    )


def _output(
    key: str,
    label: str,
    description: str = "",
    *,
    format_hint: str = "",
) -> OutputSpec:
    return OutputSpec(
        key=key,
        label=label,
        description=description,
        format_hint=format_hint,
    )


DEFAULT_DEPARTMENT_WORKFLOWS: tuple[DepartmentWorkflow, ...] = (
    DepartmentWorkflow(
        department_id="client_dept",
        department_name="客户部",
        aliases=(
            "客户部",
            "客户",
            "市场部",
            "市场",
            "营销",
            "业务部",
            "商务市场",
            "marketing",
        ),
        functional_focus=("客户触达", "客户邀约", "渠道转化", "活动复盘"),
        training_focus=("客户问候邮件", "节日营销方案", "渠道推广计划", "KPI 拆解"),
        scenarios=(
            Scenario(
                scenario_id="customer_greeting",
                name="客户触达文案",
                description="面向客户或渠道伙伴生成可直接发送的触达话术。",
                keywords=(
                    "客户问候",
                    "问候邮件",
                    "客户消息",
                    "vip",
                    "私域",
                    "客户触达",
                ),
                required_inputs=(
                    _input("audience", "目标客户", "客户类型、等级或行业。"),
                    _input("occasion", "触达场景", "节日、活动、回访或续约节点。"),
                    _input(
                        "offer",
                        "业务信息",
                        "权益、活动、产品或合作信息。",
                        required=False,
                    ),
                    _input("tone", "语气", "正式、亲切、活泼等。", required=False),
                ),
                expected_outputs=(
                    _output(
                        "message_draft", "可发送文案", format_hint="短消息或邮件正文"
                    ),
                    _output("subject_options", "标题备选", format_hint="3-5 条"),
                    _output("followup_actions", "后续动作"),
                ),
                truth_requirements=("不得编造优惠、价格、客户身份或合作承诺。",),
                material_requirements=(
                    "如涉及具体活动，需要提供活动时间、权益和适用客户范围。",
                ),
                test_task_directions=("端午 VIP 客户问候邮件", "老客户续约回访话术"),
            ),
            Scenario(
                scenario_id="campaign_plan",
                name="营销活动方案",
                description="把目标、受众、渠道、节奏和指标组织成活动方案。",
                keywords=(
                    "营销计划",
                    "推广计划",
                    "营销方案",
                    "活动方案",
                    "渠道规划",
                    "campaign",
                ),
                required_inputs=(
                    _input("brand_or_product", "品牌/产品"),
                    _input("goal", "业务目标", examples=("拉新", "促活", "线索收集")),
                    _input("audience", "目标受众"),
                    _input("budget", "预算", required=False),
                    _input("timeline", "周期", required=False),
                ),
                expected_outputs=(
                    _output("strategy", "策略主线"),
                    _output("channels", "渠道打法"),
                    _output("timeline", "执行节奏"),
                    _output("kpis", "指标建议"),
                    _output("risks", "风险与前置条件"),
                ),
                truth_requirements=(
                    "预算、销量、投放效果只能基于用户提供材料或明确标注为假设。",
                ),
                material_requirements=(
                    "建议提供品牌资料、既往投放数据、预算区间和目标人群。",
                ),
                test_task_directions=("端午营销活动全案", "新品推广渠道规划"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="brand_publicity",
        department_name="品宣部",
        aliases=("品宣部", "品宣", "品牌部", "宣发", "品牌宣传", "branding", "film"),
        functional_focus=("品牌表达", "海报文案", "社媒内容", "传播口径"),
        training_focus=("海报创意", "品牌调性", "社媒标题", "传播物料检查"),
        scenarios=(
            Scenario(
                scenario_id="poster_copy",
                name="海报/物料文案创意",
                description="围绕受众、卖点和调性生成多方向创意文案。",
                keywords=("海报", "物料", "文案创意", "slogan", "标题", "视觉文案"),
                required_inputs=(
                    _input("topic", "主题"),
                    _input("audience", "受众"),
                    _input("brand_tone", "品牌调性", required=False),
                    _input("selling_points", "核心卖点", required=False),
                ),
                expected_outputs=(
                    _output("creative_directions", "创意方向", format_hint="3 个方向"),
                    _output("copy_options", "文案备选"),
                    _output("visual_notes", "视觉建议"),
                    _output("compliance_notes", "注意事项"),
                ),
                truth_requirements=("不得虚构产品功效、奖项或品牌背书。",),
                material_requirements=(
                    "建议提供品牌口径、产品卖点、画面尺寸和禁用词。",
                ),
                test_task_directions=("端午海报文案创意", "活动主视觉标题备选"),
            ),
            Scenario(
                scenario_id="social_content",
                name="社媒传播内容",
                description="生成适合不同平台的传播标题、正文和互动设计。",
                keywords=("小红书", "抖音", "微博", "公众号", "社媒", "传播", "种草"),
                required_inputs=(
                    _input("platform", "发布平台"),
                    _input("topic", "内容主题"),
                    _input("audience", "目标受众", required=False),
                    _input("material", "素材信息", required=False),
                ),
                expected_outputs=(
                    _output("post_outline", "内容结构"),
                    _output("headline_options", "标题备选"),
                    _output("body_copy", "正文草稿"),
                    _output("interaction_hook", "互动引导"),
                ),
                truth_requirements=("热点和平台规则不确定时应标注需要复核。",),
                material_requirements=("如需跟热点，需要提供热点来源或允许实时查询。",),
                test_task_directions=("小红书种草笔记框架", "抖音短内容标题"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="planning",
        department_name="策划",
        aliases=("策划", "策划部", "策略部", "策略", "战略", "规划", "strategy"),
        functional_focus=("策略框架", "项目研判", "汇报结构", "洞察沉淀"),
        training_focus=("项目进度框架", "策略提案结构", "用户洞察", "竞品拆解"),
        scenarios=(
            Scenario(
                scenario_id="project_progress_framework",
                name="项目进度汇报框架",
                description="把项目现状整理成适合汇报的进度、风险和下一步。",
                keywords=(
                    "项目进度",
                    "跟进框架",
                    "进度汇报",
                    "项目跟进",
                    "周报",
                    "复盘",
                ),
                required_inputs=(
                    _input("project_name", "项目名称"),
                    _input("current_status", "当前状态"),
                    _input("milestones", "关键节点", required=False),
                    _input("blockers", "风险/阻塞", required=False),
                ),
                expected_outputs=(
                    _output("progress", "进度摘要"),
                    _output("risks", "风险判断"),
                    _output("decisions_needed", "待决策事项"),
                    _output("next_actions", "下一步动作"),
                ),
                truth_requirements=("项目进度、负责人和时间节点必须来自用户材料。",),
                material_requirements=(
                    "建议提供项目背景、当前进展、历史纪要或任务清单。",
                ),
                test_task_directions=("本周项目进度跟进框架", "项目复盘汇报结构"),
            ),
            Scenario(
                scenario_id="insight_brief",
                name="洞察/竞品简报",
                description="围绕问题拆出洞察、证据、机会点和行动建议。",
                keywords=("洞察", "竞品", "拆解", "分析", "策略", "机会点", "人群"),
                required_inputs=(
                    _input("question", "核心问题"),
                    _input("market_or_competitor", "市场/竞品对象", required=False),
                    _input("evidence", "已有材料", required=False),
                ),
                expected_outputs=(
                    _output("key_findings", "关键发现"),
                    _output("evidence_map", "证据链"),
                    _output("opportunities", "机会点"),
                    _output("recommendations", "建议动作"),
                ),
                truth_requirements=("没有证据时需要明确写出假设，不得伪造数据来源。",),
                material_requirements=(
                    "建议提供竞品链接、用户反馈、销售数据或调研摘要。",
                ),
                test_task_directions=("竞品活动拆解", "目标人群洞察框架"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="executive_office",
        department_name="总经办",
        aliases=("总经办", "办公室", "总办", "行政办", "总经理办公室"),
        functional_focus=("会议纪要", "决策跟进", "制度通知", "跨部门协调"),
        training_focus=("正式纪要", "决策事项追踪", "通知公告", "老板视角摘要"),
        scenarios=(
            Scenario(
                scenario_id="meeting_minutes",
                name="会议纪要整理",
                description="把会议讨论整理为正式纪要、决策和待办。",
                keywords=(
                    "会议纪要",
                    "会议要点",
                    "正式纪要",
                    "会议整理",
                    "决议",
                    "纪要",
                ),
                required_inputs=(
                    _input("meeting_topic", "会议主题"),
                    _input("raw_notes", "原始记录"),
                    _input("attendees", "参会人", required=False),
                ),
                expected_outputs=(
                    _output("summary", "会议摘要"),
                    _output("decisions", "决策事项"),
                    _output("action_items", "行动项"),
                    _output("open_questions", "遗留问题"),
                ),
                truth_requirements=(
                    "不得新增会议中未出现的决策、人员承诺或截止时间。",
                ),
                material_requirements=(
                    "建议提供聊天记录、录音转写、参会人和会议背景。",
                ),
                test_task_directions=("昨天会议要点正式纪要", "老板会议决策追踪表"),
            ),
            Scenario(
                scenario_id="announcement_notice",
                name="通知/公告起草",
                description="生成正式、清晰、低歧义的内部通知。",
                keywords=("通知", "公告", "制度", "安排", "发文", "内部信"),
                required_inputs=(
                    _input("topic", "通知主题"),
                    _input("audience", "通知对象"),
                    _input("policy_or_action", "要求/安排"),
                    _input("deadline", "时间要求", required=False),
                ),
                expected_outputs=(
                    _output("notice_draft", "通知正文"),
                    _output("key_points", "要点清单"),
                    _output("faq", "可能追问", format_hint="可选"),
                ),
                truth_requirements=("涉及制度、奖惩和人事安排必须以原文材料为准。",),
                material_requirements=(
                    "建议提供制度依据、执行范围、发布时间和联系人。",
                ),
                test_task_directions=("内部活动通知", "制度调整公告草稿"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="execution_ops",
        department_name="执行运营",
        aliases=("执行运营", "运营", "执行", "项目执行", "运营部", "operations"),
        functional_focus=("任务拆解", "排期推进", "现场执行", "风险闭环"),
        training_focus=("执行步骤", "时间节点", "负责人拆分", "风险预案"),
        scenarios=(
            Scenario(
                scenario_id="execution_plan",
                name="执行排期拆解",
                description="把活动或项目拆成可执行步骤、负责人和时间节点。",
                keywords=("拆解", "执行步骤", "时间节点", "排期", "执行计划", "落地"),
                required_inputs=(
                    _input("project_or_event", "项目/活动"),
                    _input("deadline", "最终时间"),
                    _input("owners", "参与角色", required=False),
                    _input("constraints", "限制条件", required=False),
                ),
                expected_outputs=(
                    _output("work_breakdown", "任务拆解"),
                    _output("timeline", "时间排期"),
                    _output("owner_matrix", "负责人矩阵"),
                    _output("risk_controls", "风险预案"),
                ),
                truth_requirements=(
                    "负责人、场地、预算和截止时间不明确时需要标注待确认。",
                ),
                material_requirements=(
                    "建议提供活动 brief、人员分工、硬截止时间和交付物清单。",
                ),
                test_task_directions=("端午营销活动执行步骤", "线下活动排期与风险表"),
            ),
            Scenario(
                scenario_id="task_checklist",
                name="待办检查清单",
                description="把模糊任务转成检查清单和验收标准。",
                keywords=("待办", "清单", "检查表", "验收", "SOP", "流程"),
                required_inputs=(
                    _input("task_goal", "任务目标"),
                    _input("deliverables", "交付物", required=False),
                    _input("quality_bar", "验收标准", required=False),
                ),
                expected_outputs=(
                    _output("checklist", "检查清单"),
                    _output("acceptance_criteria", "验收标准"),
                    _output("handoff_notes", "交接说明"),
                ),
                truth_requirements=("验收标准不明确时应给出待确认字段。",),
                material_requirements=("建议提供历史 SOP、客户要求或交付模板。",),
                test_task_directions=("活动执行检查清单", "项目交接 SOP"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="general_affairs",
        department_name="综合部",
        aliases=("综合部", "综合", "行政", "行政综合", "办公室综合"),
        functional_focus=("行政通知", "内部协调", "资料归档", "服务答疑"),
        training_focus=("通知整理", "跨部门事项", "归档规范", "标准回复"),
        scenarios=(
            Scenario(
                scenario_id="admin_notice",
                name="行政通知/制度说明",
                description="把行政安排或内部规则整理为清晰通知、执行要点和 FAQ。",
                keywords=(
                    "行政通知",
                    "办公规则",
                    "制度说明",
                    "内部通知",
                    "领用",
                    "行政",
                ),
                required_inputs=(
                    _input("policy_or_arrangement", "制度/安排原文"),
                    _input("audience", "适用对象"),
                    _input("effective_time", "执行时间", required=False),
                    _input("contact", "联系人", required=False),
                ),
                expected_outputs=(
                    _output("notice_draft", "通知正文"),
                    _output("key_points", "执行要点"),
                    _output("faq", "常见问题"),
                    _output("open_questions", "待确认项"),
                ),
                truth_requirements=(
                    "制度条款、适用范围和执行时间必须来自用户提供材料。",
                ),
                material_requirements=(
                    "建议提供制度原文、适用范围、执行时间和联系人。",
                ),
                test_task_directions=("办公用品领用规则通知", "内部流程调整说明"),
            ),
            Scenario(
                scenario_id="coordination_digest",
                name="跨部门协调清单",
                description="把多方反馈整理为待办、负责人、截止时间和风险。",
                keywords=("跨部门", "协调", "反馈汇总", "待办", "负责人", "行政协调"),
                required_inputs=(
                    _input("coordination_topic", "协调事项"),
                    _input("raw_feedback", "各方反馈"),
                    _input("deadline", "截止时间", required=False),
                    _input("participants", "参与部门/人员", required=False),
                ),
                expected_outputs=(
                    _output("summary", "反馈摘要"),
                    _output("action_items", "待办清单"),
                    _output("owner_matrix", "负责人矩阵"),
                    _output("risks", "风险与待确认项"),
                ),
                truth_requirements=("不得新增未被确认的负责人、承诺或截止时间。",),
                material_requirements=(
                    "建议提供聊天记录、表单反馈、参与人员和目标时间。",
                ),
                test_task_directions=("团建安排反馈汇总", "跨部门事项推进表"),
            ),
        ),
    ),
    DepartmentWorkflow(
        department_id="finance",
        department_name="财务部",
        aliases=("财务", "财务部", "会计", "出纳", "财务管理"),
        functional_focus=("报销审核", "发票检查", "预算汇总", "费用分析"),
        training_focus=("报销材料检查", "发票缺项提醒", "费用分类", "预算执行汇总"),
        scenarios=(
            Scenario(
                scenario_id="reimbursement_invoice_check",
                name="报销/发票材料检查",
                description="把报销说明、票据信息和附件整理为缺项清单与复核提醒。",
                keywords=("报销", "发票", "票据", "付款", "附件", "缺项", "财务审核"),
                required_inputs=(
                    _input("expense_context", "费用事项", "报销或付款对应的业务事项。"),
                    _input(
                        "invoice_info",
                        "发票/票据信息",
                        "发票内容、金额、税号或附件摘要。",
                    ),
                    _input(
                        "policy_basis",
                        "制度依据",
                        "对应报销制度或审批要求。",
                        required=False,
                    ),
                    _input("approver", "审批人/部门", required=False),
                ),
                expected_outputs=(
                    _output("material_checklist", "材料检查清单"),
                    _output("missing_items", "缺失/待补充项"),
                    _output("risk_flags", "复核风险提示"),
                    _output("next_actions", "下一步处理建议"),
                ),
                truth_requirements=(
                    "金额、发票真伪、付款对象和审批结论必须由财务人员基于原始凭证确认。",
                ),
                material_requirements=(
                    "建议提供发票截图、报销说明、合同/订单、付款申请和公司制度依据。",
                ),
                test_task_directions=("报销发票材料检查清单", "付款申请缺项提醒"),
            ),
            Scenario(
                scenario_id="budget_cost_summary",
                name="预算/费用汇总",
                description="把费用明细整理为分类汇总、异常项和待确认问题。",
                keywords=("预算", "费用", "成本", "支出", "汇总", "对账", "预算执行"),
                required_inputs=(
                    _input("period", "统计周期"),
                    _input("expense_items", "费用明细"),
                    _input("budget_baseline", "预算口径", required=False),
                    _input("category_rules", "分类规则", required=False),
                ),
                expected_outputs=(
                    _output("cost_summary", "费用分类汇总"),
                    _output("variance_notes", "预算差异说明"),
                    _output("exceptions", "异常/待确认项"),
                    _output("report_draft", "汇报口径草稿"),
                ),
                truth_requirements=(
                    "费用数字必须来自用户提供明细，不得自行补数或替代财务核算。",
                ),
                material_requirements=(
                    "建议提供费用明细表、预算口径、科目分类规则和历史对账记录。",
                ),
                test_task_directions=("月度费用分类汇总", "项目预算执行差异说明"),
            ),
        ),
    ),
)
