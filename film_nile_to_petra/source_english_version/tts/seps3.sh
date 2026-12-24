for a in $(seq 30 14 156) $(seq 592 14 648); do [ -s work/voc_$a.wav ] && continue; python3 tts/sep.py $a $((a+16)) || echo FAIL $a; done; echo SEP3DONE
