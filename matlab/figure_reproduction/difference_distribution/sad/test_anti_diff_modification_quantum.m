clear;
clc;
x = 0.135234552345235532456546645;
y = 0.240452544444784545252235555;
z = 0.530224454366456465363445245;

seq_length = 50000000;

t_start = 0.0;
t_end = 1.0;

len = 127;
bit_length = 8;
t = 1;

r=0.812344324;

Seq1=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bit_length,seq_length,1);
x1=x+1/2^8;
Seq21=seq_modifa_quantum_chaotic_map_shift(x1,y,z,r,bit_length,seq_length,1);
y1=y+1/2^8;
Seq22=seq_modifa_quantum_chaotic_map_shift(x,y1,z,r,bit_length,seq_length,1);
z1=z+1/2^8;
Seq23=seq_modifa_quantum_chaotic_map_shift(x,y,z1,r,bit_length,seq_length,1);

seq_abs1_8bit=sum(abs(Seq1{1}-Seq21{1}))/seq_length;
seq_abs2_8bit=sum(abs(Seq1{1}-Seq22{1}))/seq_length;
seq_abs3_8bit=sum(abs(Seq1{1}-Seq23{1}))/seq_length;
 
bit_length = 16;

Seq1=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,bit_length,seq_length,1);
x1=x+1/2^16;
Seq21=seq_modifa_quantum_chaotic_map_shift(x1,y,z,r,bit_length,seq_length,1);
y1=y+1/2^16;
Seq22=seq_modifa_quantum_chaotic_map_shift(x,y1,z,r,bit_length,seq_length,1);
z1=z+1/2^16;
Seq23=seq_modifa_quantum_chaotic_map_shift(x,y,z1,r,bit_length,seq_length,1);

seq_abs1_16bit=sum(abs(Seq1{1}-Seq21{1}))/seq_length;
seq_abs2_16bit=sum(abs(Seq1{1}-Seq22{1}))/seq_length;
seq_abs3_16bit=sum(abs(Seq1{1}-Seq23{1}))/seq_length;
 