#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikipediaタイトルを高精度でひらがな変換（改善版）
- 余計な英訳を削除
- 記号を削除（読まない記号）
- より正確な読み取得
"""

import re
import sys
import os

def install_packages():
    """必要なパッケージをインストール"""
    import subprocess
    packages = ['mecab-python3', 'jaconv', 'unidic-lite']
    for package in packages:
        try:
            if package == 'mecab-python3':
                import MeCab
            elif package == 'jaconv':
                import jaconv
            elif package == 'unidic-lite':
                import unidic
        except ImportError:
            print(f"{package}をインストール中...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package, "-q"])

install_packages()

import MeCab
import jaconv

def remove_symbols_and_spaces(text):
    """読まない記号や空白を削除"""
    # 空白を削除
    text = text.replace(' ', '').replace('　', '')
    text = re.sub(r'\s+', '', text)
    
    # 読まない記号を削除（句読点、括弧、記号など）
    # ひらがな、カタカナ、漢字、長音符以外を削除
    text = re.sub(r'[^\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\u3005-\u3007ー]', '', text)
    
    return text

def convert_to_hiragana_improved(text, tagger):
    """
    改善版：MeCabでひらがな変換
    余計な情報を削除し、シンプルな読みのみを返す
    """
    if not text or text == "page_title":
        return text
    
    try:
        # MeCabで形態素解析
        result = tagger.parse(text)
        lines = result.strip().split('\n')
        
        hiragana_parts = []
        
        for line in lines:
            if line == 'EOS' or not line:
                continue
            
            # タブとスペースで分割（unidic-liteのフォーマット）
            parts = re.split(r'\t| {2,}', line)
            if len(parts) < 2:
                continue
            
            surface = parts[0]  # 表層形
            
            # 読みは通常2番目か3番目の要素（カタカナ表記）
            reading = None
            if len(parts) >= 2 and parts[1] and parts[1] != '*':
                reading = parts[1]
            
            if reading:
                # カタカナをひらがなに変換
                hiragana = jaconv.kata2hira(reading)
                hiragana_parts.append(hiragana)
            else:
                # 読みがない場合は表層形をそのまま使用
                hiragana_parts.append(surface)
        
        result = ''.join(hiragana_parts)
        
        # 記号や空白を削除
        result = remove_symbols_and_spaces(result)
        
        return result
    
    except Exception as e:
        # エラー時は元のテキストから記号だけ削除
        return remove_symbols_and_spaces(text)

def process_single_file(input_file, output_file):
    """
    1つのファイルを処理してCSV出力
    """
    print(f"処理開始: {input_file}")
    
    # MeCab初期化
    try:
        tagger = MeCab.Tagger()
    except Exception as e:
        print(f"MeCab初期化エラー: {e}")
        return False
    
    line_count = 0
    processed_count = 0
    
    try:
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'w', encoding='utf-8') as outfile:
            
            # ヘッダー行
            outfile.write("元の文字列,ひらがな文字列\n")
            
            for line in infile:
                line_count += 1
                
                # 元ファイルのヘッダー行をスキップ
                if line_count == 1 and line.strip() == "page_title":
                    continue
                
                line = line.strip()
                
                # 空行をスキップ
                if not line:
                    continue
                
                # ひらがなに変換
                hiragana = convert_to_hiragana_improved(line, tagger)
                
                # 空文字列の場合はスキップ
                if not hiragana:
                    hiragana = ""
                
                # CSV形式で出力（エスケープ処理）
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
                    print(f"  処理済み: {processed_count:,}行")
        
        print(f"完了: {processed_count:,}行を処理")
        return True
    
    except Exception as e:
        print(f"エラー: {e}")
        return False

def batch_process_files(input_dir, output_dir, start_num=1, end_num=None):
    """
    複数ファイルを順次処理
    """
    # 入力ファイルのリストを取得
    import glob
    input_files = sorted(glob.glob(os.path.join(input_dir, "jawiki-titles-part*.txt")))
    
    if not input_files:
        print(f"エラー: {input_dir} にファイルが見つかりません")
        return
    
    print(f"対象ファイル数: {len(input_files)}個")
    print(f"処理範囲: part{start_num:03d} ～ part{end_num if end_num else len(input_files):03d}\n")
    
    # MeCabを事前初期化
    print("MeCabを初期化中...")
    try:
        tagger = MeCab.Tagger()
        print("初期化完了\n")
    except Exception as e:
        print(f"初期化エラー: {e}")
        return
    
    success_count = 0
    fail_count = 0
    
    for i, input_file in enumerate(input_files, 1):
        # 処理範囲チェック
        if i < start_num:
            continue
        if end_num and i > end_num:
            break
        
        # 出力ファイル名を生成
        basename = os.path.basename(input_file)
        output_file = os.path.join(output_dir, basename.replace('.txt', '.csv'))
        
        print(f"[{i}/{len(input_files)}] {basename}")
        
        # ファイル処理
        if process_single_file(input_file, output_file):
            success_count += 1
        else:
            fail_count += 1
        
        print()
    
    print("=" * 50)
    print(f"処理完了")
    print(f"成功: {success_count}個")
    print(f"失敗: {fail_count}個")

if __name__ == "__main__":
    input_dir = "../変換前"
    output_dir = "../変換後"
    
    # コマンドライン引数で処理範囲を指定可能
    start = 1
    end = 1  # デフォルトは1ファイルのみ
    
    if len(sys.argv) >= 2:
        start = int(sys.argv[1])
    if len(sys.argv) >= 3:
        end = int(sys.argv[2])
    
    batch_process_files(input_dir, output_dir, start, end)
