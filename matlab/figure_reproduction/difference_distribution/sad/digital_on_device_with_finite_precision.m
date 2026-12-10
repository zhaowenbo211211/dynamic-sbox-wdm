function outdata = digital_on_device_with_finite_precision(inputdata,bits_length)
%UNTITLED 此处显示有关此函数的摘要
%   此处显示详细说明
temp_bitshift = 2^bits_length;
temp = inputdata*temp_bitshift;
temp = floor(temp);
outdata = temp/temp_bitshift;

end

