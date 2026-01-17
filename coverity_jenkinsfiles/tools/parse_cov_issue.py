#!/usr/bin/env python3.6
# -*- coding: utf-8 -*-
import os
import sys
import re
import logging
import json
import argparse

logging.basicConfig(
    format='%(levelname)s:%(asctime)s : %(lineno)d :%(message)s',
    datefmt='%Y/%m/%d %H:%M:%S', level=logging.INFO)


def parse_json_file(file):
    if not os.path.exists(file):
        logging.error("{}文件不存在！".format(file))
        exit(1)
    file = open(file, "r", encoding="utf8")
    data_json = json.load(file)
    file.close()
    return data_json


class Cov():
    def __init__(self, changed_list_file, coverity_result_file, output_file,
                 issue_level):
        self.changed_list_file = changed_list_file
        self.coverity_result_file = coverity_result_file
        self.output_file = output_file
        self.issue_level = issue_level
        self.new_issue = list()
        # 自定义过滤路径 如： '/repo/coverity_test_demo/build/build_ci/.*
        self.path_prefix = '.*'
        self.issue_level_map = {
            'Audit': 0,
            'Low': 1,
            'Medium': 2,
            'High': 3
        }

    def parse_cov_issue(self):
        file_list = parse_json_file(self.changed_list_file)
        coverity_results = parse_json_file(self.coverity_result_file)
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
                    reg = re.compile(self.path_prefix + file)
                    if reg.findall(issue['mainEventFilePathname']) and issue[
                        'mainEventLineNumber'] in file_list[file]:
                        logging.info('new ' + issue['checkerProperties'][
                            'impact'] + ': ' + issue['mainEventFilePathname']
                                     + ' line:' + str(
                            issue['mainEventLineNumber']))
                        self.new_issue.append(issue)
        with open(self.output_file, "w") as f:
            json.dump(self.new_issue, f)


def main():
    parser = argparse.ArgumentParser(description='Process some args.')
    parser.add_argument('-f', '--changed_list_file',
                        metavar=str(), required=True,
                        help="changed file list("
                             "eg:/home/xxxx/file_list.json)",
                        type=str)
    parser.add_argument('-c', '--coverity_result_file',
                        metavar=str(), required=True,
                        help="coverity scan result file("
                             "eg:/home/xxxx/cov-result.json)",
                        type=str)
    parser.add_argument('-o', '--output_file',
                        metavar=str(), required=True,
                        help="output file("
                             "eg:/home/xxxx/coverity_result.json)",
                        type=str)
    parser.add_argument('-l', '--issue_level',
                        metavar=str(), required=True,
                        help="coverity issue impact level("
                             "eg:High)",
                        type=str)
    args = parser.parse_args()
    cov = Cov(args.changed_list_file,
              args.coverity_result_file,
              args.output_file,
              args.issue_level
              )
    cov.parse_cov_issue()


if __name__ == "__main__":
    main()
