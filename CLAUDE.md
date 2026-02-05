# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

CardsMap is a CLI-based Zettelkasten (Luhmann card box) system for knowledge management. It implements Niklas Luhmann's original card numbering and linking system with modern tooling.

## Core Architecture

### Card ID System (Critical)

The system uses a unique hierarchical numbering scheme with two types of branches:

**Normal branches** (alternating digits and lowercase letters):
- Digit ending → add lowercase letter: `1/1` → `1/1a`
- Lowercase ending → add digit: `1/1a` → `1/1a1`
- Uppercase ending → add digit: `1/1A` → `1/1A1`

**Structural branches** (uppercase letters, max 1 level):
- Any card can spawn structural children by appending uppercase: `1/1` → `1/1A`
- Uppercase letters can only be 1 level deep (no `1/1AA`)

**Both can coexist**: A card like `1/1` can have both `1/1a` (normal) and `1/1A` (structural) children.

### Data Storage

**Sharded JSON** by top-level number:
- `data/cards/1.json` contains all `1/*` cards
- `data/cards/21.json` contains all `21/*` cards
- `data/bibliography.json` for all bibliography entries
- `data/meta.json` for indexes and backlinks

This sharding is critical for handling up to 90,000 cards efficiently.

### Reference System

Two types of inline references in card content:
- `[[card_id]]` - links to other cards
- `[@ref_id:p123]` - links to bibliography with optional page numbers

The parser extracts these automatically and maintains:
- Forward links in each card's `parsed` field
- Reverse links in `meta.json` backlinks index

### Keyword Index

Manual keyword index (NOT auto-generated tags):
- Each keyword maps to 1-3 entry point cards only
- Users navigate from entry points through the link network
- Follows Luhmann's original design philosophy

## Command Interface

Primary commands use short flags for frequent operations:

```bash
create              # New top-level card
create -b <id>      # Normal branch from parent
create -b <id> -s   # Structural branch from parent
create -a <id>      # Continuation (sibling)
```

Other commands: `show`, `edit`, `tree`, `list`, `search`, `bib`, `index`, `backlinks`, `nav`

## Key Implementation Details

### ID Generation Logic

When generating child IDs, the algorithm must:
1. Check the last character of parent ID
2. For normal branches: alternate between letters and digits
3. For structural branches: append next available uppercase letter
4. Find next available ID by checking existing children

### Time Handling

- Store `created` and `modified` timestamps
- Default display hides timestamps (Luhmann's system is ID-based, not time-based)
- Use `--meta` flag to show timestamps when needed

### Reference Parsing

When saving cards:
1. Parse content for `[[...]]` and `[@...]` patterns
2. Extract and validate references
3. Update card's `parsed.links` and `parsed.refs`
4. Update `meta.json` backlinks index
5. Warn on missing references but allow save

### Sharding Strategy

Extract top-level number from card ID to determine shard:
- `1/1a2b` → shard `1`
- `21/3d27f` → shard `21`
- Load only relevant shard for operations

## Running the Application

```bash
python zettel.py <command> [args]
```

See DESIGN.md for complete command reference and data structure specifications.
