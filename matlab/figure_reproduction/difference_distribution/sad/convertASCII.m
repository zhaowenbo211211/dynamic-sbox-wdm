function outseq = convertASCII(inseq,n)
%UNTITLED2 此处显示有关此函数的摘要
%   此处显示详细说明

for i = 0:1:n-1
    temp = inseq(i+1);
    for j = 1:1:4
        outseq(i*4+j)=mod(temp,256);
        temp = bitshift(temp,-8);
    end
    
end




end

