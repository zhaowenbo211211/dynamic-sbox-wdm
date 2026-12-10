function out_data = new_convert_bin_array_to_decimal(input_array,data_length)
%UNTITLED8 此处显示有关此函数的摘要
%   此处显示详细说明
out_data = 0;
j=1;
for i=data_length:-1:1
   out_data = input_array(i)*2^(-j)+out_data; 
   j = j+1;
    
end




end

