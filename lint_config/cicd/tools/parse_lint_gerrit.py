import json
import os
c_exclude = []
python_exclude = []
try:
    if os.path.exists('.arclint'):
        with open('.arclint', 'r') as file:
            project_lint = json.load(file)
        if project_lint['linters'].get('c') and project_lint['linters'][
                'c'].get('exclude'):
            c_exclude = project_lint['linters']['c'].get('exclude')
        if project_lint['linters'].get('python') and project_lint['linters'][
                'python'].get('exclude'):
            python_exclude = project_lint['linters']['python'].get('exclude')
except KeyError:
    pass
with open('/home/lint/cicd/.arclint') as lint_file:
    arclint = json.load(lint_file)
arclint['linters']['python']['exclude'] = python_exclude
arclint['linters']['c']['exclude'] = c_exclude
with open('.arclint', 'w') as f:
    json.dump(arclint, f)
