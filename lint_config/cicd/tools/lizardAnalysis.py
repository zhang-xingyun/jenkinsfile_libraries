import re
import sys
import lizard
import subprocess


class LizardAnalysis:
    def __init__(self):
        pass

    def analyze_code(self, file_path, function_name, func, count):
        command = f"lizard {file_path} -Ecpre"
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        output, error = process.communicate()

        if error:
            return f"Error occurred: {error.decode('utf-8')}"

        output_str = output.decode('utf-8')
        function_name = self.remove_parentheses(function_name)
        results = self.extract_numbers_from_line(output_str, function_name)
        flag = False
        if results:
            print(f"匹配到函数名: {function_name}")
            for i, result in enumerate(results, 1):
                line_count, start_column, end_column = result
                print(f"匹配项{i}: 行数: {line_count}, 函数起止行数: {start_column}, {end_column}")
                if int(start_column) == func.start_line:
                    print("匹配成功")
                    if int(line_count) > count:
                        flag = True
                        break
        else:
            print("未匹配到指定函数名")
        return flag

    def remove_parentheses(self,input_string):
        # 使用正则表达式匹配括号及括号内的内容
        result = re.sub(r'\([^)]*\)', '', input_string).strip()

        return result

    def extract_numbers_from_line(self,line, function_name):
        pattern = rf'(\d+)\s+{function_name}@(\d+)-(\d+)'

        matches = re.finditer(pattern, line)
        results = []

        for match in matches:
            line_count = match.group(1)
            start_column = match.group(2)
            end_column = match.group(3)
            results.append((line_count, start_column, end_column))

        return results

    def get_line_issues_list(self, file: str, lines, count, file_name):
        result = lizard.analyze_file(file)
        issues_list = []
        for func in result.function_list:
            # print(func.nloc)
            # print(func.long_name)
            if func != None and func.nloc > count:
                # print(func.start_line, func.end_line)
                for line in lines:
                    if line >= func.start_line and line <= func.end_line:
                        if self.analyze_code(file, func.long_name, func, count):
                            func.file_name = file_name
                            issues_list.append(func.__dict__)
                        break
        return issues_list


