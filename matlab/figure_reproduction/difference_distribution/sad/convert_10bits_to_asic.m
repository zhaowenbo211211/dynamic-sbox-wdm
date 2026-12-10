function bits_array = convert_10bits_to_asic(inputdata,bits_length)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明

now_data = inputdata;
for i=1:1:bits_length
    temp = bitand(now_data,1);
    bits_array(i)=dec2bin(temp);
    now_data = bitshift(now_data,-1);
    
    
end



end

