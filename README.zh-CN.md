# PubChem MCP

[English](README.md)

一个通过 stdio 运行的轻量 MCP 服务器，用于查询 PubChem 化合物性质和结构图。

## 工具

- `query_pubchem`：返回分子式、相对分子质量、电荷、SMILES、IUPAC 名称、原子、化学键和氢键计数。
- `img`：返回 PubChem 结构图链接和 MCP 图片对象。

## 安装

需要 Python 3.10 或更高版本。

```text
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

添加到 MCP 客户端（请把两个路径都替换为绝对路径）：

```json
{
  "mcpServers": {
    "pubchem": {
      "command": "C:\\path\\to\\pubchem-mcp\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\pubchem-mcp\\pcp_mcp.py"]
    }
  }
}
```

也可以使用 `python pcp_mcp.py` 直接启动。

## 用法

- 查询性质：调用 `query_pubchem`，参数为 `{"compound_name": "aspirin"}`。
- 查询结构图：调用 `img`，参数为 `{"compound_name": "aspirin"}`。

## 注意事项

- 请传入英文化合物名称；其他语言应先翻译再调用。
- 需要联网访问 PubChem，同一名称可能匹配多个化合物。
- 是否直接显示图片取决于 MCP 客户端；`img` 同时返回可在浏览器打开的链接。
- 涉及安全、医疗或监管用途时，请独立核验 PubChem 数据。
