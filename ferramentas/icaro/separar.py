import pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa,pickle
t=pq.read_table('ov/land.parquet')
C=pc.is_in(t['class'],pa.array(['land','islet','island']));pq.write_table(t.filter(C),'ov/costa.parquet')
C=pc.is_in(t['class'],pa.array(['peak','mountain_range','peninsula','archipelago','volcano','plateau','valley','desert','ridge','hill','beach','sand','cave_entrance','wetland']));u=t.filter(C);pq.write_table(u,'ov/fisico.parquet')
w=pq.read_table('ov/water.parquet')
C=pc.is_in(w['class'],pa.array(['river','lake','lagoon','bay','cape','strait','water','reservoir','sea','ocean','tidal_channel','canal']));pq.write_table(w.filter(C),'ov/agua.parquet')
