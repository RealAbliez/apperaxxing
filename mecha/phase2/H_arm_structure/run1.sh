# one part, one mesh size: solve, stresses, life
python fem.py $1 $2 | tail -1; python combine.py $1$2; python dyn.py life $1$2 ${3:-nominal}
