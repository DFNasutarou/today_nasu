#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
変換後のCSVファイルから特定の文字列を含む行を抽出
"""

import glob
import os
import sys

def extract_lines_with_keyword(input_dir, output_file, keyword):
    """
    複数のCSVファイルから特定のキーワードを含む行を抽出
    """
    print(f"キーワード: {keyword}")
    print(f"検索対象: {input_dir}")
    print(f"出力先: {output_file}\n")
    
    # 入力ファイルのリストを取得
    csv_files = sorted(glob.glob(os.path.join(input_dir, "*.csv")))
    
    if not csv_files:
        print(f"エラー: {input_dir} にCSVファイルが見つかりません")
        return
    
    print(f"対象ファイル数: {len(csv_files)}個\n")
    
    match_count = 0
    file_count = 0
    
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # ヘッダー行
        outfile.write("元の文字列,ひらがな文字列,ソースファイル\n")
        
        for csv_file in csv_files:
            file_count += 1
            basename = os.path.basename(csv_file)
            
            # 進捗表示
            if file_count % 50 == 0:
                print(f"処理中: {file_count}/{len(csv_files)} ファイル ({match_count}件マッチ)")
            
            try:
                with open(csv_file, 'r', encoding='utf-8') as infile:
                    for line_num, line in enumerate(infile, 1):
                        # ヘッダー行をスキップ
                        if line_num == 1:
                            continue
                        
                        # キーワードを含むかチェック
                        if keyword in line:
                            # 行末の改行を除去して、ソースファイル名を追加
                            line = line.rstrip('\n')
                            outfile.write(f"{line},{basename}\n")
                            match_count += 1
            
            except Exception as e:
                print(f"エラー ({basename}): {e}")
                continue
    
    print(f"\n{'='*50}")
    print(f"処理完了")
    print(f"検索ファイル数: {file_count}")
    print(f"マッチ件数: {match_count}件")
    print(f"出力ファイル: {output_file}")

if __name__ == "__main__":
    input_dir = "../変換後"
    output_file = "../なす_抽出結果.csv"
    keyword = "なす"
    
    # コマンドライン引数でキーワード変更可能
    if len(sys.argv) >= 2:
        keyword = sys.argv[1]
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    
    extract_lines_with_keyword(input_dir, output_file, keyword)
