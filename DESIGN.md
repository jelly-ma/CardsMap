# 卢曼卡片盒系统 (Zettelkasten) 设计文档

## 1. 项目概述

### 1.1 项目名称
CardsMap - 卢曼卡片盒管理工具

### 1.2 目标用户
需要使用卢曼卡片法进行知识管理的人群

### 1.3 技术选型
- 编程语言：Python
- 界面：CLI命令行
- 存储：分片JSON文件

---

## 2. 卡片种类

系统包含两种卡片类型：

### 2.1 主笔记卡 (Note Card)
- 记录用户的思想、阅读心得或理论构建
- 通过编号系统组织
- 支持引用其他主卡和文献卡

### 2.2 文献卡 (Bibliography Card)
- 记录书目信息（作者、标题、年份等）
- 记录阅读笔记（页码+摘要）
- 与主笔记卡分开存储

---

## 3. 编号系统（核心）

### 3.1 分隔符
使用斜杠 `/` 分隔首层（如 `1/1`）

### 3.2 编号规则

#### 3.2.1 顶层编号
- 新主题使用数字：`1`, `2`, `3`...
- 每个数字代表一个独立的主题领域

#### 3.2.2 普通分支（数字与小写字母交替）

规则：
- 数字结尾 → 加小写字母
- 小写字母结尾 → 加数字
- 大写字母结尾 → 加数字

示例：
```
1/1 → 1/1a        # 数字后加小写字母
1/1a → 1/1a1      # 小写字母后加数字
1/1a1 → 1/1a1b    # 数字后加小写字母
1/1a1b → 1/1a1b2  # 小写字母后加数字
1/1A → 1/1A1      # 大写字母后加数字
```

#### 3.2.3 结构化分支（大写字母，只能1层）

规则：
- 在任何卡片编号后直接加大写字母
- 大写字母只能有1层（不能连续大写）

示例：
```
1/1 → 1/1A, 1/1B, 1/1C
1/1a → 1/1aA, 1/1aB
21/3d27f → 21/3d27fA, 21/3d27fB
```

#### 3.2.4 线性延续（同级递增）

规则：
- 同类型字符递增
- 用于平行想法或内容延续

示例：
```
1/1a → 1/1b → 1/1c      # 小写字母递增
1/1A → 1/1B → 1/1C      # 大写字母递增
1/1a1 → 1/1a2 → 1/1a3   # 数字递增
1/1 → 1/2 → 1/3         # 顶层数字递增
```

### 3.3 共存规则

一个卡片可以同时拥有：
- 普通子卡片：`1/1a`, `1/1b`
- 结构化子卡片：`1/1A`, `1/1B`

示例：
```
1/1 [认知心理学]
├─ 1/1a [关于Miller的思考]
├─ 1/1b [实验设计的想法]
├─ 1/1A [工作记忆]
└─ 1/1B [长期记忆]
```

### 3.4 编号生成算法

```python
def generate_child_id(parent_id, is_structural=False):
    """
    生成子卡片编号
    
    Args:
        parent_id: 父卡片编号
        is_structural: 是否为结构化分支
    
    Returns:
        新的子卡片编号
    """
    if is_structural:
        # 结构化分支：直接加大写字母
        # 找到下一个可用的大写字母（A, B, C...）
        existing = get_structural_children(parent_id)
        next_letter = get_next_uppercase(existing)
        return parent_id + next_letter
    else:
        # 普通分支：数字字母交替
        last_char = parent_id[-1]
        if last_char.isdigit():
            # 数字结尾 → 加小写字母
            existing = get_normal_children(parent_id)
            next_letter = get_next_lowercase(existing)
            return parent_id + next_letter
        elif last_char.islower():
            # 小写字母结尾 → 加数字
            existing = get_normal_children(parent_id)
            next_num = get_next_number(existing)
            return parent_id + str(next_num)
        elif last_char.isupper():
            # 大写字母结尾 → 加数字
            existing = get_normal_children(parent_id)
            next_num = get_next_number(existing)
            return parent_id + str(next_num)

def generate_continuation_id(current_id):
    """
    生成延续卡片编号（同级递增）
    
    Args:
        current_id: 当前卡片编号
    
    Returns:
        延续卡片编号
    """
    last_char = current_id[-1]
    prefix = current_id[:-1]
    
    if last_char.isdigit():
        # 数字递增
        return prefix + str(int(last_char) + 1)
    elif last_char.islower():
        # 小写字母递增
        return prefix + chr(ord(last_char) + 1)
    elif last_char.isupper():
        # 大写字母递增
        return prefix + chr(ord(last_char) + 1)
```

---

## 4. 引用系统

### 4.1 引用语法

#### 4.1.1 引用主卡
使用双方括号：`[[卡片编号]]`

示例：
```
工作记忆的容量限制，参见[[1/1a2]]；
宏观理论框架，参见[[21/3d27fA]]。
```

#### 4.1.2 引用文献
使用 `[@文献ID]` 或 `[@文献ID:p页码]`

示例：
```
Miller提出7±2理论[@Miller1956:p81]。
Cowan认为应该是4±1[@Cowan2001:p87-90]。
```

### 4.2 引用解析

系统在保存卡片时自动：
1. 解析内容中的 `[[ID]]` 和 `[@RefID]`
2. 提取引用关系存储到 `parsed` 字段
3. 更新反向链接索引

### 4.3 反向链接

系统维护反向链接索引，支持查询：
- 某张卡片被哪些卡片引用
- 某个文献被哪些卡片引用

---

## 5. 关键词索引

### 5.1 设计原则
- 手动添加，不自动解析
- 每个关键词只列出 1-3 个入口卡片
- 通过入口卡片的链接网络找到其他相关卡片

### 5.2 使用方式
```bash
# 添加关键词索引
index add "工作记忆" 1/1a 3/2 7/5b

# 查看索引入口
index show "工作记忆"
# 输出：
# 关键词: 工作记忆
# 入口卡片: 1/1a, 3/2, 7/5b
```

---

## 6. 数据存储

### 6.1 存储方式
分片JSON文件，按顶层编号分片

### 6.2 目录结构
```
data/
├── cards/
│   ├── 1.json          # 所有 1/* 的卡片
│   ├── 2.json          # 所有 2/* 的卡片
│   ├── 21.json         # 所有 21/* 的卡片
│   └── ...
├── bibliography.json   # 所有文献卡
└── meta.json          # 索引和反向链接
```

### 6.3 分片规则
- 根据卡片编号的顶层数字分片
- 例如 `1/1a`, `1/2`, `1/1aA` 都存储在 `1.json`
- 例如 `21/3d27f` 存储在 `21.json`

### 6.4 数据结构

#### 6.4.1 卡片文件 (cards/1.json)
```json
{
  "1/1": {
    "id": "1/1",
    "content": "认知心理学是研究人类心智过程的科学",
    "parent": "1",
    "children": ["1/1a", "1/1b", "1/1A", "1/1B"],
    "next": "1/2",
    "created": "2026-02-04T10:00:00Z",
    "modified": "2026-02-04T10:00:00Z",
    "parsed": {
      "links": [],
      "refs": []
    }
  },
  "1/1a": {
    "id": "1/1a",
    "content": "工作记忆的容量限制，参见[[1/1a2]]；Miller[@Miller1956:p81]提出...",
    "parent": "1/1",
    "children": ["1/1a1", "1/1a2"],
    "next": "1/1b",
    "created": "2026-02-04T10:30:00Z",
    "modified": "2026-02-04T11:00:00Z",
    "parsed": {
      "links": ["1/1a2"],
      "refs": [{"id": "Miller1956", "pages": "p81"}]
    }
  },
  "1/1A": {
    "id": "1/1A",
    "content": "认知心理学的宏观框架\nA. 工作记忆 → [[1/1a]]\nB. 长期记忆 → [[1/1b]]",
    "parent": "1/1",
    "children": ["1/1A1"],
    "next": "1/1B",
    "created": "2026-02-04T11:00:00Z",
    "modified": "2026-02-04T11:00:00Z",
    "parsed": {
      "links": ["1/1a", "1/1b"],
      "refs": []
    }
  }
}
```

#### 6.4.2 文献文件 (bibliography.json)
```json
{
  "Miller1956": {
    "id": "Miller1956",
    "author": "Miller, G. A.",
    "title": "The magical number seven, plus or minus two",
    "year": 1956,
    "content": "提出7±2容量限制 p10-12；工作记忆实验 p25-30 参见[[2/1a]]",
    "created": "2026-02-04T09:00:00Z",
    "modified": "2026-02-04T09:00:00Z",
    "parsed": {
      "links": ["2/1a"]
    }
  },
  "Cowan2001": {
    "id": "Cowan2001",
    "author": "Cowan, N.",
    "title": "The magical number 4 in short-term memory",
    "year": 2001,
    "content": "修正Miller理论 p87-90",
    "created": "2026-02-04T09:30:00Z",
    "modified": "2026-02-04T09:30:00Z",
    "parsed": {
      "links": []
    }
  }
}
```

#### 6.4.3 元数据文件 (meta.json)
```json
{
  "index": {
    "工作记忆": ["1/1a", "3/2", "7/5b"],
    "长期记忆": ["1/1b", "2/1"]
  },
  "backlinks": {
    "1/1a2": ["1/1a", "3/2"],
    "1/1a": ["1/1A", "5/1"],
    "2/1a": ["Miller1956"],
    "Miller1956": ["1/1a", "1/1a2", "2/3"]
  },
  "stats": {
    "total_cards": 150,
    "total_refs": 45,
    "last_updated": "2026-02-04T12:00:00Z"
  }
}
```

---

## 7. 命令系统

### 7.1 创建命令

```bash
# 创建新主题（顶层）
create
→ 自动分配: 1（如果是第一张）或下一个数字

# 创建普通分支
create -b <父卡片ID>
→ 根据更迭规律自动分配编号

# 创建结构化分支
create -b <父卡片ID> -s
→ 在父卡片后加大写字母

# 创建线性延续
create -a <当前卡片ID>
→ 同级递增
```

#### 创建示例
```bash
create                  # → 1（新主题）
create -b 1/1           # → 1/1a
create -b 1/1 -s        # → 1/1A
create -b 1/1a          # → 1/1a1
create -b 1/1A          # → 1/1A1
create -a 1/1a          # → 1/1b
create -a 1/1A          # → 1/1B
create -a 1/1a1         # → 1/1a2
```

### 7.2 文献命令

```bash
# 添加文献
bib add <文献ID>
# 交互式输入：作者、标题、年份、笔记

# 查看文献
bib show <文献ID>

# 列出所有文献
bib list

# 查看引用该文献的卡片
bib cards <文献ID>

# 编辑文献
bib edit <文献ID>
```

### 7.3 查看命令

```bash
# 显示卡片详情（默认不显示时间）
show <卡片ID>

# 显示卡片详情（包含元数据和时间）
show <卡片ID> --meta

# 树形结构
tree [卡片ID]

# 列表所有卡片
list

# 按时间排序列表
list --sort time

# 查看反向链接
backlinks <卡片ID>
```

### 7.4 索引命令

```bash
# 添加关键词索引（1-3个入口）
index add <关键词> <ID1> [ID2] [ID3]

# 查看索引入口
index show <关键词>

# 列出所有关键词
index list
```

### 7.5 搜索命令

```bash
# 全文搜索
search <关键词>
```

### 7.6 编辑命令

```bash
# 编辑卡片
edit <卡片ID>

# 删除卡片
delete <卡片ID>
```

### 7.7 导航命令

```bash
# 交互式导航
nav <卡片ID>
```

---

## 8. 展示格式

### 8.1 卡片详情（默认）

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
卡片 1/1a
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
工作记忆的容量限制问题，参见 [1/1a2]；
而长期记忆的编码方式，参见 [2/1a]。
Miller提出7±2理论 [Miller1956:p81]。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
层级关系:
  ↑ 父: 1/1
  → 延续: 1/1b

分支: 1/1a1, 1/1a2, 1/1aA

引用: 1/1a2, 2/1a
参考文献: Miller1956:p81

反向链接: 3/2b, 5/1
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 8.2 卡片详情（含元数据）

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
卡片 1/1a
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[内容同上...]

元数据:
  创建时间: 2026-02-04 10:30:15
  修改时间: 2026-02-04 11:20:30
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 8.3 树形结构

```
1/1 [认知心理学是研究...]
├─ 1/1a [工作记忆的容量...]
│  ├─ 1/1a1 [Miller理论...]
│  │  └─ 1/1a1b [实验验证...]
│  └─ 1/1a2 [Cowan修正...]
├─ 1/1b [注意力分配...]
├─ 1/1A [认知心理学的宏观框架]
│  └─ 1/1A1 [理论基础...]
└─ 1/1B [研究方法论]
```

### 8.4 列表视图

```
ID        内容预览                          分支  引用  反向
1/1       认知心理学是研究...               4     0     2
1/1a      工作记忆的容量限制...             2     2     3
1/1a1     Miller理论的核心观点...           1     1     1
1/1A      认知心理学的宏观框架...           1     2     0
```

---

## 9. 项目结构

```
CardsMap/
├── zettel.py           # 主程序入口
├── models/
│   ├── __init__.py
│   ├── card.py         # Card 数据模型
│   └── bibliography.py # Bibliography 数据模型
├── storage/
│   ├── __init__.py
│   ├── json_store.py   # 分片JSON存储
│   └── parser.py       # 引用解析器
├── commands/
│   ├── __init__.py
│   ├── create.py       # 创建命令
│   ├── show.py         # 查看命令
│   ├── search.py       # 搜索命令
│   ├── index.py        # 索引命令
│   └── bib.py          # 文献命令
├── display/
│   ├── __init__.py
│   ├── formatter.py    # 格式化输出
│   └── tree.py         # 树形展示
├── utils/
│   ├── __init__.py
│   └── id_generator.py # ID生成逻辑
├── data/               # 数据目录
│   ├── cards/
│   ├── bibliography.json
│   └── meta.json
├── README.md
├── requirements.txt
└── .gitignore
```

---

## 10. 注意事项

### 10.1 编号规则的关键点
1. 普通分支遵循"数字-字母交替"规则
2. 结构化分支直接加大写字母，只能1层
3. 大写字母后的普通分支加数字（不是字母）
4. 同一个卡片可以同时有普通和结构化子卡片

### 10.2 时间戳处理
- 存储创建时间和修改时间
- 默认展示不显示时间
- 使用 `--meta` 参数显示时间
- 关键词索引内部按时间排序

### 10.3 引用验证
- 保存卡片时检查引用的卡片/文献是否存在
- 不存在时给出警告，但允许保存

### 10.4 反向链接维护
- 保存卡片时自动更新反向链接索引
- 删除卡片时清理相关反向链接

---

## 11. 版本历史

- v0.1 - 初始设计文档
- 设计日期: 2026-02-05

