function seq = seq_henon_map_dis(x,y,a,b,seq_length,p)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明
x = mydis(x,p);
y = mydis(y,p);
a = mydis(a,p);
b = mydis(b,p);

for i=1:1:1000
    [x,y] = henon_map(x,y,a,b);
    x = mydis(x,p);
    y = mydis(y,p);
    
       
end

for i=1:1:seq_length
    [x,y] = henon_map(x,y,a,b);
    x = mydis(x,p);
    y = mydis(y,p);
    seq(i) = x;
       
end





end

