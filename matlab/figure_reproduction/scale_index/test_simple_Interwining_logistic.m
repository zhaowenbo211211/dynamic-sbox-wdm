clear;
clc;

seq_length=30000;


u = 0.19274;
v = 0.7121345;
w = 0.54345;

t = 1;

for miu=0.01:0.005:3.99
seq = seq_simple_Intertwining_logistic(miu,u,v,w,seq_length);
s0 = 2;
s1 = 20;
s_max = 50;

[scale_index,ok,Ss,Tt,scal] = haar_scaleindex(seq,s0,s1,s_max);
S_index(t) = scale_index;
xx(t) = miu;

clear seq;
t = t+1;
    
    
    
end

plot(xx,S_index);

xmin = 0;
xmax = 4;
ymin = 0.6;
ymax = 1;

axis([xmin xmax ymin ymax]);
xlabel('$\mu$','Interpreter','LaTex');
ylabel('$scale \quad index$','Interpreter','LaTex');




