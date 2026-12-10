function ok = scale_index_Interwining_logistic_k(k1)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明



seq_length=20000;


u = 0.19274;
v = 0.7121345;
w = 0.54345;

t = 1;

for miu=0.01:0.02:3.99
seq = seq_Intertwining_logistic_k(miu,u,v,w,seq_length,k1);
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
hold on;




ok = 1;


end

