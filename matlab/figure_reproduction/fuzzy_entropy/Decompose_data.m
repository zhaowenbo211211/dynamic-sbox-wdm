function outdata = Decompose_data(inputdata,low_length,numbers)
%UNTITLED7 此处显示有关此函数的摘要
%   此处显示详细说明

now_data = inputdata;
shifts = -low_length;

for i=1:1:numbers
    
    temp = Decompose_low_of_data(now_data,low_length);
    outdata(i) = double(temp);
    
    now_data = floor(now_data/2^low_length);
    
    
end



end

