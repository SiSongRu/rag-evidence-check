# 合规 Wiki

服务于上线前的数据共享评审。制度、评审流程、供应商证明各自入库，按控制项归并成主题页。评审人可以查看要求、操作步骤、证据和原文出处，也可以导出待补证项。

[交互演示 HTML](docs/index.html) · [项目总览图](https://github.com/SiSongRu/agent-release-check/blob/main/docs/overview.png) · [客服工单数据共享样例](examples/sharing) · [MIT](LICENSE)

## 一份材料怎么变成 Wiki

1. **收录资料**。资料清单记录业务范围、负责人、类别和版本。对 Markdown 或文本保留标题层级下的原文，生成稳定的章节标识和摘要指纹。
2. **消化变化**。导入计划只选择新增或变化的章节。可调用本机 Ollama 将其提取为带原文引句的控制项、步骤或证据。人工检查归类、原文和适用性后发布。
3. **持续维护**。发布在同一个 SQLite 事务中检查草稿所依据的旧版本、复用未变章节、撤下被删除的引用，并刷新涉及的 Wiki 主题。每次发布保留版本和处理记录。
4. **提供服务**。只读 HTTP 接口提供主题、查询、差距和变更记录。界面与业务工具读取同一份已发布快照。

已有材料的抽取结果需要纠正时，可提高来源版本，并在计划、抽取和发布都指定 `--reextract <章节标识>`。

## 用合成资料跑一次

```sh
for doc in policy procedure evidence-v1; do
  python3 knowledge.py publish "examples/sharing/$doc.json" "examples/sharing/$doc.review.json" --reviewer demo
done
python3 knowledge.py review support-export
python3 knowledge.py plan examples/sharing/evidence-v2.json
python3 knowledge.py publish examples/sharing/evidence-v2.json examples/sharing/evidence-v2.review.json --reviewer demo
python3 knowledge.py serve
```

打开 `http://127.0.0.1:8080`。初版业务材料缺接收方的留存与删除证明。新版只需要抽取新增的「留存证明」章节，「用途复核」沿用，发布后共享评审的待补证项随之更新。预制草稿用于无模型运行。要消化新文档，可用 `python3 knowledge.py extract <材料清单.json> --model <已安装模型> > 草稿.json`。

| 接口 | 用途 |
| --- | --- |
| `GET /api/pages` | 读取已发布主题页 |
| `GET /api/search?q=留存` | 查找主题和控制项 |
| `GET /api/review?scope=support-export` | 获取当前要求、流程、证据和差距 |
| `GET /api/changes` | 查看来源版本、复用和受影响主题 |

服务默认绑定本机。报告显示待复核的证据状态，证据适用性由业务评审人确定。样例中所有制度和材料都是合成数据。

Python 3.10+ · SQLite · `python3 -m unittest -v`
