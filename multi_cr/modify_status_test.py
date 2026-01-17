import json
import sys
import requests
import argparse

api_token = ''


def modify_buildable_status(buildable_id):
    data = {
        "api.token": api_token,
        "buildableId": buildable_id
    }

    response = requests.post(
        'https://cr-test.test.com/api/audit.modifybuildablestate', data=data)
    response.raise_for_status()


def modify_build_status(build_id):
    data = {
        "api.token": api_token,
        "buildId": build_id
    }

    response = requests.post(
        'https://cr-test.test.com/api/audit.modifybuildstate', data=data)
    response.raise_for_status()


def modify_target_status(target_id):
    data = {
        "api.token": api_token,
        "targetId": target_id
    }

    response = requests.post(
        'https://cr-test.test.com/api/audit.modifytargetstate', data=data)
    response.raise_for_status()


def create_comment(revision_id):
    data = {
        "api.token": api_token,
        "revision_id": revision_id,
        "action": 'request_review'
    }

    response = requests.post(
        'https://cr-test.test.com/api/differential.createcomment', data=data)
    response.raise_for_status()


def target_search(phid):
    data = {
        "api.token": api_token,
        "constraints[phids][0]": phid
    }

    response = requests.post(
        'https://cr-test.test.com/api/harbormaster.target.search', data=data)
    response.raise_for_status()

    data = json.loads(response.text)
    target_id = data['result']['data'][0]['id']
    build_phid = data['result']['data'][0]['fields']['buildPHID']

    return target_id, build_phid


def differential_query(revision_id):
    data = {
        "api.token": api_token,
        "ids[0]": revision_id
    }

    response = requests.post(
        'https://cr-test.test.com/api/differential.query', data=data)
    response.raise_for_status()

    data = json.loads(response.text)
    revision_phid = data['result'][0]['phid']

    return revision_phid


def build_search_id(phid):
    data = {
        "api.token": api_token,
        "constraints[phids][0]": phid
    }

    response = requests.post(
        'https://cr-test.test.com/api/harbormaster.build.search', data=data)
    response.raise_for_status()

    data = json.loads(response.text)
    build_id = data['result']['data'][0]['id']
    buildable_phid = data['result']['data'][0]['fields']['buildablePHID']

    return build_id, buildable_phid


def build_search_fail(phid):
    data = {
        "api.token": api_token,
        "constraints[buildables][0]": phid
    }

    response = requests.post(
        'https://cr-test.test.com/api/harbormaster.build.search', data=data)
    response.raise_for_status()

    data = json.loads(response.text)

    count = 0
    fail_builds = []

    for item in data['result']['data']:
        build_status = item['fields']['buildStatus']
        if build_status['value'] != 'passed':
            fail_builds.append(item['id'])
            count += 1

    return count, fail_builds


def buildable_search_phid(phid):
    data = {
        "api.token": api_token,
        "constraints[phids][0]": phid
    }

    response = requests.post(
        'https://cr-test.test.com/api/harbormaster.buildable.search',
        data=data)
    response.raise_for_status()

    data = json.loads(response.text)
    buildable_id = data['result']['data'][0]['id']
    revision_phid = data['result']['data'][0]['fields']['containerPHID']

    return buildable_id, revision_phid


def main(args):
    parser = argparse.ArgumentParser(
        description='Process command line arguments.')

    parser.add_argument('revision_id', type=str, help='the revision id')
    parser.add_argument('phid', type=str, help='the phid')

    args = parser.parse_args(args)

    revision_id = args.revision_id[1:]
    phid = args.phid

    target_id, build_phid = target_search(phid)
    build_id, buildable_phid = build_search_id(build_phid)
    fail_build_count, fail_builds = build_search_fail(buildable_phid)
    buildable_id, revision_phid = buildable_search_phid(buildable_phid)

    if fail_build_count == 0 \
            or differential_query(revision_id) != revision_phid \
            or build_id not in fail_builds:
        print("Error: Invalid input")
        exit(1)

    if fail_build_count == 1:
        modify_target_status(target_id)
        modify_build_status(build_id)
        modify_buildable_status(buildable_id)
        create_comment(revision_id)
    else:
        modify_target_status(target_id)
        modify_build_status(build_id)

    print("success")


if __name__ == "__main__":
    main(sys.argv[1:])

