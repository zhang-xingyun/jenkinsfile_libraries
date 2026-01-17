#!/usr/bin/env python
# -*- coding: UTF-8 -*-
import requests
import logging
import json
import argparse

API_TOKEN = 'xxx'
diff_query = 'https://cr.test.com/api/differential.querydiffs'


def get_ph_data(url, data):
    response = requests.get(url, params=data)
    ret = ""
    if response.status_code != 200:
        logging.error("Error occurred while processing request to PH")
        return ret
    try:
        ret = json.loads(response.text)
    except Exception:
        logging.error("Error occurred when parsing PH response")
    return ret


def get_nolint(diff_id):
    """
    Phabricator request
    """
    data = dict()
    data['api.token'] = API_TOKEN
    data['ids[0]'] = diff_id
    response = get_ph_data(diff_query, data)
    ret = ""
    try:
        ret = response['result'][str(diff_id)]['lintStatus']
    except Exception:
        logging.error("Error occurred when get lintstatus ")
    return ret


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--diff_id',
                        metavar=str(), required=True,
                        help="input diff_id",
                        type=str)
    args = parser.parse_args()
    lint_status = get_nolint(int(args.diff_id))
    print("lint_status: {}".format(lint_status))
    try:
        if lint_status == '4':
            with open('nolint', 'w') as f:
                f.write('nolint')
    except Exception:
        logging.error("create nolint file ")


if __name__ == '__main__':
    main()
