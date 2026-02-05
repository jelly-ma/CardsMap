# CardsMap - 卢曼卡片盒管理工具

基于Niklas Luhmann的Zettelkasten系统的CLI知识管理工具。

## 特性

- **卢曼编号系统**: 支持数字字母交替的普通分支和大写字母的结构化分支
- **引用系统**: 支持卡片间引用 `[[ID]]` 和文献引用 `[@RefID:p123]`
- **关键词索引**: 手动维护的入口点索引（1-3个入口）
- **反向链接**: 自动维护的双向链接关系
- **分片存储**: 按顶层编号分片的JSON存储，支持大规模卡片（90000+）

## 安装

```bash
cd CardsMap
# 无需额外依赖，Python 3.6+ 即可运行
```

## 快速开始

```bash
# 创建第一张卡片
python zettel.py create

# 创建分支卡片
python zettel.py create -b 1

# 创建结构化分支
python zettel.py create -b 1 -s

# 查看卡片
python zettel.py show 1/1a

# 显示树形结构
python zettel.py tree

# 搜索
python zettel.py search "关键词"
```

## 命令参考

### 创建卡片
```bash
create              # 新主题
create -b <ID>      # 普通分支
create -b <ID> -s   # 结构化分支
create -a <ID>      # 延续（同级）
```

### 查看卡片
```bash
show <ID>           # 显示卡片
show <ID> --meta    # 显示含时间信息
tree [ID]           # 树形结构
list                # 列表所有卡片
backlinks <ID>      # 反向链接
```

### 编辑
```bash
edit <ID>           # 编辑卡片
delete <ID>         # 删除卡片
```

### 文献管理
```bash
bib add <ID>        # 添加文献
bib show <ID>       # 显示文献
bib list            # 列出所有文献
bib cards <ID>      # 显示引用该文献的卡片
```

### 索引和搜索
```bash
index add <关键词> <ID1> [ID2] [ID3]  # 添加索引
index show <关键词>                    # 显示索引
index list                             # 列出所有索引
search <关键词>                        # 全文搜索
```

## 编号系统

### 普通分支（数字字母交替）
```
1/1 → 1/1a → 1/1a1 → 1/1a1b
```

### 结构化分支（大写字母）
```
1/1 → 1/1A, 1/1B, 1/1C
```

### 共存
```
1/1
├─ 1/1a (普通)
├─ 1/1b (普通)
├─ 1/1A (结构)
└─ 1/1B (结构)
```

## 引用语法

在卡片内容中使用：

- `[[1/1a]]` - 引用其他卡片
- `[@Miller1956]` - 引用文献
- `[@Miller1956:p81]` - 引用文献特定页码

## 数据存储

```
data/
├── cards/
│   ├── 1.json      # 所有 1/* 的卡片
│   ├── 2.json      # 所有 2/* 的卡片
│   └── ...
├── bibliography.json
└── meta.json       # 索引和反向链接
```

## 设计文档

详细的系统设计请参考 [DESIGN.md](DESIGN.md)

## 许可证

MIT License
