"""
Card data model
"""
from datetime import datetime
from typing import List, Dict, Optional


class Card:
    """主笔记卡数据模型"""

    def __init__(
        self,
        card_id: str,
        content: str,
        parent: Optional[str] = None,
        children: Optional[List[str]] = None,
        next_card: Optional[str] = None,
        created: Optional[str] = None,
        modified: Optional[str] = None,
        parsed: Optional[Dict] = None
    ):
        self.id = card_id
        self.content = content
        self.parent = parent
        self.children = children or []
        self.next = next_card
        self.created = created or datetime.now().isoformat()
        self.modified = modified or datetime.now().isoformat()
        self.parsed = parsed or {"links": [], "refs": []}

    def to_dict(self) -> Dict:
        """转换为字典格式"""
        return {
            "id": self.id,
            "content": self.content,
            "parent": self.parent,
            "children": self.children,
            "next": self.next,
            "created": self.created,
            "modified": self.modified,
            "parsed": self.parsed
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Card':
        """从字典创建Card对象"""
        return cls(
            card_id=data["id"],
            content=data["content"],
            parent=data.get("parent"),
            children=data.get("children", []),
            next_card=data.get("next"),
            created=data.get("created"),
            modified=data.get("modified"),
            parsed=data.get("parsed", {"links": [], "refs": []})
        )

    def update_content(self, content: str):
        """更新内容并更新修改时间"""
        self.content = content
        self.modified = datetime.now().isoformat()

    def add_child(self, child_id: str):
        """添加子卡片"""
        if child_id not in self.children:
            self.children.append(child_id)
            self.modified = datetime.now().isoformat()

    def remove_child(self, child_id: str):
        """移除子卡片"""
        if child_id in self.children:
            self.children.remove(child_id)
            self.modified = datetime.now().isoformat()
