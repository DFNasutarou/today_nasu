#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikipediaタイトルを元の文字列とひらがな変換後の文字列のCSVに変換するスクリプト
"""

import re
import sys

try:
    from pykakasi import kakasi
    import jaconv
except ImportError:
    print("必要なライブラリをインストールしています...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pykakasi", "jaconv"])
    from pykakasi import kakasi
    import jaconv

def convert_to_hiragana(text):
    """
    漢字・カタカナをひらがなに変換し、空白や記号を削除
    """
    if not text or text == "page_title":
        return text
    
    # kakasiインスタンスを使用して漢字をひらがなに変換
    kks = kakasi()
    result = kks.convert(text)
    hiragana_text = ''.join([item['hira'] for item in result])
    
    # カタカナをひらがなに変換（念のため）
    hiragana_text = jaconv.kata2hira(hiragana_text)
    
    # 空白や特定の記号を削除（読まない記号）
    # ただし、意味のある記号は残す可能性もあるので、空白のみ削除
    hiragana_text = hiragana_text.replace(' ', '').replace('　', '')
    hiragana_text = re.sub(r'[\s]+', '', hiragana_text)
    
    return hiragana_text

def process_file(input_file, output_file, batch_size=100000):
    """
    ファイルを読み込んで変換し、CSV形式で出力
    """
    print(f"処理開始: {input_file}")
    
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8') as outfile:
        
        line_count = 0
        for line in infile:
            line = line.strip()
            
            # ヘッダー行の処理
            if line_count == 0:
                outfile.write("元の文字列,ひらがな文字列\n")
                line_count += 1
                continue
            
            # 空行をスキップ
            if not line:
                continue
            
            # ひらがなに変換
            hiragana = convert_to_hiragana(line)
            
            # CSV形式で出力（カンマやダブルクォートのエスケープ処理）
            escaped_line = line.replace('"', '""')
            escaped_hiragana = hiragana.replace('"', '""')
            
            # カンマが含まれる場合はダブルクォートで囲む
            if ',' in escaped_line or '"' in line:
                escaped_line = f'"{escaped_line}"'
            if ',' in escaped_hiragana or '"' in hiragana:
                escaped_hiragana = f'"{escaped_hiragana}"'
            
            outfile.write(f"{escaped_line},{escaped_hiragana}\n")
            
            line_count += 1
            
            # 進捗表示
            if line_count % 10000 == 0:
                print(f"処理済み: {line_count:,} 行")
    
    print(f"完了: {line_count:,} 行を処理しました")
    print(f"出力ファイル: {output_file}")

if __name__ == "__main__":
    input_file = "jawiki-latest-all-titles-in-ns0"
    output_file = "jawiki-titles-hiragana.csv"
    
    # kakasiのインスタンスを事前に作成（初期化に時間がかかるため）
    print("Kakasiを初期化中...")
    kks = kakasi()
    
    process_file(input_file, output_file)
