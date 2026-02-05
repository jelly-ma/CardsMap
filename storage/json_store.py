"""
JSON storage for cards and bibliography
"""
import json
import os
from typing import Dict, List, Optional
from pathlib import Path

from models.card import Card
from models.bibliography import Bibliography
from storage.parser import ReferenceParser
from utils.id_generator import IDGenerator


class JSONStore:
    """分片JSON存储"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.cards_dir = self.data_dir / "cards"
        self.bib_file = self.data_dir / "bibliography.json"
        self.meta_file = self.data_dir / "meta.json"

        # 确保目录存在
        self.cards_dir.mkdir(parents=True, exist_ok=True)

        # 初始化元数据
        self._ensure_meta_file()

    def _ensure_meta_file(self):
        """确保元数据文件存在"""
        if not self.meta_file.exists():
            self._save_meta({
                "index": {},
                "backlinks": {},
                "stats": {
                    "total_cards": 0,
                    "total_refs": 0,
                    "last_updated": ""
                }
            })

    def _get_shard_file(self, card_id: str) -> Path:
        """获取卡片所属的分片文件"""
        top_level = IDGenerator.get_top_level_number(card_id)
        return self.cards_dir / f"{top_level}.json"

    def _load_shard(self, shard_file: Path) -> Dict:
        """加载分片文件"""
        if not shard_file.exists():
            return {}
        with open(shard_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_shard(self, shard_file: Path, data: Dict):
        """保存分片文件"""
        with open(shard_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load_meta(self) -> Dict:
        """加载元数据"""
        with open(self.meta_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_meta(self, meta: Dict):
        """保存元数据"""
        with open(self.meta_file, 'w', encoding='utf-8') as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

    def _load_bibliography(self) -> Dict:
        """加载文献数据"""
        if not self.bib_file.exists():
            return {}
        with open(self.bib_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_bibliography(self, bib_data: Dict):
        """保存文献数据"""
        with open(self.bib_file, 'w', encoding='utf-8') as f:
            json.dump(bib_data, f, ensure_ascii=False, indent=2)

    # ========== Card Operations ==========

    def save_card(self, card: Card):
        """保存卡片"""
        # 解析引用
        card.parsed = ReferenceParser.parse_all(card.content)

        # 加载分片
        shard_file = self._get_shard_file(card.id)
        shard_data = self._load_shard(shard_file)

        # 保存卡片
        shard_data[card.id] = card.to_dict()
        self._save_shard(shard_file, shard_data)

        # 更新反向链接
        self._update_backlinks(card)

    def get_card(self, card_id: str) -> Optional[Card]:
        """获取卡片"""
        shard_file = self._get_shard_file(card_id)
        shard_data = self._load_shard(shard_file)

        if card_id in shard_data:
            return Card.from_dict(shard_data[card_id])
        return None

    def delete_card(self, card_id: str):
        """删除卡片"""
        shard_file = self._get_shard_file(card_id)
        shard_data = self._load_shard(shard_file)

        if card_id in shard_data:
            del shard_data[card_id]
            self._save_shard(shard_file, shard_data)

            # 清理反向链接
            self._remove_backlinks(card_id)

    def get_all_cards(self) -> List[Card]:
        """获取所有卡片"""
        cards = []
        for shard_file in self.cards_dir.glob("*.json"):
            shard_data = self._load_shard(shard_file)
            for card_data in shard_data.values():
                cards.append(Card.from_dict(card_data))
        return cards

    def get_children(self, parent_id: str) -> List[str]:
        """获取子卡片ID列表"""
        card = self.get_card(parent_id)
        if card:
            return card.children
        return []

    def card_exists(self, card_id: str) -> bool:
        """检查卡片是否存在"""
        return self.get_card(card_id) is not None

    # ========== Bibliography Operations ==========

    def save_bibliography(self, bib: Bibliography):
        """保存文献"""
        # 解析引用
        bib.parsed = {"links": ReferenceParser.parse_card_links(bib.content)}

        bib_data = self._load_bibliography()
        bib_data[bib.id] = bib.to_dict()
        self._save_bibliography(bib_data)

        # 更新反向链接
        self._update_bib_backlinks(bib)

    def get_bibliography(self, bib_id: str) -> Optional[Bibliography]:
        """获取文献"""
        bib_data = self._load_bibliography()
        if bib_id in bib_data:
            return Bibliography.from_dict(bib_data[bib_id])
        return None

    def get_all_bibliographies(self) -> List[Bibliography]:
        """获取所有文献"""
        bib_data = self._load_bibliography()
        return [Bibliography.from_dict(data) for data in bib_data.values()]

    def delete_bibliography(self, bib_id: str):
        """删除文献"""
        bib_data = self._load_bibliography()
        if bib_id in bib_data:
            del bib_data[bib_id]
            self._save_bibliography(bib_data)

            # 清理反向链接
            self._remove_backlinks(bib_id)

    def bib_exists(self, bib_id: str) -> bool:
        """检查文献是否存在"""
        return self.get_bibliography(bib_id) is not None

    # ========== Index Operations ==========

    def add_keyword_index(self, keyword: str, entry_ids: List[str]):
        """添加关键词索引（1-3个入口）"""
        if len(entry_ids) > 3:
            raise ValueError("关键词索引最多只能有3个入口")

        meta = self._load_meta()
        meta["index"][keyword] = entry_ids
        self._save_meta(meta)

    def get_keyword_index(self, keyword: str) -> List[str]:
        """获取关键词索引入口"""
        meta = self._load_meta()
        return meta["index"].get(keyword, [])

    def get_all_keywords(self) -> List[str]:
        """获取所有关键词"""
        meta = self._load_meta()
        return list(meta["index"].keys())

    def remove_keyword_index(self, keyword: str):
        """删除关键词索引"""
        meta = self._load_meta()
        if keyword in meta["index"]:
            del meta["index"][keyword]
            self._save_meta(meta)

    # ========== Backlinks Operations ==========

    def _update_backlinks(self, card: Card):
        """更新反向链接"""
        meta = self._load_meta()
        backlinks = meta.get("backlinks", {})

        # 添加卡片链接的反向链接
        for linked_id in card.parsed.get("links", []):
            if linked_id not in backlinks:
                backlinks[linked_id] = []
            if card.id not in backlinks[linked_id]:
                backlinks[linked_id].append(card.id)

        # 添加文献引用的反向链接
        for ref in card.parsed.get("refs", []):
            ref_id = ref["id"]
            if ref_id not in backlinks:
                backlinks[ref_id] = []
            if card.id not in backlinks[ref_id]:
                backlinks[ref_id].append(card.id)

        meta["backlinks"] = backlinks
        self._save_meta(meta)

    def _update_bib_backlinks(self, bib: Bibliography):
        """更新文献的反向链接"""
        meta = self._load_meta()
        backlinks = meta.get("backlinks", {})

        # 添加文献中引用的卡片的反向链接
        for linked_id in bib.parsed.get("links", []):
            if linked_id not in backlinks:
                backlinks[linked_id] = []
            if bib.id not in backlinks[linked_id]:
                backlinks[linked_id].append(bib.id)

        meta["backlinks"] = backlinks
        self._save_meta(meta)

    def _remove_backlinks(self, card_id: str):
        """删除反向链接"""
        meta = self._load_meta()
        backlinks = meta.get("backlinks", {})

        # 从所有反向链接中移除该卡片
        for target_id in list(backlinks.keys()):
            if card_id in backlinks[target_id]:
                backlinks[target_id].remove(card_id)
            if not backlinks[target_id]:
                del backlinks[target_id]

        # 删除该卡片的反向链接条目
        if card_id in backlinks:
            del backlinks[card_id]

        meta["backlinks"] = backlinks
        self._save_meta(meta)

    def get_backlinks(self, target_id: str) -> List[str]:
        """获取反向链接"""
        meta = self._load_meta()
        return meta.get("backlinks", {}).get(target_id, [])

    # ========== Search Operations ==========

    def search_cards(self, keyword: str) -> List[Card]:
        """搜索卡片内容"""
        results = []
        for card in self.get_all_cards():
            if keyword.lower() in card.content.lower():
                results.append(card)
        return results

    def search_bibliography(self, keyword: str) -> List[Bibliography]:
        """搜索文献"""
        results = []
        for bib in self.get_all_bibliographies():
            if (keyword.lower() in bib.author.lower() or
                keyword.lower() in bib.title.lower() or
                keyword.lower() in bib.content.lower()):
                results.append(bib)
        return results
