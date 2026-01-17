import requests
import re
import os
import subprocess
import argparse

ph_host = 'https://cr.test.com'
ph_token = 'xxxx'
headers = {
    'Cookie': 'phsid=afujsiyggorkaie5j7bfqvzz7rb2eakwmupephn3; phusr=robot'
}
re_match = r'\[.*?\s(\d+?)/(\d+?)\]'


def get_differential_with_testplan(testplan, limit=5):
    differential_query = f'{ph_host}/api/differential.query'
    data = {
        "testplan[0]": testplan,
        "api.token": ph_token,
        "status": "status-open",
        "limit": limit
    }
    response = requests.post(differential_query, data=data)
    return response.json()


# 获取 cr信息
def get_differential(_id):
    differential_query = f'{ph_host}/api/differential.query'
    data = {
        'ids[0]': _id,
        "api.token": ph_token,
    }
    response = requests.post(differential_query, data=data)
    return response.json()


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


def runcmd(command):
    ret = subprocess.run(
        command, shell=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)


# 通过cr的test plan获取所有相同test plan的cr，查看数量和message里面的数量是否一致，
# 不一致退出并打印not ready
def patch_code(revision_id):
    revision = get_differential(revision_id)
    testplan = revision['result'][0]['testPlan']
    path = os.path.dirname(os.path.dirname
                           (os.path.dirname(os.path.abspath(__file__))))
    patch_list = []
    patch_map = {}
    total = 0
    differentials = get_differential_with_testplan(testplan)
    for differential in differentials['result']:
        if differential['testPlan'] != testplan:
            continue
        elif not re.search(re_match, differential['title']):
            continue
        index = int(re.search(re_match, differential['title']).group(1))
        total = int(re.search(re_match, differential['title']).group(2))
        patch_list.append(index)
        patch_map[index] = differential
    if total != len(patch_list):
        print('not redy')
        return
    patch_list.sort()
    for i in patch_list:
        revision_id = patch_map[i]['id']
        response = get_rela_repo_info(revision_id)
        repo_addr = response["repo"]
        repo_name = repo_addr.split('/')[-1]

        if repo_name.endswith('git'):
            repo_name = repo_name[:-4]
        repo_name = os.path.join(path, repo_name)
        if not os.path.exists(repo_name):
            runcmd(
                f'git clone {repo_addr} --depth 1 -b {patch_map[i]["branch"]} {repo_name}')
        os.chdir(repo_name)
        try:
            runcmd(
                f'arc patch --nobranch D{response["id"]}')
        except Exception as e:
            print(e)
        os.chdir(path)
    print('patch code')


# 拿到cr id之后，查询相同的test plan cr，将plan状态回写
def callback(cr_id, build_name):
    revision = get_differential(cr_id)
    testplan = revision['result'][0]['testPlan']
    patch_list = []
    patch_map = {}
    total = 0
    differentials = get_differential_with_testplan(testplan)
    for differential in differentials['result']:
        if differential['testPlan'] != testplan:
            continue
        elif not re.search(re_match, differential['title']):
            continue
        index = int(re.search(re_match, differential['title']).group(1))
        total = int(re.search(re_match, differential['title']).group(2))
        patch_map[index] = differential
        patch_list.append(index)
    if total != len(patch_list):
        print('not redy')
        return
    for r in patch_map.values():
        revision_id = r['id']
        revision_url = f'{ph_host}/D{revision_id}'
        revision_response = requests.get(revision_url, headers=headers)
        build = re.search(
            rf'<a href="(/harbormaster/build/\d+)/" class="phui-handle">Build \d+: {build_name}</a>',
            revision_response.text)
        if build:
            build = build.group(1)
            build_url = f'{ph_host}{build}/'

            build_response = requests.get(build_url, headers=headers)
            target = re.search(r'target.phid</td><td class="wide">(.*?)</td>',
                               build_response.text)
            if target:
                target_id = target.group(1)
                send_msg_url = f'{ph_host}/api/harbormaster.sendmessage'
                data = {
                    'api.token': ph_token,
                    'type': 'pass',
                    'buildTargetPHID': target_id
                }
                message_response = requests.post(send_msg_url, data=data)


parser = argparse.ArgumentParser()
parser.add_argument("-revision", type=str, default=False,
                    help="get the revision")
parser.add_argument("-cr_id", type=str, default=False,
                    help="get the cr id")
parser.add_argument("-build_name", type=str, default=False,
                    help="get the build name")

args = parser.parse_args()
# patch代码
if args.revision:
    patch_code(args.revision)
# 状态回写
if args.cr_id and args.build_name:
    callback(args.cr_id, args.build_name)
