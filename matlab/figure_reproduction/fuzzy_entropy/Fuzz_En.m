function FuzzEn = Fuzz_En(data,m,k)
%UNTITLED17 此处显示有关此函数的摘要
%   此处显示详细说明

fuzzen1 = fuzz_en(data,m,k);


fuzzen2 = fuzz_en(data,m+1,k);

FuzzEn = fuzzen1 - fuzzen2;


end

