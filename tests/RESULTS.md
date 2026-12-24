# 问答测试记录

- 运行时间：2026-12-24 14:16:22 +0800（Asia/Shanghai）
- 导入来源：qinghe-library.md, qinghe-library.pdf, qinghe-workshop.md
- 片段数：21
- 题数：32
- 命中：28
- 未命中：4

命中规则：文档内问题必须给出未拒答的回答、带引用，并包含预设关键词；文档外问题必须返回约定拒答文本。这些数字只描述本次自建题集，不是召回率或准确率宣传指标。

## 全部结果

| 编号 | 类型 | 问题 | 结果 | 说明 |
| --- | --- | --- | --- | --- |
| Q01 | in_doc | 青禾社区图书室在哪里？ | 命中 | 命中 |
| Q02 | in_doc | 图书室工作日几点开放？ | 命中 | 命中 |
| Q03 | in_doc | 图书室哪一天闭馆？ | 命中 | 命中 |
| Q04 | in_doc | 办理借阅证要带什么证件？ | 命中 | 命中 |
| Q05 | in_doc | 借阅证工本费是多少？ | 命中 | 命中 |
| Q06 | in_doc | 每位读者最多能借几本书？ | 命中 | 命中 |
| Q07 | in_doc | 图书借期是多少天？ | 命中 | 命中 |
| Q08 | in_doc | 逾期一天每册罚多少钱？ | 命中 | 命中 |
| Q09 | in_doc | 讨论间最多可以坐几个人？ | 命中 | 命中 |
| Q10 | in_doc | 图书室服务台电话是多少？ | 命中 | 命中 |
| Q11 | in_doc | 现在的值班负责人是谁？ | 命中 | 命中 |
| Q12 | in_doc | 青禾夜读每周几举办？ | 命中 | 命中 |
| Q13 | in_doc | 手作坊在哪一号？ | 命中 | 命中 |
| Q14 | in_doc | 基础陶艺课材料费多少？ | 命中 | 命中 |
| Q15 | in_doc | 木工体验课每期限几人？ | 命中 | 命中 |
| Q16 | in_doc | 手作坊紧急联系人是谁？ | 命中 | 命中 |
| Q17 | out_of_doc | 今天杭州天气怎么样？ | 命中 | 拒答符合预期 |
| Q18 | out_of_doc | 比特币现在价格是多少？ | 命中 | 拒答符合预期 |
| Q19 | out_of_doc | 郭磊的本科毕业设计题目是什么？ | 命中 | 拒答符合预期 |
| Q20 | out_of_doc | YOLO 目标检测怎么训练？ | 命中 | 拒答符合预期 |
| Q21 | out_of_doc | 地球到月球的平均距离是多少公里？ | 命中 | 拒答符合预期 |
| Q22 | out_of_doc | 怎么做红烧肉？ | 命中 | 拒答符合预期 |
| Q23 | in_doc | 图书遗失后怎么赔偿？ | 命中 | 命中 |
| Q24 | in_doc | 未满多少岁不能单独参加木工体验课？ | 命中 | 命中 |
| Q25 | in_doc_hard | 续借之后借期一共是多少天？ | 未命中 | 回答未包含预期关键词: 35 |
| Q26 | in_doc_hard | 工作日晚上最晚几点还能在图书室？ | 未命中 | 文档内问题被拒答 |
| Q27 | in_doc_hard | 亲子绘本课面向多大的孩子？ | 命中 | 命中 |
| Q28 | in_doc_hard | 开课前 12 小时取消手作课能退多少材料费？ | 未命中 | 回答未包含预期关键词: 50 |
| Q29 | in_doc_hard | 地方志可以带回家吗？ | 未命中 | 文档内问题被拒答 |
| Q30 | out_of_doc | 林澄的手机号是多少？ | 命中 | 拒答符合预期 |
| Q31 | out_of_doc | 图书室有没有咖啡卖？ | 命中 | 拒答符合预期 |
| Q32 | in_doc_hard | 周末闭馆时间是几点？ | 命中 | 命中 |

## 失败样例

### Q25 续借之后借期一共是多少天？

- 说明：回答未包含预期关键词: 35
- 是否拒答：False
- 生成方式：local-qwen2.5-0.5b
- 回答：续借后借期再延长 14 天。

- 检索：qinghe-library.md · 片段 qinghe-library.md:p0:4 score=0.711 overlap=0.3
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:4 score=0.711 overlap=0.3
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:6 score=0.4899 overlap=0.0

### Q26 工作日晚上最晚几点还能在图书室？

- 说明：文档内问题被拒答
- 是否拒答：True
- 生成方式：extractive
- 回答：资料中没有找到足够依据，无法从已导入文档得到答案。

- 检索：qinghe-library.md · 片段 qinghe-library.md:p0:2 score=0.6169 overlap=0.2857
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:2 score=0.6169 overlap=0.2857
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:4 score=0.5439 overlap=0.0714

### Q28 开课前 12 小时取消手作课能退多少材料费？

- 说明：回答未包含预期关键词: 50
- 是否拒答：False
- 生成方式：local-qwen2.5-0.5b
- 回答：开课前 12 小时取消手作课，材料费全额退还。

- 检索：qinghe-workshop.md · 片段 qinghe-workshop.md:p0:4 score=0.8504 overlap=0.4
- 检索：qinghe-workshop.md · 片段 qinghe-workshop.md:p0:3 score=0.5841 overlap=0.3333
- 检索：qinghe-library.md · 片段 qinghe-library.md:p0:6 score=0.5348 overlap=0.0667

### Q29 地方志可以带回家吗？

- 说明：文档内问题被拒答
- 是否拒答：True
- 生成方式：retrieval-gate
- 回答：资料中没有找到足够依据，无法从已导入文档得到答案。

- 检索：qinghe-library.md · 片段 qinghe-library.md:p0:4 score=0.4389 overlap=0.2857
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:4 score=0.4389 overlap=0.2857
- 检索：qinghe-library.pdf · 第 1 页 · 片段 qinghe-library.pdf:p1:3 score=0.4058 overlap=0.0

