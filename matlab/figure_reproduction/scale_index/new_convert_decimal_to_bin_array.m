function out_bin_array = new_convert_decimal_to_bin_array(inputdata,data_length)
%UNTITLED5 此处显示有关此函数的摘要
%   此处显示详细说明
temp = inputdata*2^data_length;
temp_bin_str = dec2bin(temp);
out_temp =  zeros(1,data_length);
len = length(temp_bin_str);
point = len;

for i=1:1:len
    out_temp(point) = str2num(temp_bin_str(i));
    point = point-1;
    
end
out_bin_array = out_temp;

end

