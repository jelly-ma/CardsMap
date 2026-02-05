"""
Show command for displaying cards
"""
from storage.json_store import JSONStore
from display.formatter import Formatter


class ShowCommand:
    """显示卡片命令"""

    def __init__(self, store: JSONStore):
        self.store = store

    def execute(self, args: list):
        """
        执行显示命令

        Args:
            args: 命令参数 [card_id, --meta]
        """
        if not args:
            print("用法: show <卡片ID> [--meta]")
            return

        card_id = args[0]
        show_meta = "--meta" in args

        # 获取卡片
        card = self.store.get_card(card_id)
        if not card:
            print(f"卡片 {card_id} 不存在")
            return

        # 获取反向链接
        backlinks = self.store.get_backlinks(card_id)

        # 格式化显示
        output = Formatter.format_card(card, show_meta=show_meta, backlinks=backlinks)
        print(output)
