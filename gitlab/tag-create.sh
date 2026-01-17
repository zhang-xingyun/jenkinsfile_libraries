#! /bin/bash


SCRIPT=$(basename $0)
tag_name=$(basename "$1")
tag_message=$(basename "$2")
xml_file=$(basename "$3")

function help_info {
   echo -e "\nNotice: 请提供tag名称和tag message，如果是manifest库，请补充提供xml文件,示例： \n  sh $SCRIPT tag-name commit_message [default.xml]"
   exit 1
}

function tag_create {
	echo "tag_name" $tag_name
	echo "tag_message" $tag_message

	git tag -a $tag_name -m $tag_message
	git push origin $tag_name
}

function tag_create_repo {
	echo "tag_name" $tag_name
	echo "tag_message" $tag_message
	echo "xml_file" $xml_file
	
	if [ -f current.xml ]  
		then
			echo "xml_file is current"
		else 
			cp $xml_file current.xml
	fi
	sed -i "1 i${tag_message}" current.xml
	echo "`cat current.xml`"
	
	repo forall -c git tag -a $tag_name -m "`cat current.xml`"
	repo forall -c git push gitlab $tag_name
}


if [ $# -lt 2 ] ; then
   help_info
   
elif [ $# -lt 3 ] ; then
	tag_create
else 
	tag_create_repo

fi