clear;
clc;
x = 0.013512112145123454367323123899125;
y = 0.24012213121123423535634234556655;
z = 0.053012331921112234234555223445455;
r = 0.001109334532342428235678823344555;


seq_length = 2424;
m0 = 2;
k = 0.2;

%t = 1;
Seq=seq_modifa_quantum_chaotic_map_shift(x,y,z,r,4,seq_length,1);
seq = Seq{3};
app_e = Fuzz_En(seq,m0,k);


%t = 1;
%Seq1=seq_modifa_quantum_chaotic_map(x,y,z,r,10,seq_length);
%seq1 = Seq1{1};
%app_e1 = Fuzz_En(seq1,m0,k);



