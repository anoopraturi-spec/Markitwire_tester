#!/bin/bash

EXPR="^[[:space:]]*Broker( 2)?\[|Recipient|Originator"

grep -v '^<' $1 | egrep -v "$EXPR" > $1.cleaned
grep -v '^<' $2 | egrep -v "$EXPR" > $2.cleaned

RESULT=`diff -u $1.cleaned $2.cleaned | wc -l`
rm $1.cleaned
rm $2.cleaned

if [ 0 -eq $RESULT ]; then
    echo $1 == $2
    exit 0
fi

exit 1
