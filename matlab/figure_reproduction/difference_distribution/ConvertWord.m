function outseq = ConvertWord(inseq,n)
%UNTITLED21 此处显示有关此函数的摘要
%   此处显示详细说明

k = 2^16;
for i = 0:1:n-1
    temp = inseq(i+1);
    for j = 1:1:2
        outseq(i*2+j)=mod(temp,k);
        temp = bitshift(temp,-16);
    end
    
end




end

