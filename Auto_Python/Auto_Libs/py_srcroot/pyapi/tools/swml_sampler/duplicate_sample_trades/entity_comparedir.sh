#!/bin/bash
DUPLICATES=''
for f in `find $1 -name '*.dump' | grep -v CopyPremium | sort`
    do if [ 0 -eq `echo -e $DUPLICATES | grep $f | wc -l` ]; then
        for g in `find $1 -name '*.dump' | grep -v CopyPremium | sort`
            do if [ $f '<' $g ]; then
                if `dirname $0`/entity_compare.sh $f $g; then
                    DUPLICATES="$DUPLICATES\n$g";
                fi
            fi
        done
    fi
done
