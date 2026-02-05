"""
Create command for creating new cards
"""
import sys
from models.card import Card
from storage.json_store import JSONStore
from utils.id_generator import IDGenerator


class CreateCommand:
    """创建卡片命令"""

    def __init__(self, store: JSONStore):
        self.store = store

    def execute(self, args: list):
        """
        执行创建命令

        Args:
            args: 命令参数
        """
        # 解析参数
        parent_id = None
        is_structural = False
        is_continuation = False

        i = 0
        while i < len(args):
            if args[i] == '-b' and i + 1 < len(args):
                parent_id = args[i + 1]
                i += 2
            elif args[i] == '-s':
                is_structural = True
                i += 1
            elif args[i] == '-a' and i + 1 < len(args):
                parent_id = args[i + 1]
                is_continuation = True
                i += 2
            else:
                i += 1

        # 生成新ID
        if is_continuation:
            new_id = self._generate_continuation_id(parent_id)
        elif parent_id:
            new_id = self._generate_child_id(parent_id, is_structural)
        else:
            new_id = self._generate_top_level_id()

        if not new_id:
            return

        print(f"创建新卡片: {new_id}")
        print()

        # 输入内容
        print("请输入卡片内容（输入空行结束）:")
        content_lines = []
        while True:
            try:
                line = input()
                if line == "":
                    break
                content_lines.append(line)
            except EOFError:
                break

        content = "\n".join(content_lines)

        if not content.strip():
            print("内容不能为空")
            return

        # 创建卡片
        card = Card(
            card_id=new_id,
            content=content,
            parent=parent_id
        )

        # 保存卡片
        self.store.save_card(card)

        # 更新父卡片的children
        if parent_id:
            parent = self.store.get_card(parent_id)
            if parent:
                parent.add_child(new_id)
                self.store.save_card(parent)

        # 如果是延续，更新前一个卡片的next
        if is_continuation:
            prev_card = self.store.get_card(parent_id)
            if prev_card:
                prev_card.next = new_id
                self.store.save_card(prev_card)

        # 验证引用
        self._validate_references(card)

        print()
        print(f"✓ 卡片 {new_id} 创建成功")

    def _generate_top_level_id(self) -> str:
        """生成顶层ID"""
        all_cards = self.store.get_all_cards()
        all_ids = [card.id for card in all_cards]
        new_id = IDGenerator.generate_new_top_level(all_ids)
        return new_id

    def _generate_child_id(self, parent_id: str, is_structural: bool) -> str:
        """生成子卡片ID"""
        # 检查父卡片是否存在
        if not self.store.card_exists(parent_id):
            print(f"错误: 父卡片 {parent_id} 不存在")
            return None

        # 获取现有子卡片
        existing_children = self.store.get_children(parent_id)

        # 生成新ID
        new_id = IDGenerator.generate_child_id(parent_id, existing_children, is_structural)
        return new_id

    def _generate_continuation_id(self, current_id: str) -> str:
        """生成延续ID"""
        # 检查当前卡片是否存在
        current_card = self.store.get_card(current_id)
        if not current_card:
            print(f"错误: 卡片 {current_id} 不存在")
            return None

        # 获取同级卡片
        if current_card.parent:
            siblings = self.store.get_children(current_card.parent)
        else:
            # 顶层卡片
            all_cards = self.store.get_all_cards()
            siblings = [card.id for card in all_cards if not card.parent or card.parent.isdigit()]

        # 生成新ID
        new_id = IDGenerator.generate_continuation_id(current_id, siblings)
        return new_id

    def _validate_references(self, card: Card):
        """验证引用是否存在"""
        warnings = []

        # 检查卡片链接
        for link_id in card.parsed.get("links", []):
            if not self.store.card_exists(link_id):
                warnings.append(f"⚠️  警告: 引用的卡片 {link_id} 不存在")

        # 检查文献引用
        for ref in card.parsed.get("refs", []):
            ref_id = ref["id"]
            if not self.store.bib_exists(ref_id):
                warnings.append(f"⚠️  警告: 引用的文献 {ref_id} 不存在")

        if warnings:
            print()
            for warning in warnings:
                print(warning)
