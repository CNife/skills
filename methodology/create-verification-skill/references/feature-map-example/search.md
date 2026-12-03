# Search notes

搜索让用户按标题或正文找笔记、打开命中的笔记，并区分「没有匹配」和「搜索不可用」。

## Sub-features

- `search-open` 从每个受支持的浏览器入口打开搜索。
- `search-match` 返回标题与正文匹配，不改变笔记数据。
- `search-open-result` 在笔记编辑器里打开一条结果。
- `search-empty` 对无匹配的查询给出完整空状态。
- `search-clear` 清掉查询并恢复最近笔记视图。
- `search-cli` 从终端返回同一批匹配笔记。

## How to get to it (user POV)

- 选择浏览器工具栏里的 `Search` 按钮。
- 焦点不在可编辑字段时按 `/`。
- 在终端运行 `notes search <query>`。

## Driving it with control-notes

Preconditions:

- Notes 在 `http://127.0.0.1:4173` 健康运行。
- 一次性数据目录里有正文为 `Draft budget` 的 `Quarterly plan`。
- `control-notes doctor` 报出预期的 URL 和数据目录。

- **工具栏入口。** 选择 `Search` 按钮。运行 `control-notes browser click --role button --name "Search"`。出现名为 `Search notes` 的对话框，焦点在其 searchbox 里。
- **键盘入口。** 关掉对话框，聚焦页面，按 `/`。运行 `control-notes browser press --key "/"`。同一个对话框出现，页面没有插入斜杠。
- **标题匹配。** 输入 `quarterly`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "quarterly"`。`Search results` 列表含 `Quarterly plan`，不含 `Grocery list`。
- **正文匹配。** 把查询换成 `budget`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "budget"`。结果里 `Quarterly plan` 仍在，并带正文匹配摘录。
- **打开结果。** 选择 `Quarterly plan`。运行 `control-notes browser click --role link --name "Quarterly plan"`。对话框关闭，编辑器标题为 `Quarterly plan`。
- **空状态。** 重新打开搜索并输入 `volcano`。运行 `control-notes browser fill --role searchbox --name "Search notes" --value "volcano"`。搜索完成后出现名为 `No matching notes` 的状态。
- **清空查询。** 选择 `Clear search`。运行 `control-notes browser click --role button --name "Clear search"`。searchbox 为空，`Recent notes` 区域取代结果列表。
- **CLI 命中。** 从终端搜索。运行 `control-notes cli -- notes search "quarterly" --format json`。退出码 `0`，stdout 含一个对象，其标题是 `Quarterly plan`。
- **CLI 未命中。** 搜索一个不存在的值。运行 `control-notes cli -- notes search "volcano" --format json`。退出码 `0`，stdout 是 `[]`。
- **取证。** 抓取有结果的状态。运行 `control-notes browser snapshot --aria --path artifacts/search/results.aria.txt` 和 `control-notes browser screenshot --path artifacts/search/results.png`。两份产物都标明 Notes、查询词和 `Quarterly plan`。

## Gotchas

- 编辑器或 searchbox 有焦点时按 `/` 是输入字符，不是打开搜索。
- 结果有短暂防抖。等结果列表或空状态出现，不要固定 sleep。
- 除非用户打开 `Include archived`，归档笔记被排除。
- CLI 默认输出人读格式。稳定断言要用 `--format json`。
- 打开一条结果会改变浏览器状态。证明下一个查询前重新打开搜索。
