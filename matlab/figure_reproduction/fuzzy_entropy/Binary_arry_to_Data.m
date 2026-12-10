function outdata = Binary_arry_to_Data(inputarray,array_length)
%UNTITLED5 此处显示有关此函数的摘要
%   此处显示详细说明

temp_out = 0;
for i=array_length:-1:1
    
    temp_out = temp_out*2+inputarray(i);
    
end

outdata = temp_out;

end

