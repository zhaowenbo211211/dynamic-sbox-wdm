function outseq = convert_seq_10bits_to_2bits(inputseq,bits_length)
%UNTITLED5 此处显示有关此函数的摘要
%   此处显示详细说明
len = length(inputseq);
point = 1;
for i=1:1:len
    temparray = convert_10bits_to_asic(inputseq(i),bits_length);
    for j=1:1:bits_length
        outseq(point)=temparray(j);
        point = point+1;
    end
    
    
end
    
    
    
    




end

