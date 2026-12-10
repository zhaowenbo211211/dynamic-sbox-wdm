function outseq = convert_16bit_to_8bit(inseq)
% 将16bit sequence convert to 8bit seqence
n = length(inseq);
for i = 0:1:n-1
    temp = inseq(i+1);
    for j = 1:1:2
        outseq(i*2+j)=mod(temp,256);
        temp = bitshift(temp,-8);
    end
    
end

end