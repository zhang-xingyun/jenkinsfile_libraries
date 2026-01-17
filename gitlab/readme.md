# gitlab_br_tag.py使用方法说明：

## 在python-gitlab.cfg中配置账号的token；

需要确保使用的账号有developer权限

## python3 gitlab_br_tag.py [操作类型] [url链接] [源分支] [xml文件名称] [目标分支/tag名称]  

操作类型:branch-create,tag-create"

url链接:web-url of repo:https://gitlab.test.com/xxxx/xx

源分支:创建br/tag基于的分支名称

xml文件名称:如果是manifest仓库，提供xml文件，如果不涉及，则标记为'noxml'

目标分支/tag名称:需要创建的分支，tag名称
