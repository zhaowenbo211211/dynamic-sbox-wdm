function output_data = Combine_data(high_part,low_part,input_length)
%UNTITLED3 此处显示有关此函数的摘要
%   此处显示详细说明

output_data = high_part*2^input_length+low_part;

end

