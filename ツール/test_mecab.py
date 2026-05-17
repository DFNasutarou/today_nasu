#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MeCabのテスト - どのように読みが取得されているか確認
"""

import MeCab
import jaconv

# MeCab初期化
tagger = MeCab.Tagger()

# テストケース
test_cases = [
    "渚の駅",
    "竹内裕二",
    "生徒手帳の写真は気に入っていない",
    "こおりやま",
    "笑い",
]

print("=== MeCab読み取得テスト ===\n")

for text in test_cases:
    print(f"元テキスト: {text}")
    print("-" * 50)
    
    result = tagger.parse(text)
    print(result)
    
    # 各行を解析
    lines = result.strip().split('\n')
    hiragana_parts = []
    
    import re
    for line in lines:
        if line == 'EOS' or not line:
            continue
        
        # タブとスペース（2個以上）で分割
        parts = re.split(r'\t| {2,}', line)
        if len(parts) < 2:
            continue
        
        surface = parts[0]
        print(f"  表層形: {surface}")
        print(f"  分割結果数: {len(parts)}")
        for i, part in enumerate(parts[:5]):  # 最初の5要素を表示
            print(f"    parts[{i}]: {part}")
        
        # 読みを取得（通常2番目の要素）
        reading = None
        if len(parts) >= 2 and parts[1] and parts[1] != '*':
            reading = parts[1]
        
        if reading:
            hiragana = jaconv.kata2hira(reading)
            hiragana_parts.append(hiragana)
            print(f"  → ひらがな: {hiragana}")
        else:
            hiragana_parts.append(surface)
            print(f"  → 読みなし、表層形使用: {surface}")
        print()
    
    final = ''.join(hiragana_parts)
    print(f"最終結果: {final}\n")
    print("=" * 50)
    print()
