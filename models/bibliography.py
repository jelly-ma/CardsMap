"""
Bibliography data model
"""
from datetime import datetime
from typing import Dict, Optional


class Bibliography:
    """文献卡数据模型"""

    def __init__(
        self,
        bib_id: str,
        author: str,
        title: str,
        year: int,
        content: str = "",
        created: Optional[str] = None,
        modified: Optional[str] = None,
        parsed: Optional[Dict] = None
    ):
        self.id = bib_id
        self.author = author
        self.title = title
        self.year = year
        self.content = content
        self.created = created or datetime.now().isoformat()
        self.modified = modified or datetime.now().isoformat()
        self.parsed = parsed or {"links": []}

    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "author": self.author,
            "title": self.title,
            "year": self.year,
            "content": self.content,
            "created": self.created,
            "modified": self.modified,
            "parsed": self.parsed
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Bibliography':
        """从字典创建Bibliography对象"""
        return cls(
            bib_id=data["id"],
            author=data["author"],
            title=data["title"],
            year=data["year"],
            content=data.get("content", ""),
            created=data.get("created"),
            modified=data.get("modified"),
            parsed=data.get("parsed", {"links": []})
        )

    def update_content(self, content: str):
        """更新内容并更新修改时间"""
        self.content = content
        self.modified = datetime.now().isoformat()
