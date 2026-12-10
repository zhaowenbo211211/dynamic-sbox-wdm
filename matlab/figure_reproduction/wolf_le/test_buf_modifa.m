clear;
clc;

N=400;
seq_length=N;

x = 0.1512112145;
y = 0.4012213121;
z = 0.9012331921;

t = 1;

for r=0.01:0.022:4
    Seq = seq_modifa_quantum_chaotic_map(x,y,z,r,seq_length);
    seq1{t} =Seq{1};
    seq2{t} =Seq{2};
    seq3{t} =Seq{3};
    
    for i=1:1:seq_length
      bb{t}(i) = r;
    
    end
    
    t = t+1;
       
end
figure(1);

for i=1:1:length(seq1)
    
    plot(bb{i},seq1{i},'r.');
    hold on;
    
    
end
xl  = xlabel('$r$');
set(xl,'Interpreter','LaTex');
yl = ylabel('$x$');
set(yl,'Interpreter','LaTex');

figure(2);
for i=1:1:length(seq2)
    
    plot(bb{i},seq2{i},'g.');
    hold on;
    
    
end
xl  = xlabel('$r$');
set(xl,'Interpreter','LaTex');
yl = ylabel('$y$');
set(yl,'Interpreter','LaTex');

figure(3);
for i=1:1:length(seq3)
    
    plot(bb{i},seq3{i},'b.');
    hold on;
    
    
end
xl  = xlabel('$r$');
set(xl,'Interpreter','LaTex');
yl = ylabel('$z$');
set(yl,'Interpreter','LaTex');

