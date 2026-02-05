"""
ID generator for card numbering system
"""
from typing import List, Optional


class IDGenerator:
    """卡片ID生成器"""

    @staticmethod
    def get_top_level_number(card_id: str) -> str:
        """
        获取顶层编号
        例如: 1/1a2b → 1, 21/3d27f → 21

        Args:
            card_id: 卡片ID

        Returns:
            顶层编号字符串
        """
        if '/' in card_id:
            return card_id.split('/')[0]
        return card_id

    @staticmethod
    def generate_new_top_level(existing_ids: List[str]) -> str:
        """
        生成新的顶层编号

        Args:
            existing_ids: 现有的所有卡片ID列表

        Returns:
            新的顶层编号
        """
        if not existing_ids:
            return "1"

        # 提取所有顶层编号
        top_levels = set()
        for card_id in existing_ids:
            top = IDGenerator.get_top_level_number(card_id)
            if top.isdigit():
                top_levels.add(int(top))

        if not top_levels:
            return "1"

        # 返回最大值+1
        return str(max(top_levels) + 1)

    @staticmethod
    def generate_child_id(parent_id: str, existing_children: List[str], is_structural: bool = False) -> str:
        """
        生成子卡片ID

        Args:
            parent_id: 父卡片ID
            existing_children: 现有的子卡片ID列表
            is_structural: 是否为结构化分支

        Returns:
            新的子卡片ID
        """
        if is_structural:
            # 结构化分支：直接加大写字母
            return IDGenerator._generate_structural_child(parent_id, existing_children)
        else:
            # 普通分支：数字字母交替
            return IDGenerator._generate_normal_child(parent_id, existing_children)

    @staticmethod
    def _generate_structural_child(parent_id: str, existing_children: List[str]) -> str:
        """
        生成结构化子卡片（大写字母）

        Args:
            parent_id: 父卡片ID
            existing_children: 现有的子卡片ID列表

        Returns:
            新的结构化子卡片ID
        """
        # 特殊情况：顶层卡片（纯数字，无斜杠）
        if parent_id.isdigit() and '/' not in parent_id:
            # 顶层卡片的结构化子卡片应该是 1/1A, 1/1B 等
            # 但这不符合设计，结构化分支应该直接加在任何卡片后面
            # 所以顶层1的结构化分支应该是 1A, 1B
            # 但根据设计文档，应该是 1/1A
            # 让我们保持一致：顶层的结构化分支也直接加大写字母
            pass

        # 找出所有结构化子卡片（以大写字母结尾）
        structural_children = [
            child for child in existing_children
            if child.startswith(parent_id) and len(child) == len(parent_id) + 1 and child[-1].isupper()
        ]

        if not structural_children:
            return parent_id + 'A'

        # 提取最后的大写字母
        letters = [child[-1] for child in structural_children]
        max_letter = max(letters)

        # 返回下一个字母
        next_letter = chr(ord(max_letter) + 1)
        return parent_id + next_letter

    @staticmethod
    def _generate_normal_child(parent_id: str, existing_children: List[str]) -> str:
        """
        生成普通子卡片（数字字母交替）

        Args:
            parent_id: 父卡片ID
            existing_children: 现有的子卡片ID列表

        Returns:
            新的普通子卡片ID
        """
        # 特殊情况：顶层卡片（纯数字，无斜杠）
        if parent_id.isdigit() and '/' not in parent_id:
            # 顶层卡片的子卡片应该是 1/1, 1/2 等
            return IDGenerator._next_first_level(parent_id, existing_children)

        last_char = parent_id[-1]

        if last_char.isdigit():
            # 数字结尾 → 加小写字母
            return IDGenerator._next_lowercase(parent_id, existing_children)
        elif last_char.islower():
            # 小写字母结尾 → 加数字
            return IDGenerator._next_digit(parent_id, existing_children)
        elif last_char.isupper():
            # 大写字母结尾 → 加数字
            return IDGenerator._next_digit(parent_id, existing_children)
        else:
            raise ValueError(f"Invalid parent_id: {parent_id}")

    @staticmethod
    def _next_first_level(parent_id: str, existing_children: List[str]) -> str:
        """生成第一层子卡片（顶层/数字）"""
        # 找出所有第一层子卡片（格式：parent_id/数字）
        first_level_children = [
            child for child in existing_children
            if child.startswith(parent_id + '/') and
            len(child.split('/')) == 2 and
            child.split('/')[1].isdigit()
        ]

        if not first_level_children:
            return parent_id + '/1'

        # 提取斜杠后的数字
        numbers = [int(child.split('/')[1]) for child in first_level_children]
        max_num = max(numbers)

        # 返回下一个数字
        return parent_id + '/' + str(max_num + 1)

    @staticmethod
    def _next_lowercase(parent_id: str, existing_children: List[str]) -> str:
        """生成下一个小写字母子卡片"""
        # 找出所有以小写字母结尾的直接子卡片
        letter_children = [
            child for child in existing_children
            if child.startswith(parent_id) and len(child) == len(parent_id) + 1 and child[-1].islower()
        ]

        if not letter_children:
            return parent_id + 'a'

        # 提取最后的小写字母
        letters = [child[-1] for child in letter_children]
        max_letter = max(letters)

        # 返回下一个字母
        next_letter = chr(ord(max_letter) + 1)
        return parent_id + next_letter

    @staticmethod
    def _next_digit(parent_id: str, existing_children: List[str]) -> str:
        """生成下一个数字子卡片"""
        # 找出所有以数字结尾的直接子卡片
        digit_children = [
            child for child in existing_children
            if child.startswith(parent_id) and len(child) == len(parent_id) + 1 and child[-1].isdigit()
        ]

        if not digit_children:
            return parent_id + '1'

        # 提取最后的数字
        digits = [int(child[-1]) for child in digit_children]
        max_digit = max(digits)

        # 返回下一个数字
        return parent_id + str(max_digit + 1)

    @staticmethod
    def generate_continuation_id(current_id: str, existing_siblings: List[str]) -> str:
        """
        生成延续卡片ID（同级递增）

        Args:
            current_id: 当前卡片ID
            existing_siblings: 现有的同级卡片ID列表

        Returns:
            延续卡片ID
        """
        last_char = current_id[-1]
        prefix = current_id[:-1]

        if last_char.isdigit():
            # 数字递增
            next_num = int(last_char) + 1
            candidate = prefix + str(next_num)
        elif last_char.islower():
            # 小写字母递增
            next_letter = chr(ord(last_char) + 1)
            candidate = prefix + next_letter
        elif last_char.isupper():
            # 大写字母递增
            next_letter = chr(ord(last_char) + 1)
            candidate = prefix + next_letter
        else:
            raise ValueError(f"Invalid current_id: {current_id}")

        # 检查是否已存在，如果存在则继续递增
        while candidate in existing_siblings:
            last_char = candidate[-1]
            prefix = candidate[:-1]
            if last_char.isdigit():
                candidate = prefix + str(int(last_char) + 1)
            else:
                candidate = prefix + chr(ord(last_char) + 1)

        return candidate
