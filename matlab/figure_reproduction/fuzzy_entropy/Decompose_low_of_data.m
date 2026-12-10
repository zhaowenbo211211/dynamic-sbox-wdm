function outdata = Decompose_low_of_data(inputdata,low_length)
%UNTITLED6 此处显示有关此函数的摘要
%   此处显示详细说明
temp = uint64(2^low_length-1);
temp1 = uint64(inputdata);
temp = bitand(temp,temp1);

outdata=double(temp);

end

