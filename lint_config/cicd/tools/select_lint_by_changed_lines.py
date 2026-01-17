#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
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


class Cov:
    def __init__(self, changed_list_file, lint_result_file):
        self.changed_list_file = changed_list_file
        self.lint_result_file = lint_result_file
        self.new_issue = dict()

    def parse_cov_issue(self):
        file_list = parse_json_file(self.changed_list_file)
        # lint_results = parse_json_file(self.lint_result_file)
        with open(self.lint_result_file) as lf:
            line_list = lf.readlines()
            for line in line_list:
                if not line or line.strip() == "":
                    continue
                data_json = json.loads(line)
                for path, issues in data_json.items():
                    new_path = path.replace('\\', '')
                    print(new_path)
                    if new_path in file_list.keys():
                        for issue in issues:
                            if issue['severity'] == 'error' and issue[
                                'line'] in \
                                    file_list[new_path]:
                                logging.info(
                                    'new lint ' + issue[
                                        'severity'] + ': ' + path
                                    + ' line:' + str(issue['line']))
                                if path not in self.new_issue.keys():
                                    self.new_issue[path] = list()
                                self.new_issue[path].append(issue)
        return self.new_issue


def main():
    parser = argparse.ArgumentParser(description='Process some args.')
    parser.add_argument('-f', '--changed_list_file',
                        metavar=str(), required=True,
                        help="changed file list("
                             "eg:/home/xxx/file_list.json)",
                        type=str)
    parser.add_argument('-l', '--lint_result_file',
                        metavar=str(), required=True,
                        help="lint result file("
                             "eg:/home/xxx/lint-result.json)",
                        type=str)
    args = parser.parse_args()
    cov = Cov(args.changed_list_file,
              args.lint_result_file
              )
    issue = cov.parse_cov_issue()
    with open(".phabricator-lint.org", "w") as f:
        json.dump(issue, f)


if __name__ == "__main__":
    main()
