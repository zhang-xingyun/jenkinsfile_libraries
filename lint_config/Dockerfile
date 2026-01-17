# Version v1
# docker build -t cr_lint:v1 .
# 基础镜像
FROM hub.test.com/builder/python:3.8.14-bullseye
# 更换源 安装php
RUN rm -rf /etc/apt/sources.list &&\
    wget -P /etc/apt/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/sources.list &&\
    apt update -y &&\
    apt install -y vim php7.4 php7.4-curl php7.4-xml

# arc 工具
COPY arcanist /home/tools/arcanist
COPY libphutil /home/tools/libphutil
ENV PATH /home/tools/arcanist/bin/:$PATH
# 安装lint工具
RUN apt install -y shellcheck && wget -P /usr/local/bin http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/golint &&\
    chmod a+x /usr/local/bin/golint &&\
    wget -P /usr/local/bin http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/cpplint.py &&\
    chmod a+x /usr/local/bin/cpplint.py &&\
    pip install -i https://pypi.test.com/simple certifi==2021.10.8 &&\
    pip install -i https://pypi.test.com/simple requests==2.27.1 &&\
    pip install -i https://pypi.test.com/simple flake8==3.9.2 &&\
    pip install -i https://pypi.test.com/simple pep8 &&\
    pip install phabricator ConfigObj -i https://pypi.test.com/simple &&\
    pip install cookiejar mechanize -i https://pypi.test.com/simple &&\
    wget -P /usr/local/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/jdk-11.0.13.tar.gz &&\
    tar -xvzf /usr/local/jdk-11.0.13.tar.gz -C /usr/local/
# java环境
ENV JAVA_HOME /usr/local/jdk-11.0.13
ENV JRE_HOME ${JAVA_HOME}/jre
ENV CLASSPATH .:${JAVA_HOME}/lib:${JRE_HOME}/lib
ENV PATH ${JAVA_HOME}/bin:$PATH
RUN cp -r /usr/local/jdk-11.0.13 /usr/local/java
ENV PATH ${JAVA_HOME}/bin:$PATH
# 配置arc环境
RUN wget -P /root/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/.gitconfig &&\
    wget -P /root/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/.arcrc &&\
    chmod 600 /root/.arcrc &&\
    wget -P /usr/local/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/rust-1.65.0-x86_64-unknown-linux-gnu.tar.gz &&\
    tar -xvzf /usr/local/rust-1.65.0-x86_64-unknown-linux-gnu.tar.gz -C /usr/local/ &&\
    sh /usr/local/rust-1.65.0-x86_64-unknown-linux-gnu/install.sh &&\
    rm -rf /usr/local/rust* &&\
    wget -P /home/ http://art.k8s-idc.test.com/artifactory/static-resource/common/lint/agent.jar


CMD ["bash"]