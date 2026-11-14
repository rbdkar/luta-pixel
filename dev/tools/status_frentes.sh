#!/bin/bash
# Situação de cada frente: commits à frente da main, arquivos mudados, último commit e sujeira na cópia.
cd /home/claude/game
printf "%-10s %4s %5s  %-8s %s\n" frente cmts arqs sujos "último commit"
for n in combate ia audio interface cenarios sprites; do
  b=feat/$n
  c=$(git rev-list --count main..$b)
  f=$(git diff --name-only main...$b | wc -l)
  d=$(git -C /home/claude/wt/$n status --porcelain | wc -l)
  l=$(git log -1 --format="%cr · %s" $b | cut -c1-70)
  printf "%-10s %4s %5s  %-8s %s\n" $n $c $f $d "$l"
done
echo "main suja: $(git status --porcelain | wc -l) arquivo(s)"
