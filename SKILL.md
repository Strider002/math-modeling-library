---
name: math-modeling-library
description: 拆解数学建模题目、审计数据、选择模型、设计验证、实现求解并准备竞赛或科研交付。适用于国赛、美赛与一般建模，按题型和任务阶段调用方法卡。
---

# 数学建模方法库

先确认用户希望完成的阶段、现有材料和各问输出。依据 [永久质量核心](references/规范/00Q_永久质量核心.md) 和 [阅读导航](references/阅读导航.md) 工作。以本 Skill 目录解析资源。

## 选择方法卡

先打开 [方法卡目录](references/方法卡目录.md)，用「适用任务」「输入与产出」定位章节，阅读其中的模型、实现与验证条件。目录面向人工检索，题型、阶段和依赖关系以 [路由清单](routing-manifest.yaml) 为准。

使用 Python 路由器列出路由，再选当前题型和阶段：

```sh
python scripts/route_knowledge.py --list
python scripts/route_knowledge.py --route regression_general --stage model_selection validation_design
```

也可按阅读导航和清单手动查阅。完整读取 `required`。当对应条件成立时读 `optional`，到相关阶段读 `deferred`，并遵守路由的 `forbidden`。说明本次采用的路由和读到的关键资料。

| 阶段 | 工作产出 |
| --- | --- |
| 问题定义 | 逐问记录目标、输入、输出、约束和成功标准。 |
| 数据 `data` | 确认来源、单位、主键、观测时间、可用字段和泄漏风险。 |
| 选模与验证设计 `model_selection`、`validation_design` | 定义响应范围、依赖结构、验证单位、简单基线和主指标。 |
| 实现 `implementation` | 复核公式、代码、单位、边界小例与随机性，记录软件版本。 |
| 验证 `validation_audit` | 比较独立结果，核对约束、残差、压力测试及不确定性。 |
| 交付 `delivery`、`code_delivery` | 将论文数字绑定到结果字段，按交付范围核对版式和当届规则。 |

回归先读 [响应类型与依赖结构](references/知识库/进阶方法/35_回归模型选择与方法总览.md)，需要完整方法比较时再读 35A。敏感性任务使用 `sensitivity_analysis`，按数据、参数与算法区分波动来源。

## 验证和交付

- 学习与调参任务保留训练或校准外评价。确定性任务用独立真值、解析边界或匹配情景核查。
- 先跟踪主张对应的证据，再决定图表和文案。参数解释注明模型条件，因果和最优性术语依识别依据或证书使用。
- 按需查 [工程工具说明](references/工程工具说明.md) 与 [交付审计](references/规范/交付审计.md)。缺少输入或无法复核的项目标记为证据不足或未检查。
- 沿用用户的项目目录。用户要求在空目录新建完整项目时，可调用 `scripts/new_modeling_project.ps1`。
- 竞赛交付按 [规则核对入口](references/竞赛规则核对.md) 查当届官方要求。公开更新按 [维护规范](references/规范/00C_知识条目与证据维护规范.md) 审核来源和可发布内容。

仅按需阅读 [前沿候选](前沿算法/README.md) 和 [项目经验](references/项目经验/项目索引.md)，将案例条件与当前任务比较后再引用。
