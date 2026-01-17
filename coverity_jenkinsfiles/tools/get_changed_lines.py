#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import re
import logging
import json
import argparse
import subprocess

logging.basicConfig(
    format='%(levelname)s:%(asctime)s : %(lineno)d :%(message)s',
    datefmt='%Y/%m/%d %H:%M:%S', level=logging.INFO)


class Cov():
    def __init__(self, commit_hash_before, commit_hash_after, output_file):
        self.result = list()
        self.commit_hash_before = commit_hash_before
        self.commit_hash_after = commit_hash_after
        self.output_file = output_file

    def runcmd(self, command):
        # print('run cmd---- ', command)
        try:
            ret = subprocess.run(
                command, shell=True,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except Exception as e:
            print(e)
            print('run cmd exception change to gpk ---- ', command)
            return (False, '')
        if ret.returncode != 0:
            # print('error', command, ret.stdout)
            print("error:", command, ret.returncode)
            # sys.exit(1)
            return (False, ''.join(map(chr, ret.stdout)))
        return (True, ''.join(map(chr, ret.stdout)))

    def get_changed_lines(self):
        command_diff = 'git diff ' + self.commit_hash_before + ' ' + \
                         self.commit_hash_after
        ret, diff_content = self.runcmd(command_diff)
        if not ret:
            logging.error(command_diff, 'error')
        logging.debug(diff_content)
        file_line = self.get_file_name_and_line(diff_content)
        with open(self.output_file, "w") as f:
            json.dump(file_line, f)

    def get_file_name_and_line(self, content):
        """获取改动文件路径和改动代码行"""
        data_dict = dict()
        pattern_1 = re.compile('---\ (a/)?.*')
        pattern_2 = re.compile('\+\+\+\s+b/(.*)')
        pattern_3 = re.compile(
            '@@\ -[0-9]+(,[0-9]+)?\ \+([0-9]+)(,[0-9]+)?\ @@.*')
        pattern_4 = re.compile('^($esc\[[0-9;]*m)*([\ +-])')
        logging.debug('start get file line')
        try:
            file_name = ''
            line = 0
            for code in content.split("\n"):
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
                    logging.debug('line is:' + str(line))
                elif pattern_4.search(code):
                    logging.debug(code)
                    ff = pattern_4.search(code).group(2)
                    logging.debug(ff)
                    if ff == '+':
                        data_dict[file_name].append(line)
                    if ff != '-':
                        line = line + 1

            logging.debug(data_dict)
        except Exception as e:
            logging.debug(e)
        logging.info(data_dict)
        logging.debug('end get file line')
        return data_dict


def main():
    parser = argparse.ArgumentParser(description='Process some args.')
    parser.add_argument('-o', '--output_file',
                        metavar=str(), required=True,
                        help="output file("
                             "eg:/home/xxxx/changed_file_lines.json)",
                        type=str)
    parser.add_argument('-b', '--commit_hash_before',
                        metavar=str(), required=False, default='HEAD^',
                        help="ef740178c96fbad6410e0b846de86610ab9c5ba8",
                        type=str)
    parser.add_argument('-a', '--commit_hash_after',
                        metavar=str(), required=False, default='HEAD',
                        help="e4dda4643ce1e21299b7774faff4edcdb6bb8f1e",
                        type=str)
    args = parser.parse_args()
    cov = Cov(args.commit_hash_before, args.commit_hash_after,
              args.output_file)
    cov.get_changed_lines()


if __name__ == "__main__":
    main()
