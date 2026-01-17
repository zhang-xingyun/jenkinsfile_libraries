#!/usr/bin/env python
# -*- coding: UTF-8 -*-
import os
import re
import json
import subprocess
import requests
import argparse

'''
the script qurey PH for a give revuiew id: 
input :
reviewid input the review id number 

output:
-t  output test plan, 
-p  output parent
-c  output child 
-s  output patch info

the output format diff when need one output or multiple output

'''

parser = argparse.ArgumentParser()
parser.add_argument('-testplan', type=str, default=False,
                    help="get the test plan")
parser.add_argument("-parent", type=str, default=False,
                    help="get the parent of list")
parser.add_argument("-child", type=str, default=False,
                    help="get the child list")
parser.add_argument("-patch", type=str, default=False,
                    help="get the patch info")
parser.add_argument("-callback", type=str, default=False,
                    help="get the patch info")
parser.add_argument("-callback_self", type=str, default=False,
                    help="call back self")
parser.add_argument("-rulename", type=str, default=False,
                    help="get the patch info")
parser.add_argument("-branch", type=str, default=False,
                    help="get the branch")
parser.add_argument("-revision", type=str, default=False,
                    help="get the branch")
parser.add_argument("-repoaddr", type=str, default=False,
                    help="get the repoaddr")
parser.add_argument("-container", type=str, default=False,
                    help="get the container")
parser.add_argument("-localcr", type=str, default=False,
                    help="get the localcr")

ph_host = 'https://cr.test.com'
ph_token = 'xxxx'
api_token = 'xxxx'
headers = {
    'Cookie': 'phsid=afujsiyggorkaie5j7bfqvzz7rb2eakwmupephn3; phusr=robot'
}


# cr信息
def get_differential(_id):
    differential_query = f'{ph_host}/api/differential.query'
    data = {
        'ids[0]': _id,
        "api.token": ph_token,
    }
    response = requests.post(differential_query, data=data)
    return response.json()


#
def get_parent(container_phid):
    url = f'{ph_host}/search/rel/revision.has-parent/{container_phid}/'
    data = {
        '__ajax__': True,
        "api.token": ph_token,
    }
    response = requests.post(url, data=data, headers=headers)
    result = json.loads(response.text[9:])
    parents = result['javelin_behaviors']['phabricator-object-selector'][0][
        'handles']
    if parents:
        print('True')
        for p in parents.values():
            return p['uri']
    else:
        print('None')
        return None


# 获取子集信息
def get_child(container_phid):
    url = f'{ph_host}/search/rel/revision.has-child/{container_phid}/'
    data = {
        '__ajax__': True,
        "api.token": ph_token,
    }
    response = requests.post(url, data=data, headers=headers)
    result = json.loads(response.text[9:])
    child = result['javelin_behaviors']['phabricator-object-selector'][0][
        'handles']
    #print(child)
    if child:
        print('True')
    else:
        print('None')


# patch 子集代码
def patch_child_repo(container_phid, branch):
    url = f'{ph_host}/search/rel/revision.has-child/{container_phid}/'
    data = {
        '__ajax__': True,
        "api.token": ph_token,
    }
    response = requests.post(url, data=data, headers=headers)
    result = json.loads(response.text[9:])
    print(result)
    child = result['javelin_behaviors']['phabricator-object-selector'][0][
        'handles']
    print(child)
    if not child:
        return
    for index, value in enumerate(child.values()):
        revision_id = value['uri'][2:]
        print(revision_id)
        response = get_rela_repo_info(revision_id)
        repo_addr = response["repo"]
        repo_name = repo_addr.split('/')[-1]
        if repo_name.endswith('git'):
            repo_name = repo_name[:-4]
        path = os.getcwd()
        if not os.path.exists(repo_name):
            runcmd(f'git clone {repo_addr}')
        os.chdir(f'{path}/{repo_name}')
        runcmd(
            f'arc patch --nobranch D{response["id"]} --force --conduit-uri=https://cr.test.com/ --conduit-token={ph_token} --skip-dependencies')
        os.chdir(path)


# 获取仓库地址
def get_rela_repo_info(_id):
    revision = get_differential(_id)
    repository_search = f'{ph_host}/api/diffusion.repository.search'

    data = {"api.token": ph_token,
            "queryKey": "active",
            'constraints[phids][0]': revision['result'][0]['repositoryPHID'],
            'attachments[uris]': True,
            'attachments[projects]': True}
    response = requests.get(url=repository_search, params=data)

    uri_info_list = response.json()['result']['data'][0][
        'attachments']['uris']['uris']
    gitlab_repo_url = ""
    for index, URI_Info in enumerate(uri_info_list):
        uri_str = URI_Info['fields']['uri']['display']
        if uri_str.find("gitlab.test.com") != -1:
            gitlab_repo_url = uri_str
            break
    return {
        'id': revision['result'][0]['id'],
        'branch': revision['result'][0]['branch'],
        'repo': gitlab_repo_url
    }


# 子级状态回写
def callback(container_phid, build_name):
    #print(container_phid)
    #print(build_name)
    url = f'{ph_host}/search/rel/revision.has-child/{container_phid}/'
    data = {
        '__ajax__': True,
        "api.token": ph_token,
    }

    response = requests.post(url, data=data, headers=headers)
    result = json.loads(response.text[9:])
    child = result['javelin_behaviors']['phabricator-object-selector'][0][
        'handles']
    for value in child.values():
        revision_id = value['uri'][2:]
        revision_url = f'{ph_host}/D{revision_id}'
        revision_response = requests.get(revision_url, headers=headers)
        build = re.search(rf'Build (\d+):\s{build_name}',
                          revision_response.text)
        if build:
            #print(build.group(0))
            build = build.group(1)
            print(build)
            build_url = f'{ph_host}/harbormaster/build/{build}/'
            build_response = requests.get(build_url, headers=headers)
            target = re.search(r'target.phid</td><td class="wide">(.*?)</td>',
                               build_response.text)
            if target:
                target_id = target.group(1)
                #print(target_id)
                send_msg_url = f'{ph_host}/api/harbormaster.sendmessage'
                data = {
                    'api.token': ph_token,
                    'type': 'pass',
                    'buildTargetPHID': target_id
                }
                message_response = requests.post(send_msg_url, data=data)
                print(message_response.text)
                print(f"{revision_id} {target_id}")
                modify_status(revision_id,target_id)


# 自己状态回写
def callback_self(revision_id, build_name):
    #print(revision_id)
    #print(build_name)
    revision_url = f'{ph_host}/D{revision_id}'
    revision_response = requests.get(revision_url, headers=headers)
    build = re.search(rf'Build (\d+):\s{build_name}',
                      revision_response.text)
    if build:
        build = build.group(1)
        print(build)
        build_url = f'{ph_host}/harbormaster/build/{build}/'
        build_response = requests.get(build_url, headers=headers)
        target = re.search(r'target.phid</td><td class="wide">(.*?)</td>',
                           build_response.text)
        if target:
            target_id = target.group(1)
            #print(target_id)
            send_msg_url = f'{ph_host}/api/harbormaster.sendmessage'
            data = {
                'api.token': ph_token,
                'type': 'pass',
                'buildTargetPHID': target_id
            }
            message_response = requests.post(send_msg_url, data=data)
            print(message_response.text)
            print(f"{revision_id} {target_id}")
            modify_status(revision_id, target_id)


# patch 父代码
def patch_cr_revision(addr, branch, revision):
    repo_name = addr.split('/')[-1]
    if repo_name.endswith('git'):
        repo_name = repo_name[:-4]
    path = os.getcwd()
    if not os.path.exists(repo_name):
        runcmd(f'git clone {addr} -b {branch}')
    os.chdir(f'{path}/{repo_name}')
    runcmd(
        f'arc patch --nobranch D{revision} --force --conduit-uri=https://cr.test.com/ --conduit-token={ph_token} --skip-dependencies')
    os.chdir(path)


def runcmd(command):
    ret = subprocess.run(
        command, shell=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def get_container(revision_id):
    data = {
        'constraints[ids][0]': revision_id,
        'api.token': ph_token
    }
    url = f'{ph_host}/api/differential.revision.search'
    response = requests.post(url, data=data)
    container = response.json()['result']['data'][0]['phid']
    print(container)


def post_child(container_phid, build_name, localcr):
    # 父单链接
    # revision = get_parent(container_phid)
    url = f'{ph_host}/search/rel/revision.has-parent/{container_phid}/'
    data = {
        '__ajax__': True,
        "api.token": ph_token,
    }
    response = requests.post(url, data=data, headers=headers)
    result = json.loads(response.text[9:])
    parents = result['javelin_behaviors']['phabricator-object-selector'][0][
        'handles']
    revision = None
    if parents:
        for p in parents.values():
            revision = p['uri']
            break
    else:
        print('None')
        return None
    if not parents:
        return
    cr_url = f'{ph_host}{revision}'
    response = requests.get(cr_url, headers=headers)
    # 获取父单build 的id
    build_id = re.search(
        rf'<a href="/harbormaster/build/(\d+)/" class="phui-handle">Build \d+: {build_name}</a>',
        response.text)
    if build_id:
        build_id = build_id.group(1)
        data = {
            'api.token': ph_token,
            'constraints[ids][0]': build_id
        }
        # 获取父单build的结果
        response = requests.post(ph_host + '/api/harbormaster.build.search',
                                 data=data)
        data = response.json()['result']['data']
        if data:
            status = data[0]['fields']['buildStatus']['value']
            if status == 'passed':
                # build_url = f'{ph_host}/harbormaster/build/{build_id}/'
                # print(build_url)
                callback_self(localcr, build_name)
            print(status)
        else:
            print('None')
        return
    print('None')




def modify_buildable_status(buildable_id):
    data = {
        "api.token": api_token,
        "buildableId": buildable_id
    }

    response = requests.post(
        'https://cr.test.com/api/audit.modifybuildablestate', data=data)
    response.raise_for_status()


def modify_build_status(build_id):
    data = {
        "api.token": api_token,
        "buildId": build_id
    }

    response = requests.post(
        'https://cr.test.com/api/audit.modifybuildstate', data=data)
    response.raise_for_status()


def modify_target_status(target_id):
    data = {
        "api.token": api_token,
        "targetId": target_id
    }

    response = requests.post(
        'https://cr.test.com/api/audit.modifytargetstate', data=data)
    response.raise_for_status()


def create_comment(revision_id):
    data = {
        "api.token": api_token,
        "revision_id": revision_id,
        "action": 'request_review'
    }

    response = requests.post(
        'https://cr.test.com/api/differential.createcomment', data=data)
    response.raise_for_status()


def target_search(phid):
    data = {
        "api.token": api_token,
        "constraints[phids][0]": phid
    }

    response = requests.post(
        'https://cr.test.com/api/harbormaster.target.search', data=data)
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
        'https://cr.test.com/api/differential.query', data=data)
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
        'https://cr.test.com/api/harbormaster.build.search', data=data)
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
        'https://cr.test.com/api/harbormaster.build.search', data=data)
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
        'https://cr.test.com/api/harbormaster.buildable.search', data=data)
    response.raise_for_status()

    data = json.loads(response.text)
    buildable_id = data['result']['data'][0]['id']
    revision_phid = data['result']['data'][0]['fields']['containerPHID']

    return buildable_id, revision_phid

def modify_status(revision_id,phid):
    target_id, build_phid = target_search(phid)
    build_id, buildable_phid = build_search_id(build_phid)
    fail_build_count, fail_builds = build_search_fail(buildable_phid)
    buildable_id, revision_phid = buildable_search_phid(buildable_phid)

    if differential_query(revision_id) != revision_phid :
        print("Error: Invalid input")
        return

    if fail_build_count == 0 or build_id not in fail_builds:
        print("no operation,success")
        return

    if fail_build_count == 1:
        modify_target_status(target_id)
        modify_build_status(build_id)
        modify_buildable_status(buildable_id)
        create_comment(revision_id)
    else:
        modify_target_status(target_id)
        modify_build_status(build_id)

    print("success")


args = parser.parse_args()

# 输入cr id 获取test plan
if args.testplan:
    res = get_differential(args.testplan)
    try:
        print(res['result'][0]['testPlan'])
    except Exception as e:
        print("print with error:" + str(e))
        print(res['result'][0]['testPlan'].encode(encoding="utf-8"))
# 输入 container.phid 查看是否有父级
if args.parent:
    get_parent(args.parent)
# 输入 container.phid 查看是否有子级
if args.child:
    get_child(args.child)
# 输入cr id 获取 container.phid
if args.revision:
    get_container(args.revision)

# 输入父级 container.phid和分支，patch子集
if args.patch and args.branch:
    patch_child_repo(args.patch, args.branch)
# 输入父级仓库地址和分支和cr id， patch父级代码
if args.repoaddr and args.branch and args.revision:
    patch_cr_revision(args.repoaddr, args.branch, args.revision)
# 输入rule name 进行父集状态回写
if args.callback_self and args.rulename:
    callback_self(args.callback_self, args.rulename)
# 输入rule name 进行子集状态回写
if args.callback and args.rulename:
    callback(args.callback, args.rulename)
# 子级，输入rule name， container.phid， 子级cr，查询父级任务是否成功
if args.rulename and args.container and args.localcr:
    post_child(args.container, args.rulename, args.localcr)
