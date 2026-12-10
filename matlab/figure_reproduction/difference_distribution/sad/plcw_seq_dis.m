function seq = plcw_seq_dis(x0,b,seq_length,p)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明
x=mydis(x0,p);

for i=1:1:1000
    
    x = plcw(x,b);
    x=mydis(x0,p);
end
for i=1:1:seq_length
    seq(i) = x;
    x = plcw(x,b);
    x=mydis(x0,p);
    
end
end

