#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikipediaタイトルの最初の1万行を高精度でひらがな変換
MeCabを使用して読みを取得
"""

import re
import sys

def install_packages():
    """必要なパッケージをインストール"""
    import subprocess
    packages = ['mecab-python3', 'jaconv', 'unidic-lite']
    for package in packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            print(f"{package}をインストール中...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install_packages()

import MeCab
import jaconv

def convert_to_hiragana_mecab(text, tagger):
    """
    MeCabを使用して漢字・カタカナをひらがなに変換
    より正確な読みを取得
    """
    if not text or text == "page_title":
        return text
    
    try:
        # MeCabで形態素解析
        node = tagger.parseToNode(text)
        hiragana_parts = []
        
        while node:
            # 読みを取得（pronunciation/reading）
            features = node.feature.split(',')
            surface = node.surface
            
            if len(features) >= 8 and features[7] != '*':
                # 読み情報がある場合（インデックス7が読み）
                reading = features[7]
            elif len(features) >= 7 and features[6] != '*':
                # 発音情報がある場合（インデックス6が発音）
                reading = features[6]
            else:
                # 読み情報がない場合、表層形をそのまま使用
                reading = surface
            
            if reading:
                # カタカナをひらがなに変換
                hiragana = jaconv.kata2hira(reading)
                hiragana_parts.append(hiragana)
            
            node = node.next
        
        result = ''.join(hiragana_parts)
        
        # 空白や特定の記号を削除
        result = result.replace(' ', '').replace('　', '')
        result = re.sub(r'[\s]+', '', result)
        
        return result
    
    except Exception as e:
        print(f"エラー（{text}）: {e}")
        return text

def process_first_10k_lines(input_file, output_file, max_lines=10000):
    """
    最初の1万行を処理してCSV出力
    """
    print("MeCabを初期化中...")
    try:
        # UniDicを使用（より詳細な読み情報）
        tagger = MeCab.Tagger()
    except Exception as e:
        print(f"MeCab初期化エラー: {e}")
        print("デフォルト辞書を使用します")
        tagger = MeCab.Tagger()
    
    print(f"処理開始: {input_file}")
    print(f"最初の{max_lines:,}行を処理します\n")
    
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(output_file, 'w', encoding='utf-8') as outfile:
        
        # ヘッダー行
        outfile.write("元の文字列,ひらがな文字列\n")
        
        line_count = 0
        processed_count = 0
        
        for line in infile:
            line_count += 1
            
            # ヘッダー行をスキップ
            if line_count == 1:
                continue
            
            # 1万行に達したら終了
            if processed_count >= max_lines:
                break
            
            line = line.strip()
            
            # 空行をスキップ
            if not line:
                continue
            
            # ひらがなに変換
            hiragana = convert_to_hiragana_mecab(line, tagger)
            
            # CSV形式で出力（カンマやダブルクォートのエスケープ処理）
            escaped_line = line.replace('"', '""')
            escaped_hiragana = hiragana.replace('"', '""')
            
            # カンマが含まれる場合はダブルクォートで囲む
            if ',' in escaped_line or '"' in line:
                escaped_line = f'"{escaped_line}"'
            if ',' in escaped_hiragana or '"' in hiragana:
                escaped_hiragana = f'"{escaped_hiragana}"'
            
            outfile.write(f"{escaped_line},{escaped_hiragana}\n")
            
            processed_count += 1
            
            # 進捗表示
            if processed_count % 1000 == 0:
                print(f"処理済み: {processed_count:,} / {max_lines:,} 行")
    
    print(f"\n完了: {processed_count:,} 行を処理しました")
    print(f"出力ファイル: {output_file}")

if __name__ == "__main__":
    input_file = "jawiki-latest-all-titles-in-ns0"
    output_file = "jawiki-titles-hiragana-10k.csv"
    
    process_first_10k_lines(input_file, output_file, max_lines=10000)
    
    print("\n=== サンプル結果（最初の10件）===")
    with open(output_file, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i >= 11:  # ヘッダー + 10件
                break
            print(line.rstrip())
