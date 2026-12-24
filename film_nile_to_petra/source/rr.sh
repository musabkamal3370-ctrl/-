N=$(python3 -c "import json;print(int(round(json.load(open('timeline.json'))['total']*25)))")
rm -f work/c_*.mp4;for((i=0;i<N;i+=660));do echo $i $((i+660)) work/c_$(printf %05d $i).mp4;done|xargs -P 4 -L1 python3 comp.py render && ls work/c_*.mp4|sed "s|work/|file '|;s|$|'|" > work/l.txt && echo ALLDONE
