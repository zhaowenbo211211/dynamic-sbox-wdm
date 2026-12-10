function output = fuzz_A(x,r)
%UNTITLED14 此处显示有关此函数的摘要
%   此处显示详细说明
if(x == 0)
    output = 1;
    return;
end

temp = -log(2)*((x/r)^2);
output = exp(temp);




end

