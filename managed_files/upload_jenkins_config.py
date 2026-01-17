# -*- coding: UTF-8 -*-

import json
import os.path
import argparse
import requests

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 "
                  "Safari/537.36 Edg/108.0.1462.46",
}


class JenkinsManagedFiles(object):

    def __init__(self, username, password, c_id):
        self.domain = 'https://ci-earth.test.com:8443'
        self.jenkins_username = username
        self.jenkins_password = password
        self.content = ''
        self.sessions = requests.session()
        self.c_id = c_id
        self.load_file()

    def load_file(self):
        file_path = f"./managed_files/jenkinsfiles/{self.c_id}"
        if not os.path.exists(file_path):
            raise FileExistsError(f'{self.c_id} 文件不存在!')
        with open(file_path, 'r') as file:
            self.content = file.read()

    def login(self):
        url = f'{self.domain}/j_spring_security_check'
        data = {
            "j_username": self.jenkins_username,
            "j_password": self.jenkins_password,
            "from": "/",
            "Submit": "Sign+in",
            "remember_me": "on"
        }
        self.sessions.post(url, data=data, headers=headers)

    def post_data(self):
        config_content = self.content
        config = {
            "config": {
                "stapler-class": "org.jenkinsci.plugins."
                                 "configfiles.groovy.GroovyScript",
                "id": self.c_id,
                "providerId": "org.jenkinsci.plugins.configfiles."
                              "groovy.GroovyScript",
                "name": "GroovyConfig", "comment": "",
                "content": config_content
            }
        }
        url = f'{self.domain}/configfiles/saveConfig'
        data = {
            "stapler-class": "org.jenkinsci.plugins.configfiles."
                             "groovy.GroovyScript",
            "config.id": self.c_id,
            "config.providerId": "org.jenkinsci.plugins.configfiles."
                                 "groovy.GroovyScript",
            "config.name": "GroovyConfig",
            "config.comment": "",
            "config.content": config_content,
            "json": json.dumps(config),
            "Submit": "Submit"
        }
        self.sessions.post(url, data=data, headers=headers)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument("-u", "--username",
                        help="get the username ")
    parser.add_argument("-p", "--password",
                        help="get the password ")
    parser.add_argument("-id", "--id",
                        help="get the id")
    args = parser.parse_args()
    j = JenkinsManagedFiles(args.username, args.password, args.id)
    j.login()
    j.post_data()
