#!/bin/bash
# commit a staging directory (mirrors chain paths) onto branch w42-p2 (created off ce24019 if absent) by plumbing:
# no checkout, the integrator work tree is untouched.  usage: p2_commit.sh STAGEDIR "message"
set -e
STAGE=$1; MSG=$2
cd /data/paper_build/r42/work/chain
BR=w42-p2
PARENT=$(git rev-parse -q --verify refs/heads/$BR || git rev-parse ce24019)
export GIT_INDEX_FILE=/tmp/p2_index_$$
git read-tree $PARENT
( cd $STAGE && find . -type f | sed "s|^\./||" ) | while read f; do
  h=$(git hash-object -w "$STAGE/$f"); git update-index --add --cacheinfo 100644,$h,"$f"; done
T=$(git write-tree); C=$(echo "$MSG" | git commit-tree $T -p $PARENT)
git update-ref refs/heads/$BR $C
rm -f $GIT_INDEX_FILE
echo $C
