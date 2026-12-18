# MarkProbe

[English](README.md) · [技能说明](SKILL.md) · [示例文件](examples/)

MarkProbe 对比两批 Markdown 文档，找出原本通过检查、新版却没通过的文件。换了模型或改了提示词后，可以用它检查生成结果。

[旧版](examples/old/)和[新版](examples/new/)各有两份文件，结构检查的通过率都是 **50%**。

![brief.md 新增了必填的 Summary，memo.md 第 5 行却丢失了链接地址。](docs/preview.zh-CN.svg)

[brief.md](examples/new/brief.md) 补上了必填的 `Summary`。但 [memo.md](examples/new/memo.md) 第 5 行只剩下 `[Reference]()`，读者点不开原来的参考资料。

## 比较两个目录

按相对路径配对文件。两版的同一路径应对应同一项任务，新增和缺失的文件单独列出。

以下命令需要 Python 3.9+，请在仓库根目录运行。

```sh
python3 -m pip install -r requirements.txt
python3 scripts/analyze.py examples/new --before examples/old --profile examples/profile.json --html review.html --json cases.json
```

打开 `review.html` 查看结果。[规则文件](examples/profile.json)里的 `require` 指定必填章节，`blocking` 决定哪些问题会让文档不通过。脚本还能检查空文件、标题跳级、表格列数和未闭合的代码块。核实文档里的数字和引用需要原始资料。

## 筛选退步的文档

[下载项目](https://github.com/penghuihou8-afk/markprobe/archive/refs/heads/main.zip)，解压后打开 `lab.html`。勾选 **Show regressions only**，内置的十篇样例会剩下两篇。要查看上面两份文件的结果，导入刚生成的 `cases.json`，点击 **Analyze input**。

## 让 Agent 复核

```sh
npx skills add penghuihou8-afk/markprobe
```

在 Codex 里附上任务要求、原始资料和两版文档。

> $markprobe 先看旧版通过、新版没通过的文件。标出出错的行，说明读者会受到什么影响。没有原始资料支持的结论请单独列出。

[手动安装](docs/install.md#手动安装) · [分析方法](references/playbook.md) · [测试用例](docs/evaluation.md) · [贡献指南](CONTRIBUTING.md)
