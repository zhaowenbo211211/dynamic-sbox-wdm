function seq = plcw_seq(x0,b,seq_length)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明

%init : drop 1000
x=x0;
for i=1:1:1000
    
    if(x <= b)
        x=x/b;
    else
        x = (1-x)/(1-b);
    end
    
end
for i=1:1:seq_length
    seq(i) = x;
    if(x <= b)
        x=x/b;
    else
        x = (1-x)/(1-b);
    end
    
    
end


end

