function y = plcw(x,b)
%UNTITLED7 此处显示有关此函数的摘要
%   此处显示详细说明
    if(x <= b)
        y=x/b;
    else
        y = (1-x)/(1-b);
    end
end

