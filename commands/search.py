"""
Search command
"""
from storage.json_store import JSONStore
from display.formatter import Formatter


class SearchCommand:
    """搜索命令"""

    def __init__(self, store: JSONStore):
        self.store = store

    def execute(self, args: list):
        """
        执行搜索命令

        Args:
            args: 命令参数 [关键词]
        """
        if not args:
            print("用法: search <关键词>")
            return

        keyword = " ".join(args)

        # 搜索卡片
        cards = self.store.search_cards(keyword)

        if not cards:
            print(f"没有找到包含 '{keyword}' 的卡片")
            return

        print(f"找到 {len(cards)} 个卡片:")
        print()

        # 按ID排序
        cards.sort(key=lambda c: c.id)

        for card in cards:
            preview = card.content.replace("\n", " ")[:60]
            if len(card.content) > 60:
                preview += "..."
            print(f"  {card.id} - {preview}")
