import argparse
import gitlab
from lizardAnalysis import *
from prepareInfomation import *

gitlab_url = 'https://gitlab.test.com'
gitlab_prefix = "git@gitlab.test.com"
gitlab_token = 'xxx'
check_repo =[9686, 9529, 9309, 9293, 9265,7572, 7573, 7620, 7624, 8647, 9107,
             5611, 9241, 7660, 8613, 9309, 9265, 9529, 8936, 9570, 8909, 7523,
             4904, 8082, 9037, 8890, 9607, 4434, 686, 7606,9615]

def convert_http_to_git(url):
    url=url.strip()
    if url.startswith('ssh://'):
        url = url[6:]
        parts = url.split('/', 1)  # 只分割一次
        url = parts[0] + ':' + parts[1] if len(parts) > 1 else parts[0]

    if ".git" not in url:
        url+='.git'

    pattern = gitlab_url + '/(.*)/(.*).git'
    match = re.search(pattern, url)
    if match:
        return gitlab_prefix + f':{match.group(1)}/{match.group(2)}.git'
    else:
        return url
def get_issue_lines(repo_path,commit_hash_before):
    lizardAnalysis = LizardAnalysis()
    issues_list_all = []
    supported_extensions = ['.h', '.h++', '.hh', '.hpp', '.hxx', '.cc', '.c++',
                            '.cpp', '.cxx']
    changedLineInfo_map = prepareInfomation(repo_path,commit_hash_before)
    for file in changedLineInfo_map:
            extension = file[file.rfind('.'):]
            if extension in supported_extensions:
                issues_list = []
                inner_file = repo_path + "/" + file
                issues_list = lizardAnalysis.get_line_issues_list(inner_file, changedLineInfo_map[file].changedLineNumbers,400,file)
                issues_list_all = issues_list_all + issues_list
    return issues_list_all


if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('-p', type=str, help='repo path')
    parser.add_argument('-b', '--commit_hash_before',
                        metavar=str(), required=False, default='HEAD~1',
                        help="ef740178c96fbad6410e0b846de86610ab9c5ba8",
                        type=str)
    parser.add_argument('-r', '--repo_url',
                        metavar=str(), required=True, type=str)
    
    args = parser.parse_args()
    repo_path = args.p
    repo_url = args.repo_url
    repo_url = convert_http_to_git(repo_url)

    # 初始化GitLab连接
    gl = gitlab.Gitlab(url=gitlab_url, private_token=gitlab_token)
    gl.auth()  # 进行安全认证


    # # 通过完整路径获取项目
    try:
        repository_path=repo_url.split(':')[-1].split('.git')[0]
        project = gl.projects.get(repository_path)
        print(f"仓库ID: {project.id}")
    except Exception as e:
        print(f"无法获取仓库信息: {e}")
        exit(0)

    try:
        if project.id in check_repo:
            line_issues_list = get_issue_lines(repo_path,args.commit_hash_before)
            if len(line_issues_list) > 0:
                with open('error.txt', 'a') as f:
                    f.write("ERROR: 当前C++代码函数行数超过最大限制400行\n")
                    for func in line_issues_list:
                        f.write(f'{func["file_name"]} {func["long_name"]} {func["nloc"]}\n')
    except Exception as e:
        print(e)
        exit(0)
    
