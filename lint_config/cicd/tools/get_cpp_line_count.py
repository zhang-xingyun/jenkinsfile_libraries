import json

def count_cpp_line():

    # 读取JSON文件
    with open('.changed_file_lines.json', 'r') as f:
        data = json.load(f)

    # 初始化计数器
    count = 0

    try:
        # 遍历JSON中的每个键值对
        for filename, lines in data.items():
            # 检查文件后缀名是否为.h, .h++, .hh, .hpp, .hxx, .cc, .c++, .cpp, .cxx
            if any(filename.endswith(ext) for ext in
                   ['.h', '.h++', '.hh', '.hpp', '.hxx', '.cc', '.c++', '.cpp',
                    '.cxx']):
                count+=len(lines)
    except Exception as e:
        count=0
        print(e)

    with open('line_count.txt', 'w') as f:
        f.write(str(count))

def main():
    count_cpp_line()


if __name__ == "__main__":
    main()
