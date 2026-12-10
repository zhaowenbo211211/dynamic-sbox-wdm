function binary_array=Data_to_Binary_Array(input_data,data_length)
%UNTITLED4 此处显示有关此函数的摘要
%   此处显示详细说明

temp = zeros(1,data_length);
now_str = dec2bin(input_data);
 len = length(now_str);
 point = len;
 
 for i=1:1:len
     
     temp(point)=str2num(now_str(i));
     point = point -1 ;
     
 end

 binary_array = temp;



end

