set -e
cd /home/claude/work
python3 rivers.py jp | tail -3; python3 rivers.py asia | tail -1
python3 nature.py | grep -E 'montanhas|Err'
python3 volcoes.py
python3 eco.py
rm -rf /home/claude/minhacampanha/data/{h,d,e}
python3 raster_tiles.py | tail -2; python3 eco_tiles.py | tail -1; python3 raster9.py
python3 vec.py; python3 index.py | cut -c1-60; echo FIM
