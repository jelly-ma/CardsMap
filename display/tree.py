"""
Tree display for card hierarchy
"""
from typing import List, Dict, Optional
from models.card import Card
from storage.json_store import JSONStore
from display.formatter import Formatter


class TreeDisplay:
    """树形展示"""

    def __init__(self, store: JSONStore):
        self.store = store

    def display_tree(self, root_id: Optional[str] = None) -> str:
        """
        显示树形结构

        Args:
            root_id: 根卡片ID，如果为None则显示所有顶层卡片

        Returns:
            树形结构字符串
        """
        if root_id:
            # 显示指定卡片的树
            card = self.store.get_card(root_id)
            if not card:
                return f"卡片 {root_id} 不存在"
            return self._build_tree(card, "", True)
        else:
            # 显示所有顶层卡片
            return self._display_all_trees()

    def _display_all_trees(self) -> str:
        """显示所有顶层卡片的树"""
        all_cards = self.store.get_all_cards()

        # 找出所有顶层卡片（没有父卡片或父卡片只是数字）
        top_level_cards = []
        for card in all_cards:
            if not card.parent or (card.parent.isdigit() and '/' not in card.id):
                top_level_cards.append(card)

        # 按ID排序
        top_level_cards.sort(key=lambda c: c.id)

        if not top_level_cards:
            return "没有卡片"

        lines = []
        for card in top_level_cards:
            lines.append(self._build_tree(card, "", True))
            lines.append("")  # 空行分隔

        return "\n".join(lines)

    def _build_tree(self, card: Card, prefix: str, is_last: bool) -> str:
        """
        递归构建树形结构

        Args:
            card: 当前卡片
            prefix: 前缀字符串
            is_last: 是否是最后一个子节点

        Returns:
            树形结构字符串
        """
        lines = []

        # 当前节点
        lines.append(Formatter.format_tree_node(card, prefix, is_last))

        # 子节点
        if card.children:
            # 加载所有子卡片
            children_cards = []
            for child_id in card.children:
                child = self.store.get_card(child_id)
                if child:
                    children_cards.append(child)

            # 按ID排序
            children_cards.sort(key=lambda c: c.id)

            # 递归显示子节点
            for i, child in enumerate(children_cards):
                is_last_child = (i == len(children_cards) - 1)

                # 计算新的前缀
                if is_last:
                    new_prefix = prefix + "   "
                else:
                    new_prefix = prefix + "│  "

                lines.append(self._build_tree(child, new_prefix, is_last_child))

        return "\n".join(lines)

    def get_card_path(self, card_id: str) -> List[str]:
        """
        获取卡片的路径（从根到当前卡片）

        Args:
            card_id: 卡片ID

        Returns:
            路径列表，从根到当前卡片
        """
        path = []
        current_id = card_id

        while current_id:
            card = self.store.get_card(current_id)
            if not card:
                break
            path.insert(0, current_id)
            current_id = card.parent

        return path
