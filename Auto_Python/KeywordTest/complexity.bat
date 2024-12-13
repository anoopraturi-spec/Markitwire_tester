@echo off
echo ************************************************************************
echo * Cylomatic Complexity calculation for the KeywordKest package.        *
echo * Only those functions with a complexity of 5 or higher are displayed. *
echo * Functions with a complexity greater than 10 should be refactored     *
echo * in order to reduce their complexity to less than 10.                 *
echo ************************************************************************
@echo on
c:\Python27\scripts\radon.exe cc n:\Perforce\testing\MarkitWire_QTP\Auto_Python\KeywordTest -s -nb -o=score
@echo off
Pause