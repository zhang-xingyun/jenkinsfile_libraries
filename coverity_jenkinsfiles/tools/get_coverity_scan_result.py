# -*-coding:utf-8一*-

import argparse
import json
import logging
import os
import re
import shutil
import requests
import time


result_path = os.path.join('result', 'diff.txt')
middle_file = os.path.join('middle', 'middle.txt')

logging.basicConfig(
    format='%(levelname)s:%(asctime)s : %(lineno)d :%(message)s',
    datefmt='%Y/%m/%d %H:%M:%S', level=logging.DEBUG)


def parse_json_file(file):
    if not os.path.exists(file):
        logging.error("{}文件不存在！".format(file))
        exit(1)
    file = open(file, "r", encoding="utf8")
    data_json = json.load(file)
    file.close()
    return data_json


class Cov():
    def __init__(self, scan_path, diff_id, out_path, build_url, issue_level):
        self.scan_path = scan_path
        self.diff_id = diff_id
        self.out_path = out_path
        self.build_url = build_url
        self.issue_level = issue_level
        self.new_issue = list()
        self.issue_level_map = {
            'Audit': 0,
            'Low': 1,
            'Medium': 2,
            'High': 3
        }

    def get_file_name_and_line(self):
        """获取改动文件路径和改动代码行"""
        data_dict = dict()
        pattern_1 = re.compile('---\\ (a/)?.*')
        pattern_2 = re.compile('\\+\\+\\+\\s+b/(.*)')
        pattern_3 = re.compile(
            '@@\\ -[0-9]+(,[0-9]+)?\\ \\+([0-9]+)(,[0-9]+)?\\ @@.*')
        pattern_4 = re.compile('^($esc\\[[0-9;]*m)*([\\ +-])')
        logging.debug('start get file line')
        try:
            file_name = ''
            line = 0
            with open(middle_file, 'rb') as f2:
                while True:
                    code = f2.readline().decode('utf-8')
                    if code == '':
                        break
                    if pattern_1.search(code):
                        logging.debug('----find')
                        continue
                    # 获取文件路径
                    elif pattern_2.search(code):
                        logging.debug('+++find')
                        file_name = pattern_2.search(code).group(1)
                        logging.debug(file_name)
                        data_dict[file_name] = list()
                    # 获取变动代码行数  @@ -3046,6 +3049,135 @@
                    elif pattern_3.search(code):
                        line = pattern_3.search(code).group(2)
                        line = int(line)
                        print('line is:' + str(line))
                    elif pattern_4.search(code):
                        print(code)
                        ff = pattern_4.search(code).group(2)
                        logging.debug(ff)
                        if ff == '+':
                            data_dict[file_name].append(line)
                        if ff != '-':
                            line = line + 1

            logging.debug(data_dict)
        except Exception as e:
            logging.debug(e)
        print(data_dict)
        logging.debug('end get file line')
        return data_dict

    def deal_coverity_scan_result(self):
        """静态扫描结果写入文件"""
        self.diff_result(self.diff_id)
        self.write_diff_file()
        file_list = self.get_file_name_and_line()
        pattern = re.compile(r'((.*?):(\d+):\s+CID\s+\d+.*):')
        flag = 0
        out_file = os.path.join(self.out_path, 'coverity_result.txt')
        r_url = self.build_url + 'artifact/analyze_result.txt'
        coverity_results = parse_json_file(self.scan_path)

        issue_level_list = list()
        if self.issue_level in self.issue_level_map.keys():
            issue_level_list = [issue for issue in self.issue_level_map if
                                self.issue_level_map[issue] >=
                                self.issue_level_map[self.issue_level]]
            logging.debug('issue level:{}'.format(issue_level_list))
        else:
            logging.error(
                'issue level: {} is not recognized'.format(self.issue_level))
            exit(1)
        for issue in coverity_results['issues']:
            if issue['checkerProperties']['impact'] in issue_level_list:
                for file in file_list.keys():
                    if issue['strippedMainEventFilePathname'] == file and \
                            issue[
                                'mainEventLineNumber'] in file_list[file]:
                        msg = 'new ' + issue['checkerProperties'][
                            'impact'] + ' problem: ' + issue[
                            'strippedMainEventFilePathname'] + ' line:' \
                            + str(issue['mainEventLineNumber'])
                        logging.info(msg)
                        self.new_issue.append(msg)
        with open(out_file, "w") as f:
            if self.new_issue:
                json.dump("Coverity San Result:Failed", f)
                f.write("\n")
                json.dump(self.new_issue, f)
            else:
                json.dump("Coverity San Result:Passed", f)

    def diff_result(self, diff_id):
        """请求增量接口"""
        url = "https://cr.test.com/api/differential.getrawdiff"
        token = 'api.token=xxxx&diffID={id}'
        payload = token.format(id=diff_id)
        headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml',
            'Accept-Language': 'zh-CN,zh;q=0.9',
        }
        try:
            response = requests.request("POST", url, headers=headers,
                                        data=payload)
            print(response.content)
            with open(result_path, 'wb+') as f4:
                f4.write(response.content)
                print('-' * 10, response.content)
        except Exception as e:
            logging.debug(e)

    def write_diff_file(self):
        """curl请求结果写入middle.txt"""
        try:
            with open(result_path, 'rb') as f:
                data = f.readline().decode('utf-8')
                data = json.loads(data)
                print(data)
                with open(middle_file, 'wb+') as f1:
                    f1.write(data['result'].encode('utf-8'))

        except Exception as e:
            logging.debug(e)


def create_dir(dir_name):
    if os.path.exists(dir_name):
        shutil.rmtree(dir_name)
    os.mkdir(dir_name)


def remove_dir(directory):
    """删除文件"""
    del_list = os.listdir(directory)
    try:
        for f in del_list:
            file_path = os.path.join(directory, f)
            if os.path.isfile(file_path):
                os.remove(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
    except Exception as e:
        logging.debug(e)


def write_diff_file():
    """curl请求结果写入middle.txt"""
    try:
        with open(result_path, 'rb') as f:
            data = f.readline().decode('utf-8')
            data = json.loads(data)
            print(data)
            with open(middle_file, 'wb+') as f1:
                f1.write(data['result'].encode('utf-8'))

    except Exception as e:
        logging.debug(e)


def main():
    create_dir('result')
    create_dir('middle')
    parser = argparse.ArgumentParser(description="获取增量code")
    parser.add_argument("-I", "--diff_id", help="diff_id")
    parser.add_argument("-O", "--out_path", help="输出目录")
    parser.add_argument("-S", "--scan_path", help="静态扫描结果")
    parser.add_argument("-B", "--build_url", help="build_url")
    parser.add_argument('-L', '--issue_level',
                        metavar=str(), required=False, default="High",
                        help="coverity issue impact level("
                             "eg:High)",
                        type=str)
    args = parser.parse_args()

    cov = Cov(args.scan_path, args.diff_id, args.out_path, args.build_url, args.issue_level)
    cov.deal_coverity_scan_result()
    remove_dir('middle')
    remove_dir('result')


if __name__ == '__main__':
    main()
