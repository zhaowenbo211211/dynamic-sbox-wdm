function output_data = Convert_the_decimal_part_of_a_number_to_an_integer(input_data,out_length)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明
y = input_data-floor(input_data);
y = y*2^out_length;
y = floor(y);

output_data = y;




end

