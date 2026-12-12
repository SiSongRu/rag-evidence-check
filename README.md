# 合规 Wiki

把制度、流程和证据材料编成可维护的 Wiki，用于差距分析。给材料分类编码，交给 LLM 整理成主题页，再核对引文、检索 Wiki、导出待补证清单。

[交互演示 HTML](docs/index.html) · [初版材料](examples/catalog.json) · [补证样例](examples/revised) · [MIT](LICENSE)

下载并用浏览器打开 `docs/index.html`，可直接切换样例。

## 跑一次

```sh
python3 wiki.py packet examples/catalog.json > packet.json
python3 wiki.py build examples/catalog.json examples/draft.json > wiki.json
python3 wiki.py search wiki.json 'audit records'
python3 wiki.py gaps wiki.json
python3 wiki.py markdown wiki.json > review.md
```

初版有两项控制要求。审计记录已有保留时长证据，过期导出文件清理仍缺运行记录。补充新版材料后，旧草稿会因版本不匹配被拒绝，更新草稿后再生成差距清单。

可以把 `packet.json` 交给自己的 LLM 编辑器，按包内格式保存草稿。例子自带草稿，整个流程可以离线跑。构建时核对引文和来源版本，综合表述及证据适用性由人工复核。

`gaps --require-evidence` 可接入评估工具，有待补证项时返回 `1`。样例的制度与证据均为合成内容。

Python 3.10+ · `python3 -m unittest -v`
