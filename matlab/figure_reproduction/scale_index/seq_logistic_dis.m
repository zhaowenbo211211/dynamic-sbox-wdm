function seq =seq_logistic_dis(x,a,seq_length,p)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明
a = mydis(a,p);
x = mydis(x,p);
for i=1:1:1000
    x=logistic(x,a);
    x = mydis(x,p);
    
end

for i=1:1:seq_length
    
    seq(i) = x;
    x=logistic(x,a);
    x = mydis(x,p);
    
end



end

