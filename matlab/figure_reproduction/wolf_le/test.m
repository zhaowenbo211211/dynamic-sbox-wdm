clear;
clc;

seq_length=200;

x = 0.1512112145;
y = 0.4012213121;
z = 0.9012331921;

t = 1;

for r=3:0.01:4
    Seq = seq_modifa_quantum_chaotic_map(x,y,z,r,seq_length);
    seq1{t} =Seq{1};
    seq2{t} =Seq{2};
    seq3{t} =Seq{3};
    
    for i=1:1:seq_length
      bb{t}(i) = r;
    
    end
    
    t = t+1;
       
end

for i=1:1:seq_length
    setps(i) = i;
    
end
plot(setps,seq1{1},'r');
hold on;
plot(setps,seq2{1},'b');
hold on;
plot(setps,seq3{1},'g');
hold on;



