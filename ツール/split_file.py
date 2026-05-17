#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wikipediaタイトルファイルを1万行ごとに分割
"""

def split_file(input_file, lines_per_file=10000):
    """
    ファイルを指定行数ごとに分割
    """
    print(f"ファイルを分割中: {input_file}")
    print(f"1ファイルあたり: {lines_per_file:,}行\n")
    
    file_count = 0
    line_count = 0
    current_file = None
    header = None
    
    with open(input_file, 'r', encoding='utf-8') as infile:
        for line_num, line in enumerate(infile, 1):
            # ヘッダー行を保存
            if line_num == 1:
                header = line
                continue
            
            # 新しいファイルを開く
            if line_count % lines_per_file == 0:
                if current_file:
                    current_file.close()
                    print(f"ファイル {file_count} 完了: {lines_per_file:,}行")
                
                file_count += 1
                output_filename = f"jawiki-titles-part{file_count:03d}.txt"
                current_file = open(output_filename, 'w', encoding='utf-8')
                
                # ヘッダー行を書き込む
                if header:
                    current_file.write(header)
            
            # 行を書き込む
            current_file.write(line)
            line_count += 1
            
            # 進捗表示
            if line_count % 100000 == 0:
                print(f"処理済み: {line_count:,}行 ({file_count}ファイル)")
    
    # 最後のファイルを閉じる
    if current_file:
        current_file.close()
        remaining_lines = line_count % lines_per_file
        if remaining_lines == 0:
            remaining_lines = lines_per_file
        print(f"ファイル {file_count} 完了: {remaining_lines:,}行")
    
    print(f"\n=== 完了 ===")
    print(f"総行数: {line_count:,}行（ヘッダー除く）")
    print(f"生成ファイル数: {file_count}個")
    print(f"ファイル名形式: jawiki-titles-part001.txt ~ jawiki-titles-part{file_count:03d}.txt")

if __name__ == "__main__":
    input_file = "jawiki-latest-all-titles-in-ns0"
    split_file(input_file, lines_per_file=10000)
